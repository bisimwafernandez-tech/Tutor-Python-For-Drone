# -*- coding: utf-8 -*-
"""Moteur des défis « cahier des charges » : crée les fichiers de départ (commentaires seulement) et vérifie le code de l'élève.

Deux types de défis :
  - « prog »     : le programme lit stdin et écrit stdout ; on le lance une fois par cas et on compare la sortie ligne par ligne ;
  - « fonction » : l'élève écrit des fonctions ; un petit harnais importe son fichier, appelle les fonctions et rapporte ce qui s'est passé.
L'élève n'a JAMAIS de code de départ : seulement un en-tête de commentaires.
"""
import ast
import builtins
import html
import json
import tempfile
import time
from pathlib import Path

from . import execution
from .defis_data import DEFIS

DELAI_PAR_CAS = 5  # secondes
MARQUE = "@@"

_PAR_MODULE = {}
for _d in DEFIS:
    _PAR_MODULE.setdefault(_d["module"], []).append(_d)


def _fichier(d):
    return f"defi_{d['module']}_{d['id'].lower()}.py"


def _defi(module, id_):
    for d in _PAR_MODULE.get(module, []):
        if d["id"] == id_:
            return d
    raise KeyError(f"défi inconnu : {module}.{id_}")


# --------------------------------------------------------------------------------------------- présentation
def _appel(cas):
    args = ", ".join(repr(a) for a in cas["args"])
    return f"{cas['fn']}({args})"


def _exemple(d, cas):
    if d["type"] == "prog":
        return {"entree": cas[0].rstrip("\n"), "sortie": cas[1]}
    if "leve" in cas:
        exc, contient = cas["leve"]
        suite = f" avec un message contenant {', '.join(repr(c) for c in contient)}" if contient else ""
        return {"entree": _appel(cas), "sortie": f"lève {exc}{suite}"}
    return {"entree": _appel(cas), "sortie": repr(cas["attendu"])}


def _regles(d):
    if d["type"] == "prog":
        return ("<p class='note'>Le vérificateur tape les lignes d'entrée à ta place et compare <b>tout ce que ton programme affiche</b>, "
                "ligne par ligne. N'écris donc <b>aucun texte</b> dans <code>input()</code> (pas de <code>input(\"Vitesse : \")</code>) "
                "et n'affiche rien d'autre que ce qui est demandé.</p>")
    return ("<p class='note'>Écris <b>uniquement</b> la ou les fonctions demandées (et tes éventuelles constantes). "
            "Le vérificateur importe ton fichier puis appelle tes fonctions avec plusieurs jeux de valeurs : "
            "n'appelle pas <code>input()</code> au niveau du fichier, et utilise <code>return</code> (pas <code>print</code>) pour renvoyer le résultat.</p>")


def _exemples_html(d, n=2):
    cas = d["cas"][:n]
    titre_e, titre_s = ("Entrée", "Sortie attendue") if d["type"] == "prog" else ("Appel", "Résultat attendu")
    out = ["<p><b>Exemples</b> (le vérificateur en teste davantage, dont des cas limites) :</p>"]
    for c in cas:
        e = _exemple(d, c)
        out.append(f"<div class='ex'><div class='lab'>{titre_e}</div><pre>{html.escape(e['entree'])}</pre>"
                   f"<div class='lab'>{titre_s}</div><pre>{html.escape(e['sortie'])}</pre></div>")
    return "".join(out)


def _niveaux(indices):
    return [f"<div class=\"niv\"><b>Niveau {i + 1}</b> — {t}</div>" for i, t in enumerate(indices)]


def _corrige(d):
    code = html.escape(d["solution"].rstrip("\n"))
    return (f"<div class=\"codewrap\"><div class=\"codelabel\">{_fichier(d)} — une solution possible</div><pre>{code}</pre></div>"
            f"<p><b>Pourquoi ça marche.</b></p>{d['pourquoi']}"
            "<p><i>Ta solution peut être différente et tout aussi juste : le vérificateur juge le comportement, pas la forme.</i></p>")


def manifeste(module=""):
    """Liste des défis (du module demandé, ou de tous) avec énoncé, exemples, indices et corrigé."""
    liste = _PAR_MODULE.get(module, []) if module else DEFIS
    out = []
    for d in liste:
        out.append({
            "module": d["module"], "id": d["id"], "titre": d["titre"], "fichier": _fichier(d), "type": d["type"],
            "enonce": d["cahier"] + _exemples_html(d) + _regles(d),
            "indices": _niveaux(d["indices"]), "corrige": _corrige(d),
        })
    return json.dumps({"defis": out}, ensure_ascii=False)


def entete(d):
    """Contenu du fichier de départ : seulement des commentaires, jamais de code."""
    lignes = [f"# Défi {d['id']} (module {d['module'].upper()}) — {d['titre']}",
              "# Cahier des charges : lis l'énoncé dans l'appli (onglet Énoncé).",
              "# Aucun code n'est fourni : c'est à toi d'écrire le programme complet sous ces lignes.", "#"]
    if d["type"] == "fonction":
        lignes.append("# Fonction(s) à écrire (le nom et les paramètres doivent être exactement ceux-ci) :")
        lignes += [f"#   {f}" for f in d["fonctions"]]
    else:
        lignes.append("# Ton programme lit son entrée avec input() (sans message) et affiche le résultat avec print().")
    lignes += ["#", "# Conseil : écris un petit morceau, lance-le (▶), regarde la sortie, puis continue.", "", ""]
    return "\n".join(lignes)


def initialiser(module, dossier):
    """Crée les fichiers de départ manquants. N'écrase jamais un fichier existant. Renvoie « créés,gardés »."""
    d = Path(dossier)
    d.mkdir(parents=True, exist_ok=True)
    crees = gardes = 0
    for defi in _PAR_MODULE.get(module, []):
        p = d / _fichier(defi)
        if p.exists():
            gardes += 1
        else:
            p.write_text(entete(defi), encoding="utf-8")
            crees += 1
    return f"{crees},{gardes}"


def squelette(module, id_):
    return entete(_defi(module, id_))


# --------------------------------------------------------------------------------------------- vérification
class _PasEncore(Exception):
    pass


class _Echec(Exception):
    pass


def _analyser(source):
    try:
        arbre = ast.parse(source)
    except SyntaxError as e:
        raise _Echec(f"Erreur de syntaxe (ligne {e.lineno}) : {e.msg}. Relis cette ligne et celle d'avant : "
                     "un « : » oublié, une parenthèse ou un guillemet non fermé sont les causes les plus fréquentes.") from None
    if not arbre.body:
        raise _PasEncore()
    return arbre


def _contrainte(nom, arbre):
    """Renvoie None si la contrainte est respectée, sinon un message."""
    noeuds = list(ast.walk(arbre))
    if nom == "fstring" and not any(isinstance(n, ast.JoinedStr) for n in noeuds):
        return "Le cahier des charges demande d'utiliser une f-string (f\"...\")."
    if nom == "while" and not any(isinstance(n, ast.While) for n in noeuds):
        return "Le cahier des charges demande une boucle while."
    if nom == "boucle" and not any(isinstance(n, (ast.While, ast.For)) for n in noeuds):
        return "Le cahier des charges demande une boucle (for ou while)."
    if nom == "pas_import" and any(isinstance(n, (ast.Import, ast.ImportFrom)) for n in noeuds):
        return "Pas de bibliothèque ici : retire les lignes « import » et utilise seulement ce que tu connais déjà."
    if nom == "set":
        a_set = any(isinstance(n, ast.Set) or (isinstance(n, ast.Call) and getattr(n.func, "id", "") == "set") for n in noeuds)
        if not a_set:
            return "Le cahier des charges demande d'utiliser des ensembles (set)."
    return None


def _normaliser(texte):
    lignes = [l.rstrip() for l in texte.replace("\r\n", "\n").split("\n")]
    while lignes and lignes[-1] == "":
        lignes.pop()
    return lignes


def _indent(texte):
    return "\n".join("    " + l for l in texte.split("\n")) if texte else "    (rien)"


def _derniere_erreur(stderr):
    lignes = [l for l in stderr.strip().split("\n") if l.strip()]
    return "\n".join(lignes[-3:]) if lignes else ""


def _verifier_prog(d, chemin):
    cas = d["cas"]
    for k, (entree, attendu) in enumerate(cas, 1):
        code, sortie, erreur, delai = execution.executer_script(str(chemin), entree=entree, timeout=DELAI_PAR_CAS, cwd=str(chemin.parent))
        if delai:
            raise _Echec(f"Cas {k}/{len(cas)} : ton programme ne s'arrête pas (boucle infinie ?) pour l'entrée :\n{_indent(entree.rstrip(chr(10)))}\n"
                         "Vérifie que la condition d'arrêt de ta boucle peut devenir fausse.")
        obtenu = _normaliser(sortie)
        voulu = _normaliser(attendu)
        if code != 0 or obtenu != voulu:
            msg = f"Cas {k}/{len(cas)} : "
            if code != 0:
                msg += "ton programme s'est arrêté sur une erreur.\n"
            else:
                msg += "la sortie n'est pas celle attendue.\n"
            msg += f"Entrée tapée :\n{_indent(entree.rstrip(chr(10)))}\nAttendu :\n{_indent(attendu)}\nObtenu :\n{_indent(sortie.rstrip(chr(10)))}"
            if code != 0 and erreur:
                msg += f"\nErreur Python :\n{_indent(_derniere_erreur(erreur))}"
            elif code == 0:
                brut = "\n".join(obtenu)
                if voulu and "\n".join(voulu) in brut and brut != "\n".join(voulu):
                    msg += "\nIndice : il y a du texte en trop. Un message dans input(\"...\") ou un print en plus s'affiche aussi."
                elif not obtenu:
                    msg += "\nIndice : ton programme n'affiche rien. Il manque un print(...) ?"
                else:
                    for i, (a, b) in enumerate(zip(obtenu, voulu), 1):
                        if a != b:
                            msg += f"\nIndice : la première ligne différente est la ligne {i} (espaces, majuscules et accents comptent)."
                            break
                    else:
                        msg += "\nIndice : il y a trop ou pas assez de lignes."
            raise _Echec(msg)


HARNAIS = r'''
import sys, os, json, copy, io, contextlib, importlib.util

chemin, fichier_cas = sys.argv[1], sys.argv[2]
cas = json.load(open(fichier_cas, encoding="utf-8"))


def dire(**kw):
    sys.stdout.write("@@" + json.dumps(kw, ensure_ascii=False) + "\n")
    sys.stdout.flush()


def relancer_si_interrompu(e):
    if type(e).__name__ == "Interrompu":
        raise e


sys.path.insert(0, os.path.dirname(chemin))
spec = importlib.util.spec_from_file_location("_eleve", chemin)
mod = importlib.util.module_from_spec(spec)
try:
    with contextlib.redirect_stdout(io.StringIO()):
        spec.loader.exec_module(mod)
except BaseException as e:
    relancer_si_interrompu(e)
    ligne = None
    tb = e.__traceback__
    while tb is not None:
        if tb.tb_frame.f_code.co_filename == chemin:
            ligne = tb.tb_lineno
        tb = tb.tb_next
    dire(phase="import", erreur=type(e).__name__ + ": " + str(e), ligne=ligne)
    raise SystemExit(0)

for i, c in enumerate(cas):
    dire(phase="debut", i=i)
    f = getattr(mod, c["fn"], None)
    if not callable(f):
        dire(phase="cas", i=i, absent=True)
        continue
    args = copy.deepcopy(c["args"])
    avant = copy.deepcopy(args)
    res = {"phase": "cas", "i": i}
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            r = f(*args)
        try:
            json.dumps(r)
            res["retour"] = r
        except TypeError:
            res["type_inattendu"] = type(r).__name__
    except BaseException as e:
        relancer_si_interrompu(e)
        res["exc"] = {"types": [k.__name__ for k in type(e).__mro__], "msg": str(e)}
    res["modifie"] = (args != avant)
    dire(**res)
'''


def _egal(a, b):
    """Égalité stricte sur les types (87 ≠ 87.0, True ≠ 1), tolérante sur les flottants."""
    if isinstance(a, bool) or isinstance(b, bool):
        return type(a) is type(b) and a == b
    if isinstance(a, float) and isinstance(b, float):
        return abs(a - b) <= 1e-9 * max(1.0, abs(a), abs(b))
    if type(a) is not type(b):
        if isinstance(a, (list, tuple)) and isinstance(b, (list, tuple)):
            pass
        else:
            return False
    if isinstance(a, dict):
        return a.keys() == b.keys() and all(_egal(a[k], b[k]) for k in a)
    if isinstance(a, (list, tuple)):
        return len(a) == len(b) and all(_egal(x, y) for x, y in zip(a, b))
    return a == b


def _verifier_fonction(d, chemin):
    cas = d["cas"]
    with tempfile.TemporaryDirectory() as tmp:
        h = Path(tmp) / "harnais_defi.py"
        h.write_text(HARNAIS, encoding="utf-8")
        c = Path(tmp) / "cas.json"
        c.write_text(json.dumps(cas, ensure_ascii=False), encoding="utf-8")
        code, sortie, erreur, delai = execution.executer_script(str(h), argv=[str(chemin), str(c)], timeout=DELAI_PAR_CAS * 2, cwd=str(chemin.parent), isole=True)
    infos = {}
    dernier = -1
    import_err = None
    for ligne in sortie.split("\n"):
        if not ligne.startswith(MARQUE):
            continue
        try:
            m = json.loads(ligne[len(MARQUE):])
        except ValueError:
            continue
        if m.get("phase") == "import":
            import_err = m
        elif m.get("phase") == "debut":
            dernier = m["i"]
        elif m.get("phase") == "cas":
            infos[m["i"]] = m
    if import_err:
        pos = f" (ligne {import_err['ligne']})" if import_err.get("ligne") else ""
        indice = ""
        if "EOFError" in import_err["erreur"]:
            indice = " Ton fichier appelle input() au niveau principal : retire-le, le vérificateur importe ton fichier."
        raise _Echec(f"Ton fichier plante dès qu'on l'importe{pos} : {import_err['erreur']}.{indice}")
    for i, c in enumerate(cas):
        k = f"Cas {i + 1}/{len(cas)} : {_appel(c)}"
        if i not in infos:
            if delai or i == dernier:
                raise _Echec(f"{k}\nCe calcul ne se termine pas (boucle infinie ?). Vérifie la condition d'arrêt de ta boucle.")
            raise _Echec(f"Le vérificateur n'a pas pu terminer les tests ({(erreur or 'erreur inconnue').strip().splitlines()[-1] if erreur.strip() else 'erreur inconnue'}).")
        m = infos[i]
        if m.get("absent"):
            raise _Echec(f"Je ne trouve pas la fonction « {c['fn']} » dans ton fichier. Vérifie l'orthographe exacte du nom et que tu as écrit « def {c['fn']}(...): ».")
        if m.get("modifie"):
            raise _Echec(f"{k}\nTa fonction a MODIFIÉ la donnée qu'on lui a passée. Travaille sur une copie ou construis une nouvelle liste : "
                         "modifier l'argument de l'appelant est un effet de bord surprenant.")
        if "leve" in c:
            exc, contient = c["leve"]
            if "exc" not in m:
                obtenu = repr(m.get("retour")) if "retour" in m else "un résultat de type " + m.get("type_inattendu", "?")
                raise _Echec(f"{k}\nAttendu : une exception {exc}. Obtenu : la fonction a renvoyé {obtenu} sans lever d'erreur.")
            if exc not in m["exc"]["types"]:
                raise _Echec(f"{k}\nAttendu : une exception {exc}. Obtenu : {m['exc']['types'][0]} ({m['exc']['msg']}).\n"
                             "Le type d'exception compte : il dit à l'appelant ce qui ne va pas.")
            manque = [s for s in contient if s not in m["exc"]["msg"]]
            if manque:
                raise _Echec(f"{k}\nLa bonne exception ({exc}) est levée, mais son message « {m['exc']['msg']} » devrait contenir {', '.join(repr(x) for x in manque)}.\n"
                             "Un message d'erreur utile nomme la valeur ou la clé en cause.")
            continue
        if "exc" in m:
            raise _Echec(f"{k}\nAttendu : {c['attendu']!r}. Obtenu : une exception {m['exc']['types'][0]} ({m['exc']['msg']}).")
        if "type_inattendu" in m:
            raise _Echec(f"{k}\nAttendu : {c['attendu']!r}. Obtenu : un résultat de type {m['type_inattendu']}, que je ne sais pas comparer.")
        retour = m.get("retour")
        if not _egal(retour, c["attendu"]):
            msg = f"{k}\nAttendu : {c['attendu']!r}\nObtenu : {retour!r}"
            if retour is None and c["attendu"] is not None:
                msg += "\nIndice : ta fonction renvoie None. As-tu écrit « return » (et pas seulement print) ?"
            elif retour == c["attendu"]:
                msg += "\nIndice : les valeurs sont égales mais un TYPE diffère (par exemple 87 en int et 87.0 en float). Relis la consigne."
            raise _Echec(msg)


def verifier(module, dossier, ids_csv=""):
    voulus = [x for x in ids_csv.split(",") if x]
    liste = [d for d in _PAR_MODULE.get(module, []) if not voulus or d["id"] in voulus]
    debut = time.time()
    resultats = []
    for d in liste:
        f = Path(dossier) / _fichier(d)
        statut, msg = "OK", ""
        if not f.exists():
            statut, msg = "ABSENT", f"fichier {f.name} introuvable : ouvre le défi pour le créer"
        else:
            try:
                source = f.read_text(encoding="utf-8")
                arbre = _analyser(source)
                with execution.VERROU:
                    (_verifier_prog if d["type"] == "prog" else _verifier_fonction)(d, f)
                for nom in d["contraintes"]:
                    m = _contrainte(nom, arbre)
                    if m:
                        raise _Echec("Les tests passent, mais : " + m)
            except _PasEncore:
                statut, msg = "PAS ENCORE", "il n'y a pas encore de code : lis le cahier des charges et écris ta solution"
            except _Echec as e:
                statut, msg = "ECHEC", str(e)
            except Exception as e:  # noqa: BLE001
                statut, msg = "ECHEC", f"{type(e).__name__}: {e}"
        resultats.append({"id": d["id"], "statut": statut, "message": msg, "titre": d["titre"], "bonus": False})
    return json.dumps({"resultats": resultats, "duree_s": round(time.time() - debut, 1)}, ensure_ascii=False)
