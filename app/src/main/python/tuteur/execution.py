# -*- coding: utf-8 -*-
"""Exécution de code Python « élève » DANS le processus de l'appli.

Pourquoi ce fichier existe
--------------------------
Sur un ordinateur, les vérificateurs (verif_*.py) lancent ton code dans un processus séparé :
    subprocess.run([sys.executable, "-I", "harnais.py", ...])
Sur Android, il n'y a pas d'interpréteur `python3` séparé : l'interpréteur vit DANS l'appli (Chaquopy).
On ne peut donc pas lancer un deuxième processus Python.

Solution : on remplace `subprocess.run` par une version qui exécute le script dans un fil (thread) du même
processus, avec :
  - stdout / stderr capturés, stdin fourni (comme `input=` de subprocess) ;
  - un délai maximal (timeout) : au bout du délai, on interrompt la boucle infinie du fil ;
  - un « nettoyage » après chaque exécution (modules importés, sys.path, dossier courant, builtins...),
    pour que le code d'un exercice ne pollue pas le suivant.

Limites connues (honnêtes) :
  - un programme qui appelle os._exit() ou qui bloque dans du code C (time.sleep très long) ne peut pas être
    interrompu proprement ; sleep est interrompu seulement à la fin de l'attente ;
  - le code élève tourne avec les droits de l'appli. C'est TON code, sur TON téléphone : pas de sandbox.
"""
import builtins
import contextlib
import ctypes
import io
import os
import runpy
import subprocess
import sys
import threading
import traceback

VERROU = threading.RLock()
LIMITE_SORTIE = 60000  # caractères conservés au maximum par flux


class Interrompu(BaseException):
    """Levée dans le fil de l'élève quand le délai est dépassé.
    BaseException : un `except Exception:` dans le code élève ne l'avale pas."""


def _instantane():
    return {
        "modules": set(sys.modules),
        "main": sys.modules.get("__main__"),
        "path": list(sys.path),
        "cwd": os.getcwd(),
        "argv": list(sys.argv),
        "stdin": sys.stdin,
        "stdout": sys.stdout,
        "stderr": sys.stderr,
        "stdout0": sys.__stdout__,
        "stderr0": sys.__stderr__,
        "builtins": dict(vars(builtins)),
        "env": dict(os.environ),
        "recursion": sys.getrecursionlimit(),
        "hook": sys.excepthook,
    }


def _sous(chemin, racine):
    try:
        chemin = os.path.abspath(chemin)
        racine = os.path.abspath(racine)
        return chemin == racine or chemin.startswith(racine + os.sep)
    except Exception:
        return False


def _restaurer(e, racines):
    # 1. modules chargés depuis les dossiers de l'exercice (unites.py, mon_module.py...) : on les oublie.
    #    On ne touche PAS aux modules de la bibliothèque standard (inutile et risqué).
    for nom in list(sys.modules):
        if nom in e["modules"]:
            continue
        m = sys.modules.get(nom)
        fichier = getattr(m, "__file__", None)
        if fichier and any(_sous(fichier, r) for r in racines):
            sys.modules.pop(nom, None)
    if e["main"] is not None:
        sys.modules["__main__"] = e["main"]
    sys.path[:] = e["path"]
    sys.argv[:] = e["argv"]
    sys.stdin, sys.stdout, sys.stderr = e["stdin"], e["stdout"], e["stderr"]
    sys.__stdout__, sys.__stderr__ = e["stdout0"], e["stderr0"]
    sys.excepthook = e["hook"]
    sys.setrecursionlimit(e["recursion"])
    for k, v in e["builtins"].items():
        if getattr(builtins, k, None) is not v:
            setattr(builtins, k, v)
    for k in list(vars(builtins)):
        if k not in e["builtins"]:
            try:
                delattr(builtins, k)
            except Exception:
                pass
    try:
        os.chdir(e["cwd"])
    except OSError:
        pass
    # variables d'environnement
    for k in list(os.environ):
        if k not in e["env"]:
            os.environ.pop(k, None)
    for k, v in e["env"].items():
        if os.environ.get(k) != v:
            os.environ[k] = v


def _afficher_exception(exc):
    """Comme Python : trace de l'erreur, sans nos propres lignes (execution.py, runpy.py)."""
    tb = exc.__traceback__
    ici = os.path.abspath(__file__)
    while tb is not None:
        brut = tb.tb_frame.f_code.co_filename
        f = os.path.abspath(brut)
        if f == ici or os.path.basename(f) == "runpy.py" or brut == "<frozen runpy>":
            tb = tb.tb_next
        else:
            break
    try:
        traceback.print_exception(type(exc), exc, tb, file=sys.stderr)
    except Exception:
        sys.stderr.write(f"{type(exc).__name__}: {exc}\n")


# Modules dont notre propre code (ou celui des vérificateurs) a besoin pendant l'exécution : on ne les masque jamais.
PROTEGES = {"sys", "builtins", "os", "io", "threading", "runpy", "traceback", "ctypes", "contextlib", "subprocess",
            "importlib", "json", "tempfile", "time", "pathlib", "tuteur", "ast", "re", "math", "posixpath",
            "genericpath", "codecs", "encodings", "abc", "collections", "functools", "itertools", "typing"}


def _masquer(dossier_script):
    """Reproduit le piège classique : un fichier `random.py` à côté de ton script masque le vrai module `random`.
    Un vrai `python3` (processus neuf) charge TON fichier ; ici le vrai module est déjà en mémoire, donc on le met
    de côté le temps de l'exécution (il sera remis après)."""
    masques = {}
    try:
        noms = [f[:-3] for f in os.listdir(dossier_script) if f.endswith(".py")]
    except OSError:
        return masques
    for nom in noms:
        if nom in sys.modules and nom not in PROTEGES and not nom.startswith("_"):
            masques[nom] = sys.modules.pop(nom)
    return masques


def _tronquer(texte):
    if len(texte) > LIMITE_SORTIE:
        return texte[:LIMITE_SORTIE] + "\n[... sortie tronquée ...]\n"
    return texte


def executer_script(script, argv=(), entree=None, timeout=10, cwd=None, isole=False):
    """Exécute `script` comme `python3 script argv...`. Renvoie (code, stdout, stderr, delai_depasse)."""
    cwd_demande = os.path.abspath(cwd) if cwd else None
    # comme un vrai sous-processus : un chemin relatif est relatif au dossier de travail demandé (cwd)
    script = os.path.abspath(os.path.join(cwd_demande, script) if cwd_demande else script)
    dossier_script = os.path.dirname(script)
    cwd = cwd_demande or dossier_script
    # Appel imbriqué (un vérificateur, lui-même exécuté dans un fil « code-eleve », lance un harnais) : le verrou
    # est déjà tenu par le fil qui attend ; le reprendre ici provoquerait un blocage mutuel.
    imbrique = threading.current_thread().name == "code-eleve"
    with (contextlib.nullcontext() if imbrique else VERROU):
        etat = _instantane()
        sortie, erreur = io.StringIO(), io.StringIO()
        resultat = {"code": 0, "delai": False}
        masques = {} if isole else _masquer(dossier_script)

        def cible():
            try:
                os.chdir(cwd)
                sys.argv[:] = [script] + [str(a) for a in argv]
                if not isole:
                    sys.path.insert(0, dossier_script)
                runpy.run_path(script, run_name="__main__")
            except SystemExit as e:
                c = e.code
                if c is None:
                    resultat["code"] = 0
                elif isinstance(c, int):
                    resultat["code"] = c
                else:
                    sys.stderr.write(f"{c}\n")
                    resultat["code"] = 1
            except Interrompu:
                resultat["delai"] = True
            except BaseException as e:  # noqa: BLE001 : on imite Python qui affiche toute erreur non attrapée
                _afficher_exception(e)
                resultat["code"] = 1

        try:
            sys.stdin = io.StringIO(entree or "")
            sys.stdout, sys.stderr = sortie, erreur
            sys.__stdout__, sys.__stderr__ = sortie, erreur  # certains harnais écrivent sur sys.__stdout__
            fil = threading.Thread(target=cible, name="code-eleve", daemon=True)
            fil.start()
            fil.join(timeout)
            if fil.is_alive():
                resultat["delai"] = True
                for _ in range(20):  # on insiste : l'exception asynchrone n'arrive qu'à un « point de contrôle »
                    ctypes.pythonapi.PyThreadState_SetAsyncExc(ctypes.c_ulong(fil.ident), ctypes.py_object(Interrompu))
                    fil.join(0.25)
                    if not fil.is_alive():
                        break
        finally:
            _restaurer(etat, {cwd, dossier_script})
            sys.modules.update(masques)
        return resultat["code"], _tronquer(sortie.getvalue()), _tronquer(erreur.getvalue()), resultat["delai"]


def _analyser(args):
    """[exe, flags..., script, args...] -> (flags, script, args)."""
    i = 1
    flags = []
    while i < len(args) and str(args[i]).startswith("-"):
        if args[i] == "-X":
            flags += [args[i], args[i + 1]]
            i += 2
        else:
            flags.append(args[i])
            i += 1
    return flags, args[i], list(args[i + 1:])


_original = subprocess.run
_installe = False


def installer_shim():
    """Remplace subprocess.run pour les appels [sys.executable, ...]. À appeler une fois au démarrage."""
    global _installe
    if _installe:
        return
    _installe = True

    def run(args, *a, **k):
        if isinstance(args, (list, tuple)) and args and args[0] == sys.executable:
            flags, script, rest = _analyser(list(args))
            entree = k.get("input")
            code, sortie, erreur, delai = executer_script(
                script, rest, entree=entree, timeout=k.get("timeout") or 60,
                cwd=k.get("cwd"), isole="-I" in flags)
            if delai:
                raise subprocess.TimeoutExpired(args, k.get("timeout"), output=sortie, stderr=erreur)
            return subprocess.CompletedProcess(args, code, sortie, erreur)
        return _original(args, *a, **k)

    subprocess.run = run
