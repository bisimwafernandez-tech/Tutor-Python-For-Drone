"""
Vérificateur du module M4 (Fonctions, modules et exceptions) - FlightBot.

Étape 1 : créer le dossier des exercices (squelettes avec des blancs ___) :
    python3 verif_m4.py --init                 -> crée le dossier  m4_exercices/
    python3 verif_m4.py --init mon_dossier     -> crée mon_dossier/
(il n'écrase JAMAIS un fichier existant : tes réponses sont en sécurité)

Étape 2 : vérifier ton travail :
    python3 verif_m4.py m4_exercices           -> tout
    python3 verif_m4.py m4_exercices D         -> un chapitre (A à F)
    python3 verif_m4.py m4_exercices E3 E5     -> certains exercices (E1 à E10, bonus B1 à B3)

Il ne modifie jamais tes fichiers. Il en exécute une COPIE temporaire : il importe ton fichier et appelle tes
fonctions avec ses propres valeurs (ne renomme donc pas tes fonctions ni leurs paramètres), ou il le lance
comme un script. Pour l'exercice 10, il casse volontairement une copie de unites.py de plusieurs façons
pour vérifier que TON script de test détecte les bugs.
Rien à installer : bibliothèque standard de Python (3.9 ou plus récent). Tout se passe sur ordinateur.
"""
import os
import sys
# Robustesse : ne pas laisser un fichier de l'élève (types.py, json.py, random.py...) masquer la bibliothèque standard
_ici = os.path.dirname(os.path.abspath(__file__))
sys.path[:] = [_p for _p in sys.path if os.path.abspath(_p or ".") != _ici]
import ast
import json
import math
import re
import subprocess
import tempfile
from pathlib import Path

SQUELETTES = json.loads(r'''{
 "ex01_def.py": "# Exercice 1 : définir des fonctions avec def et return\n# Le vérificateur appelle tes fonctions avec ses propres valeurs : ne change ni les noms ni les paramètres.\n# Ces fonctions RENVOIENT un résultat (return) : elles n'affichent rien.\n\ndef message_pret():\n    \"\"\"Renvoie le texte FlightBot prêt (sans paramètre).\"\"\"\n    return ___\n\n\ndef kmh_vers_ms(v_kmh):\n    \"\"\"Convertit des km/h en m/s (1 m/s = 3,6 km/h).\"\"\"\n    return v_kmh ___ 3.6\n\n\ndef ms_vers_kmh(v_ms):\n    \"\"\"Convertit des m/s en km/h.\"\"\"\n    ___ v_ms * 3.6\n\n\ndef distance_m(vitesse_ms, duree_s):\n    \"\"\"Distance parcourue à vitesse constante.\"\"\"\n    return ___ * ___\n",
 "ex02_arguments.py": "# Exercice 2 : arguments par défaut et arguments nommés\n# Le vérificateur appelle tes fonctions en position ET par nom (par exemple etat_batterie(30, seuil_pct=50)).\n\ndef etat_batterie(batterie_pct, seuil_pct=___):\n    \"\"\"Renvoie \"OK\" si batterie_pct est au moins égale à seuil_pct, sinon \"FAIBLE\". Seuil par défaut : 20.\"\"\"\n    if batterie_pct ___ seuil_pct:\n        return \"OK\"\n    return \"FAIBLE\"\n\n\ndef moyenne(valeurs, decimales=___):\n    \"\"\"Moyenne des valeurs, arrondie à decimales chiffres après la virgule (2 par défaut).\"\"\"\n    return round(sum(valeurs) / len(valeurs), ___)\n\n\ndef decrire(nom, valeur, unite=\"\"):\n    \"\"\"Renvoie par exemple \"altitude : 120 m\" ; sans unité (unite vide) : \"mode : AUTO\".\"\"\"\n    if unite == \"\":\n        return f\"{nom} : {valeur}\"\n    return f\"{nom} : {valeur} ___\"\n",
 "ex03_effets_de_bord.py": "# Exercice 3 : des fonctions sans effet de bord\n# Une fonction qui reçoit une liste NE DOIT PAS la modifier : elle renvoie un nouveau résultat.\n# Le vérificateur compare tes listes avant et après chaque appel.\n\ndef avec_mesure(mesures, valeur):\n    \"\"\"Renvoie une NOUVELLE liste : mesures suivie de valeur. La liste mesures reçue ne change pas.\"\"\"\n    nouvelle = mesures.___()\n    nouvelle.append(valeur)\n    return ___\n\n\ndef sans_doublons(valeurs):\n    \"\"\"Renvoie une nouvelle liste sans doublons, dans l'ORDRE de première apparition (elle n'est pas triée).\"\"\"\n    resultat = []\n    for v in valeurs:\n        if v ___ resultat:\n            resultat.append(v)\n    return resultat\n\n\ndef bornes(valeurs):\n    \"\"\"Renvoie le tuple (plus petite, plus grande) sans modifier valeurs. Liste vide : (None, None).\"\"\"\n    if not valeurs:\n        return ___\n    return (min(valeurs), ___(valeurs))\n",
 "ex04_defaut_modifiable.py": "# Exercice 4 : le piège de la valeur par défaut modifiable\n# Avec  def f(x, liste=[])  la MÊME liste est réutilisée à chaque appel : les alertes d'un appel\n# « fuient » dans l'appel suivant. Le bon réflexe : valeur par défaut None, puis création dans la fonction.\n\ndef ajouter_alerte(message, alertes=___):\n    \"\"\"Ajoute message à la liste alertes et renvoie cette liste.\n    Si alertes n'est pas fournie, crée une NOUVELLE liste vide À CHAQUE APPEL.\"\"\"\n    if alertes is ___:\n        alertes = []\n    alertes.append(message)\n    return alertes\n",
 "ex05_modules_standard.py": "# Exercice 5 : utiliser des modules de la bibliothèque standard\n# Trois imports à compléter, puis quatre fonctions. Rien à installer : ces modules sont fournis avec Python.\nimport ___\nfrom collections import ___\nfrom datetime import datetime\n\n\ndef trajet_horizontal_m(dx_m, dy_m):\n    \"\"\"Longueur du trajet en ligne droite pour un déplacement (dx, dy) : théorème de Pythagore.\"\"\"\n    return math.___(dx_m, dy_m)\n\n\ndef minutes_necessaires(distance_m, vitesse_ms):\n    \"\"\"Nombre ENTIER de minutes pour parcourir la distance, arrondi vers le HAUT :\n    dès qu'il reste un peu de trajet, la minute entamée compte.\"\"\"\n    return math.___(distance_m / vitesse_ms / 60)\n\n\ndef occurrences(noms):\n    \"\"\"Dictionnaire {nom: nombre d'apparitions}, construit avec la classe Counter.\"\"\"\n    return dict(___(noms))\n\n\ndef duree_minutes(debut, fin):\n    \"\"\"debut et fin sont des textes ISO « AAAA-MM-JJTHH:MM:SS ». Renvoie la durée en minutes (float).\"\"\"\n    d1 = datetime.___(debut)\n    d2 = datetime.fromisoformat(fin)\n    return (d2 - d1).total_seconds() / ___\n",
 "ex06_main_guard.py": "# Exercice 6 : un fichier qui est à la fois un module et un script\n# Règle : quand on IMPORTE ce fichier, il ne doit RIEN afficher (il ne fait que définir des fonctions).\n# Quand on le LANCE (python3 ex06_main_guard.py), il doit afficher une seule ligne :\n#   Démo : 36 km/h = 10.0 m/s\n# Corrige le fichier : complète la condition, et décide quoi faire de la ligne print du bas.\n\ndef kmh_vers_ms(v_kmh):\n    return v_kmh / 3.6\n\n\ndef afficher_demo():\n    print(f\"Démo : 36 km/h = {kmh_vers_ms(36):.1f} m/s\")\n\n\nprint(\"module chargé\")      # ATTENTION : cette ligne s'exécute aussi à l'import. Que faut-il en faire ?\n\nif __name__ == ___:\n    afficher_demo()\n",
 "ex07_try_except.py": "# Exercice 7 : try / except / else\n# Le vérificateur appelle tes fonctions avec des textes valides et invalides.\n\ndef lire_nombre(texte, defaut=0.0):\n    \"\"\"Convertit texte en float ; renvoie defaut si la conversion est impossible (sans planter).\"\"\"\n    try:\n        return float(texte)\n    except ___:\n        return defaut\n\n\ndef diviser(a, b):\n    \"\"\"Renvoie a / b, ou None si b vaut 0 (sans planter).\"\"\"\n    try:\n        resultat = a / b\n    except ___:\n        return None\n    else:\n        return ___\n\n\ndef lire_mesures(textes):\n    \"\"\"Renvoie (valeurs, rejets) :\n    valeurs = les textes convertis en float, dans l'ordre ; rejets = les textes invalides, dans l'ordre.\"\"\"\n    valeurs = []\n    rejets = []\n    for t in textes:\n        try:\n            valeurs.append(float(t))\n        except ___:\n            rejets.___(t)\n    return valeurs, rejets\n",
 "ex08_raise.py": "# Exercice 8 : lever une exception avec un message utile\n# Un bon message dit CE QUI est faux et CE QUE la fonction a reçu (la valeur fautive apparaît dans le message).\nimport math\n\n\ndef racine(x):\n    \"\"\"Racine carrée de x. Lève ValueError si x est négatif.\"\"\"\n    if x ___ 0:\n        raise ___(f\"racine : x doit être positif ou nul, reçu {x}\")\n    return math.sqrt(x)\n\n\ndef pourcentage_valide(p):\n    \"\"\"Renvoie p si c'est un nombre entre 0 et 100 inclus.\n    TypeError si p n'est pas un nombre (un booléen ne compte PAS comme un nombre).\n    ValueError si p est hors de [0 ; 100].\"\"\"\n    if isinstance(p, ___) or not isinstance(p, (int, float)):\n        raise TypeError(f\"pourcentage : un nombre est attendu, reçu {p!r}\")\n    if not 0 <= p <= 100:\n        raise ValueError(f\"pourcentage : entre 0 et 100 attendu, reçu {p}\")\n    return p\n\n\ndef lire_entier_positif(texte):\n    \"\"\"Convertit texte en entier. ValueError si ce n'est pas un entier, ou s'il n'est pas strictement positif.\"\"\"\n    n = int(texte)\n    if n ___ 0:\n        raise ValueError(f\"entier strictement positif attendu, reçu {n}\")\n    return n\n",
 "unites.py": "\"\"\"Module unites : conversions et validation des distances (FlightBot).\nExercice 9. Ce fichier est un MODULE : il ne doit rien afficher quand on l'importe.\nDans l'exercice 10, tu écriras un script de test qui l'importe.\"\"\"\nimport math\n\n\ndef valider_distance(valeur_m):\n    \"\"\"Renvoie la distance (float) si elle est valide, sinon lève une exception avec un message utile :\n    - TypeError  : valeur_m n'est pas un nombre (un booléen est refusé aussi, car True == 1 en Python) ;\n    - ValueError : nombre non fini (nan, inf, -inf) ;\n    - ValueError : distance nulle ou négative.\"\"\"\n    if isinstance(valeur_m, ___) or not isinstance(valeur_m, (int, float)):\n        raise TypeError(f\"distance : un nombre est attendu, reçu {valeur_m!r}\")\n    if not math.___(valeur_m):\n        raise ValueError(f\"distance : nombre fini attendu, reçu {valeur_m}\")\n    if valeur_m ___ 0:\n        raise ValueError(f\"distance : strictement positive attendue, reçu {valeur_m}\")\n    return float(valeur_m)\n\n\ndef m_vers_pieds(m):\n    \"\"\"Mètres -> pieds (1 pied = 0,3048 m). Refuse les distances invalides.\"\"\"\n    return valider_distance(m) / ___\n\n\ndef pieds_vers_m(pieds):\n    \"\"\"Pieds -> mètres. Refuse les distances invalides.\"\"\"\n    return valider_distance(pieds) * 0.3048\n\n\ndef km_vers_m(km):\n    \"\"\"Kilomètres -> mètres. Refuse les distances invalides.\"\"\"\n    return valider_distance(km) * ___\n",
 "test_unites.py": "# Exercice 10 : tester ses fonctions par un script\n# Ce script importe unites.py (le fichier de l'exercice 9, dans le MÊME dossier) et vérifie son comportement avec assert.\n# Complète les valeurs attendues et les types d'exceptions, puis lance :  python3 test_unites.py\n# Il doit afficher « Tous les tests passent ». Un bon test doit aussi ÉCHOUER si unites.py contient un bug :\n# le vérificateur le vérifiera en cassant volontairement unites.py de plusieurs façons.\nfrom unites import km_vers_m, m_vers_pieds, pieds_vers_m, valider_distance\n\n\ndef doit_lever(exception, fonction, *args):\n    \"\"\"Réussit seulement si fonction(*args) lève exactement ce type d'exception.\"\"\"\n    try:\n        fonction(*args)\n    except exception:\n        return\n    raise AssertionError(f\"{fonction.__name__}({', '.join(map(repr, args))}) aurait dû lever {exception.__name__}\")\n\n\n# Résultats attendus\nassert km_vers_m(2) == ___\nassert abs(m_vers_pieds(0.3048) - ___) < 1e-9\nassert abs(pieds_vers_m(100) - ___) < 1e-9\nassert valider_distance(5) == ___\nassert type(valider_distance(5)) is ___\n\n# Entrées refusées\ndoit_lever(___, valider_distance, True)\ndoit_lever(___, valider_distance, \"12\")\ndoit_lever(___, valider_distance, float(\"nan\"))\ndoit_lever(___, valider_distance, float(\"inf\"))\ndoit_lever(___, valider_distance, 0)\ndoit_lever(___, valider_distance, -3)\n\nprint(\"Tous les tests passent\")\n",
 "bonus_b1_simulation.py": "# Bonus B1 : une mesure simulée REPRODUCTIBLE avec le module random\n# Un générateur dédié, random.Random(graine), donne toujours la même suite pour la même graine :\n# c'est ce qui rend une simulation rejouable (et un bug reproductible).\nimport random\n\n\ndef mesure_simulee(graine, base, bruit):\n    \"\"\"base + un écart aléatoire entre -bruit et +bruit (loi uniforme). Même graine = même résultat.\"\"\"\n    generateur = random.___(graine)\n    return base + generateur.___(-bruit, bruit)\n",
 "bonus_b2_lignes.py": "# Bonus B2 : lire des lignes « nom=valeur » en signalant les lignes invalides sans planter\ndef lire_lignes(lignes):\n    \"\"\"Renvoie (mesures, erreurs) : mesures = {nom: float} ; erreurs = un message par ligne invalide,\n    de la forme  ligne 2 : invalide ('b')  (le numéro commence à 1, la ligne est affichée avec repr).\"\"\"\n    mesures = {}\n    erreurs = []\n    for numero, ligne in enumerate(lignes, start=___):\n        try:\n            nom, texte = ligne.split(\"=\")\n            mesures[nom.strip()] = float(texte)\n        except ___:\n            erreurs.append(f\"ligne {numero} : invalide ({ligne!r})\")\n    return mesures, erreurs\n",
 "bonus_b3_valider_mode.py": "# Bonus B3 : un message d'erreur qui aide à corriger\ndef valider_mode(mode, autorises):\n    \"\"\"Renvoie mode s'il est dans autorises (un ensemble). Sinon lève ValueError avec exactement ce message :\n    mode 'XYZ' inconnu ; modes autorisés : AUTO, MANUAL, RTL     (modes triés, séparés par \", \")\"\"\"\n    if mode ___ autorises:\n        raise ValueError(f\"mode {mode!r} inconnu ; modes autorisés : \" + \", \".___(sorted(autorises)))\n    return mode\n"
}''')

HARNAIS = r'''
import builtins, json, runpy, sys, types

def _input(invite=""):
    sys.stdout.write(str(invite))
    ligne = sys.stdin.readline()
    if ligne == "":
        raise EOFError("le programme demande plus de saisies qu'il n'en reçoit")
    ligne = ligne.rstrip("\n")
    sys.stdout.write(ligne + "\n")
    sys.stdout.flush()
    return ligne

builtins.input = _input
chemin, sortie = sys.argv[1], sys.argv[2]
espace = runpy.run_path(chemin, run_name="__main__")
res = {}
for nom, v in espace.items():
    if nom.startswith("__") or isinstance(v, (types.ModuleType, types.FunctionType, type)):
        continue
    res[nom] = {"type": type(v).__name__, "repr": repr(v)[:5000]}
json.dump(res, open(sortie, "w", encoding="utf-8"))
'''

EVAL = r'''
import contextlib, io, json, math, runpy, sys
chemin, code = sys.argv[1], sys.argv[2]
tampon = io.StringIO()


def essayer(f, *a, **k):
    try:
        return ("ok", f(*a, **k))
    except Exception as e:
        return ("exc", type(e).__name__, str(e))


try:
    with contextlib.redirect_stdout(tampon):
        espace = runpy.run_path(chemin, run_name="__importe__")
        espace.update({"nan": float("nan"), "inf": float("inf"), "math": math, "essayer": essayer})
        exec(code, espace)
    res = {"ok": True, "repr": repr(espace.get("RESULT"))}
except BaseException as e:
    res = {"exc": type(e).__name__, "msg": str(e)}
res["stdout"] = tampon.getvalue()
print("@@RES@@" + json.dumps(res), file=sys.__stdout__)
'''


def convertir(brut):
    sortie = {}
    for nom, info in brut.items():
        try:
            valeur = ast.literal_eval(info["repr"])
        except Exception:
            valeur = info["repr"]
        sortie[nom] = {"type": info["type"], "valeur": valeur}
    return sortie


def evaluer(fichier, code):
    source = fichier.read_text(encoding="utf-8")
    if "___" in source:
        raise PasEncore()
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        cible = d / fichier.name
        cible.write_text(source, encoding="utf-8")
        (d / "_eval.py").write_text(EVAL, encoding="utf-8")
        try:
            r = subprocess.run([sys.executable, "-I", "-X", "utf8", str(d / "_eval.py"), str(cible), code],
                               capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=10, cwd=d)
        except subprocess.TimeoutExpired:
            raise Echec("le programme ne s'arrête pas (plus de 10 secondes) : boucle infinie ?")
    lignes_ = [l for l in r.stdout.splitlines() if l.startswith("@@RES@@")]
    if not lignes_:
        raise Echec(f"le fichier s'arrête sur une erreur : {derniere_erreur(r.stderr)}. Lance-le toi-même pour la voir en entier.")
    info = json.loads(lignes_[-1][len("@@RES@@"):])
    if "exc" in info:
        if info["exc"] == "NameError":
            raise Echec(f"un nom est introuvable ({info['msg']}) : fonction mal nommée, ou ligne def supprimée ?")
        if info["exc"] == "SyntaxError":
            raise Echec(f"erreur de syntaxe dans ton fichier : {info['msg']}")
        raise Echec(f"{info['exc']} : {info['msg']} (lance ton fichier ou la fonction toi-même pour voir la ligne)")
    try:
        info["valeur"] = ast.literal_eval(info["repr"])
    except Exception:
        raise Echec(f"résultat non lisible : {info['repr']}")
    return info


class PasEncore(Exception):
    pass


class Echec(Exception):
    pass


# ------------------------------------------------------------------ exécution
def appliquer(source, valeurs):
    for nom, valeur in valeurs.items():
        motif = re.compile(rf"^{re.escape(nom)}\s*=.*$", re.M)
        if not motif.search(source):
            raise Echec(f"je ne retrouve plus la ligne  {nom} = ...  en haut de ton fichier. "
                        f"Ne supprime pas et ne renomme pas les variables de départ.")
        source = motif.sub(lambda _m: f"{nom} = {valeur!r}", source, count=1)
    return source


def derniere_erreur(stderr):
    lignes = [l for l in stderr.strip().splitlines() if l.strip()]
    if not lignes:
        return "erreur inconnue"
    message = lignes[-1]
    numero = None
    for l in lignes:
        m = re.search(r'File ".*", line (\d+)', l)
        if m and "runpy" not in l and "_harnais" not in l:
            numero = m.group(1)
    return f"{message} (ligne {numero})" if numero else message


def lancer(fichier, valeurs=None, saisies=""):
    source = fichier.read_text(encoding="utf-8")
    if "___" in source:
        raise PasEncore()
    if valeurs:
        source = appliquer(source, valeurs)
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        cible = d / fichier.name
        cible.write_text(source, encoding="utf-8")
        (d / "_harnais.py").write_text(HARNAIS, encoding="utf-8")
        sortie = d / "_sortie.json"
        try:
            r = subprocess.run([sys.executable, "-I", "-X", "utf8", str(d / "_harnais.py"), str(cible), str(sortie)],
                               input=saisies, capture_output=True, text=True, encoding="utf-8",
                               errors="replace", timeout=10, cwd=d)
        except subprocess.TimeoutExpired:
            raise Echec("le programme ne s'arrête pas (plus de 10 secondes) : boucle infinie ?")
        variables = {}
        if sortie.exists():
            variables = convertir(json.loads(sortie.read_text(encoding="utf-8")))
    if r.returncode != 0:
        raise Echec(f"le programme s'arrête sur une erreur : {derniere_erreur(r.stderr)}. "
                    f"Lance-le toi-même (python3 {fichier.name}) pour la voir en entier.")
    return r.stdout, variables


def lignes(texte):
    return [l.rstrip() for l in texte.splitlines()]


def lignes_non_vides(texte):
    return [l for l in lignes(texte) if l.strip()]


def compare_lignes(obtenu, attendu, contexte):
    if obtenu != attendu:
        detail = "\n".join(f"             attendu : {a!r}\n             reçu    : {o!r}"
                           for a, o in zip(attendu + [None] * len(obtenu), obtenu + [None] * len(attendu))
                           if a != o)
        raise Echec(f"{contexte.strip().rstrip(':').strip()} : l'affichage n'est pas celui demandé (espaces, accents et majuscules comptent).\n{detail}")


def var(variables, nom, contexte=""):
    if nom not in variables:
        raise Echec(f"{contexte}la variable {nom} n'existe pas à la fin du programme (nom mal écrit ?).")
    return variables[nom]


def attend_type_valeur(variables, nom, typ, valeur, contexte=""):
    v = var(variables, nom, contexte)
    if v["type"] != typ or v["valeur"] != valeur:
        raise Echec(f"{contexte}{nom} : attendu {valeur!r} de type {typ}, reçu {v['valeur']!r} de type {v['type']}.")


def attend_proche(variables, nom, valeur, contexte=""):
    v = var(variables, nom, contexte)
    if v["type"] not in ("int", "float") or not math.isclose(v["valeur"], valeur, rel_tol=1e-9, abs_tol=1e-9):
        attendu = f"{valeur:.10g}" if isinstance(valeur, float) else repr(valeur)
        raise Echec(f"{contexte}{nom} : attendu environ {attendu}, reçu {v['valeur']!r} ({v['type']}).")



CHAPITRES = {"A": "Définir une fonction", "B": "Portée, effets de bord, valeurs par défaut", "C": "Modules et imports",
             "D": "Exceptions", "E": "Valider les entrées", "F": "Projet : unites.py et son script de test"}
FICHIERS = {
    "E1": ("ex01_def.py", "A", "def et return"),
    "E2": ("ex02_arguments.py", "A", "Arguments par défaut et nommés"),
    "E3": ("ex03_effets_de_bord.py", "B", "Fonctions sans effet de bord"),
    "E4": ("ex04_defaut_modifiable.py", "B", "Le piège de la valeur par défaut []"),
    "E5": ("ex05_modules_standard.py", "C", "math, collections, datetime"),
    "E6": ("ex06_main_guard.py", "C", "Module et script : __main__"),
    "B1": ("bonus_b1_simulation.py", "C", "Bonus : mesure simulée reproductible"),
    "E7": ("ex07_try_except.py", "D", "try / except / else"),
    "E8": ("ex08_raise.py", "D", "raise avec un message utile"),
    "B2": ("bonus_b2_lignes.py", "D", "Bonus : lignes invalides signalées"),
    "E9": ("unites.py", "E", "Module unites (valider_distance)"),
    "B3": ("bonus_b3_valider_mode.py", "E", "Bonus : message d'erreur qui aide"),
    "E10": ("test_unites.py", "F", "Script de test de unites.py"),
}
ORDRE = ["E1", "E2", "E3", "E4", "E5", "E6", "B1", "E7", "E8", "B2", "E9", "B3", "E10"]


class Exc:
    """Attendu : une exception de ce type, dont le message contient ces morceaux de texte."""
    def __init__(self, nom, *contient):
        self.nom, self.contient = nom, contient

    def __repr__(self):
        return f"une exception {self.nom}" + (f" dont le message cite {', '.join(map(repr, self.contient))}" if self.contient else "")


def _pareil(obtenu, attendu):
    if isinstance(attendu, Exc):
        if not (isinstance(obtenu, (list, tuple)) and len(obtenu) == 3 and obtenu[0] == "exc"):
            return False, "aucune exception levée" if (isinstance(obtenu, (list, tuple)) and obtenu and obtenu[0] == "ok") else repr(obtenu)
        if obtenu[1] != attendu.nom:
            return False, f"exception {obtenu[1]} ({obtenu[2]!r})"
        manque = [x for x in attendu.contient if x not in obtenu[2]]
        if not obtenu[2].strip() or manque:
            return False, f"exception {obtenu[1]} mais le message {obtenu[2]!r} ne cite pas {', '.join(map(repr, manque)) or 'la valeur fautive'}"
        return True, ""
    if isinstance(attendu, (list, tuple)) and isinstance(obtenu, (list, tuple)) and type(obtenu) is type(attendu) and len(obtenu) == len(attendu):
        return all(_pareil(o, a)[0] for o, a in zip(obtenu, attendu)), repr(obtenu)
    if isinstance(attendu, bool) or isinstance(obtenu, bool) or isinstance(attendu, str) or attendu is None:
        return (obtenu == attendu and type(obtenu) is type(attendu)), repr(obtenu)
    if isinstance(attendu, float) and isinstance(obtenu, (int, float)):
        return math.isclose(obtenu, attendu, rel_tol=1e-9, abs_tol=1e-9), repr(obtenu)
    if isinstance(attendu, int) and type(obtenu) is int:
        return obtenu == attendu, repr(obtenu)
    return (obtenu == attendu and type(obtenu) is type(attendu)), repr(obtenu)


def controler(f, cas, avant=""):
    """cas : liste de (expression, attendu). Les expressions sont évaluées dans le fichier de l'élève."""
    code = avant + "\nRESULT = [" + ", ".join(e for e, _ in cas) + "]"
    info = evaluer(f, code)
    for (expr, attendu), obtenu in zip(cas, info["valeur"]):
        ok, vu = _pareil(obtenu, attendu)
        if not ok:
            if obtenu is None:
                vu = "None (la fonction renvoie None : il manque un return ?)"
            raise Echec(f"{expr} : attendu {attendu!r}, reçu {vu}.")
    return info


def t_E1(f):
    controler(f, [("message_pret()", "FlightBot prêt"),
                  ("kmh_vers_ms(36)", 10.0), ("kmh_vers_ms(0)", 0.0), ("kmh_vers_ms(90)", 25.0),
                  ("ms_vers_kmh(10)", 36.0), ("ms_vers_kmh(0.5)", 1.8), ("ms_vers_kmh(0)", 0.0),
                  ("distance_m(15, 60)", 900), ("distance_m(0, 100)", 0), ("distance_m(2.5, 4)", 10.0)])


def t_E2(f):
    controler(f, [("etat_batterie(20)", "OK"), ("etat_batterie(19)", "FAIBLE"), ("etat_batterie(100)", "OK"),
                  ("etat_batterie(30, 50)", "FAIBLE"), ("etat_batterie(30, seuil_pct=30)", "OK"),
                  ("etat_batterie(seuil_pct=10, batterie_pct=9)", "FAIBLE"),
                  ("moyenne([1, 2, 4])", 2.33), ("moyenne([1, 2, 4], 0)", 2.0), ("moyenne([1, 2, 4], decimales=1)", 2.3),
                  ("moyenne([5])", 5.0),
                  ('decrire("altitude", 120, "m")', "altitude : 120 m"), ('decrire("mode", "AUTO")', "mode : AUTO"),
                  ('decrire(valeur=5, nom="x", unite="s")', "x : 5 s"), ('decrire("v", 2.5, "m/s")', "v : 2.5 m/s")])


def t_E3(f):
    controler(f, [("avec_mesure([1, 2], 3)", [1, 2, 3]), ("avec_mesure([], 7)", [7]), ('avec_mesure(["a"], "b")', ["a", "b"]),
                  ("sans_doublons([3, 1, 3, 2, 1])", [3, 1, 2]), ("sans_doublons([])", []),
                  ('sans_doublons(["b", "a", "b"])', ["b", "a"]), ("sans_doublons([5, 5, 5])", [5]),
                  ("bornes([3, 1, 2])", (1, 3)), ("bornes([])", (None, None)), ("bornes([5])", (5, 5)), ("bornes([-2.5, 4])", (-2.5, 4))])
    code = ("a = [1, 2]; r1 = avec_mesure(a, 3)\n"
            "b = [3, 1, 3, 2]; r2 = sans_doublons(b)\n"
            "c = [4, 9, 2]; r3 = bornes(c)\n"
            "RESULT = [a, r1 is a, b, r2 is b, c]")
    info = evaluer(f, code)
    a, r1_est_a, b, r2_est_b, c = info["valeur"]
    if a != [1, 2] or r1_est_a:
        raise Echec("avec_mesure a MODIFIÉ la liste reçue (ou l'a renvoyée telle quelle) : elle doit renvoyer une NOUVELLE liste et laisser mesures intacte.")
    if b != [3, 1, 3, 2] or r2_est_b:
        raise Echec("sans_doublons a MODIFIÉ la liste reçue : elle doit construire une nouvelle liste.")
    if c != [4, 9, 2]:
        raise Echec("bornes a MODIFIÉ la liste reçue (as-tu utilisé .sort() ?) : elle doit seulement la lire.")


def t_E4(f):
    controler(f, [('ajouter_alerte("x")', ["x"]), ('ajouter_alerte("y")', ["y"]), ('ajouter_alerte("z", [])', ["z"]),
                  ('ajouter_alerte("w", ["a"])', ["a", "w"])])
    info = evaluer(f, 'RESULT = [ajouter_alerte("x"), ajouter_alerte("y"), ajouter_alerte("z")]')
    if info["valeur"] != [["x"], ["y"], ["z"]]:
        raise Echec(f"les appels sans liste se mélangent : reçu {info['valeur']!r}. La valeur par défaut est partagée entre les appels (piège de []).")
    info = evaluer(f, 'V = []\najouter_alerte("v", V)\nL = ["a"]\nr = ajouter_alerte("b", L)\nRESULT = [L + V, r is L, all(not isinstance(d, (list, dict, set)) for d in (ajouter_alerte.__defaults__ or ()))]')
    L, est, defaut_sain = info["valeur"]
    if L != ["a", "b", "v"] or not est:
        raise Echec("quand on fournit une liste, la fonction doit l'utiliser (ajouter à CETTE liste) et la renvoyer.")
    if not defaut_sain:
        raise Echec("la valeur par défaut du paramètre alertes est une liste (ou un dictionnaire, un ensemble) : utilise None puis crée la liste dans la fonction.")


def t_E5(f):
    controler(f, [("trajet_horizontal_m(3, 4)", 5.0), ("trajet_horizontal_m(0, 0)", 0.0), ("trajet_horizontal_m(-6, 8)", 10.0),
                  ("minutes_necessaires(600, 10)", 1), ("minutes_necessaires(601, 10)", 2), ("minutes_necessaires(0, 5)", 0),
                  ("minutes_necessaires(1, 10)", 1), ("minutes_necessaires(3000, 10)", 5),
                  ('occurrences(["a", "b", "a"])', {"a": 2, "b": 1}), ("occurrences([])", {}),
                  ('occurrences(["gps", "gps", "gps"])', {"gps": 3}),
                  ('duree_minutes("2026-12-23T10:00:00", "2026-12-23T10:45:30")', 45.5),
                  ('duree_minutes("2026-12-23T23:30:00", "2026-12-24T00:15:00")', 45.0),
                  ('duree_minutes("2026-12-23T10:00:00", "2026-12-23T10:00:00")', 0.0)])


def t_E6(f):
    info = evaluer(f, "RESULT = kmh_vers_ms(36)")
    if info["stdout"].strip():
        raise Echec(f"quand on IMPORTE le fichier, il affiche {info['stdout'].strip()!r} : un module ne doit rien afficher à l'import (garde if __name__ == \"__main__\" et ligne print du bas).")
    if info["valeur"] != 10.0:
        raise Echec(f"kmh_vers_ms(36) : attendu 10.0, reçu {info['valeur']!r}.")
    sortie, _ = lancer(f)
    obtenu = lignes_non_vides(sortie)
    if obtenu != ["Démo : 36 km/h = 10.0 m/s"]:
        raise Echec(f"quand on LANCE le fichier, il doit afficher exactement une ligne « Démo : 36 km/h = 10.0 m/s » ; affiché : {obtenu!r}.")


def t_B1(f):
    import random
    cas = []
    for g, base, bruit in [(1, 100, 2), (2, 100, 2), (42, 0, 5), (7, -10, 0.5), (1, 100, 0), (123, 50.5, 10)]:
        cas.append((f"mesure_simulee({g}, {base}, {bruit})", base + random.Random(g).uniform(-bruit, bruit)))
    controler(f, cas)
    info = evaluer(f, "RESULT = [mesure_simulee(g, 0, 1) for g in range(30)]")
    if len(set(info["valeur"])) < 25:
        raise Echec("des graines différentes devraient donner des mesures différentes.")


def t_E7(f):
    controler(f, [('lire_nombre("12.5")', 12.5), ('lire_nombre("abc")', 0.0), ('lire_nombre("", -1)', -1), ('lire_nombre(" 7 ")', 7.0),
                  ('lire_nombre("1e3")', 1000.0), ('lire_nombre("x", defaut=5)', 5),
                  ("diviser(6, 3)", 2.0), ("diviser(1, 0)", None), ("diviser(0, 5)", 0.0), ("diviser(7, 2)", 3.5), ("diviser(-3, 0)", None),
                  ('lire_mesures(["1", "x", "2.5", ""])', ([1.0, 2.5], ["x", ""])), ("lire_mesures([])", ([], [])),
                  ('lire_mesures(["a", "b"])', ([], ["a", "b"])), ('lire_mesures(["3", "4"])', ([3.0, 4.0], []))])


def t_E8(f):
    controler(f, [("racine(9)", 3.0), ("racine(0)", 0.0), ("racine(2.25)", 1.5),
                  ("essayer(racine, -4)", Exc("ValueError", "-4")), ("essayer(racine, -0.5)", Exc("ValueError", "-0.5")),
                  ("pourcentage_valide(50)", 50), ("pourcentage_valide(0)", 0), ("pourcentage_valide(100)", 100), ("pourcentage_valide(55.5)", 55.5),
                  ("essayer(pourcentage_valide, True)", Exc("TypeError", "True")), ('essayer(pourcentage_valide, "50")', Exc("TypeError", "50")),
                  ("essayer(pourcentage_valide, None)", Exc("TypeError", "None")),
                  ("essayer(pourcentage_valide, 150)", Exc("ValueError", "150")), ("essayer(pourcentage_valide, -0.1)", Exc("ValueError", "-0.1")),
                  ("essayer(pourcentage_valide, 100.0001)", Exc("ValueError", "100.0001")),
                  ('lire_entier_positif("12")', 12), ('lire_entier_positif(" 7 ")', 7),
                  ('essayer(lire_entier_positif, "0")', Exc("ValueError", "0")), ('essayer(lire_entier_positif, "-3")', Exc("ValueError", "-3")),
                  ('essayer(lire_entier_positif, "abc")', Exc("ValueError")), ('essayer(lire_entier_positif, "4.5")', Exc("ValueError"))])


def t_B2(f):
    controler(f, [('lire_lignes(["a=1", "b", "c=x", " d = 2.5 ", "e=1=2", "", "f=3"])',
                   ({"a": 1.0, "d": 2.5, "f": 3.0},
                    ["ligne 2 : invalide ('b')", "ligne 3 : invalide ('c=x')", "ligne 5 : invalide ('e=1=2')", "ligne 6 : invalide ('')"])),
                  ('lire_lignes(["x=1"])', ({"x": 1.0}, [])), ("lire_lignes([])", ({}, [])),
                  ('lire_lignes(["zzz"])', ({}, ["ligne 1 : invalide ('zzz')"]))])


def t_E9(f):
    info = evaluer(f, "RESULT = 1")
    if info["stdout"].strip():
        raise Echec(f"le module affiche {info['stdout'].strip()!r} quand on l'importe : il ne doit rien afficher.")
    controler(f, [("type(valider_distance(5)).__name__", "float"), ("valider_distance(5)", 5.0), ("valider_distance(2.5)", 2.5), ("valider_distance(1e-9)", 1e-9),
                  ("essayer(valider_distance, True)", Exc("TypeError", "True")), ("essayer(valider_distance, False)", Exc("TypeError", "False")),
                  ('essayer(valider_distance, "5")', Exc("TypeError", "5")), ("essayer(valider_distance, None)", Exc("TypeError", "None")),
                  ("essayer(valider_distance, [1])", Exc("TypeError")),
                  ("essayer(valider_distance, nan)", Exc("ValueError", "nan")), ("essayer(valider_distance, inf)", Exc("ValueError", "inf")),
                  ("essayer(valider_distance, -inf)", Exc("ValueError", "inf")),
                  ("essayer(valider_distance, 0)", Exc("ValueError", "0")), ("essayer(valider_distance, -1)", Exc("ValueError", "-1")),
                  ("essayer(valider_distance, -0.0)", Exc("ValueError")), ("essayer(valider_distance, -250.5)", Exc("ValueError", "-250.5")),
                  ("m_vers_pieds(0.3048)", 1.0), ("m_vers_pieds(100)", 328.0839895013123), ("pieds_vers_m(100)", 30.48),
                  ("km_vers_m(1.5)", 1500.0), ("km_vers_m(2)", 2000.0),
                  ("essayer(km_vers_m, -1)", Exc("ValueError", "-1")), ("essayer(km_vers_m, True)", Exc("TypeError")),
                  ("essayer(m_vers_pieds, nan)", Exc("ValueError")), ("essayer(pieds_vers_m, 0)", Exc("ValueError"))])


def t_B3(f):
    controler(f, [('valider_mode("AUTO", {"AUTO", "RTL"})', "AUTO"),
                  ('essayer(valider_mode, "XYZ", {"RTL", "AUTO", "MANUAL"})', Exc("ValueError")),
                  ('essayer(valider_mode, "", {"A"})', Exc("ValueError", "mode '' inconnu ; modes autorisés : A"))])
    info = evaluer(f, 'RESULT = essayer(valider_mode, "XYZ", {"RTL", "AUTO", "MANUAL"})[2]')
    attendu = "mode 'XYZ' inconnu ; modes autorisés : AUTO, MANUAL, RTL"
    if info["valeur"] != attendu:
        raise Echec(f"message attendu {attendu!r}, reçu {info['valeur']!r}.")


UNITES_REF = '''"""Module unites : conversions et validation des distances (FlightBot)."""
import math


def valider_distance(valeur_m):
    """Renvoie la distance (float) si elle est valide, sinon lève une exception avec un message utile."""
    if isinstance(valeur_m, bool) or not isinstance(valeur_m, (int, float)):
        raise TypeError(f"distance : un nombre est attendu, reçu {valeur_m!r}")
    if not math.isfinite(valeur_m):
        raise ValueError(f"distance : nombre fini attendu, reçu {valeur_m}")
    if valeur_m <= 0:
        raise ValueError(f"distance : strictement positive attendue, reçu {valeur_m}")
    return float(valeur_m)


def m_vers_pieds(m):
    """Mètres -> pieds (1 pied = 0,3048 m). Refuse les distances invalides."""
    return valider_distance(m) / 0.3048


def pieds_vers_m(pieds):
    """Pieds -> mètres. Refuse les distances invalides."""
    return valider_distance(pieds) * 0.3048


def km_vers_m(km):
    """Kilomètres -> mètres. Refuse les distances invalides."""
    return valider_distance(km) * 1000
'''
MUTANTS_UNITES = [
    ("accepte les booléens", "isinstance(valeur_m, bool) or ", ""),
    ("accepte nan (mais refuse l'infini)", "if not math.isfinite(valeur_m):", "if valeur_m in (math.inf, -math.inf):"),
    ("accepte l'infini (mais refuse nan)", "if not math.isfinite(valeur_m):", "if math.isnan(valeur_m):"),
    ("accepte la distance 0", "valeur_m <= 0", "valeur_m < 0"),
    ("accepte les distances négatives (mais refuse 0)", "valeur_m <= 0", "valeur_m == 0"),
    ("lève ValueError au lieu de TypeError pour un booléen", 'raise TypeError(f"distance : un nombre', 'raise ValueError(f"distance : un nombre'),
    ("renvoie un int et non un float", "return float(valeur_m)", "return valeur_m"),
    ("km_vers_m se trompe de facteur", "* 1000", "* 100"),
    ("m_vers_pieds se trompe de sens", "valider_distance(m) / 0.3048", "valider_distance(m) * 0.3048"),
    ("pieds_vers_m se trompe de sens", "valider_distance(pieds) * 0.3048", "valider_distance(pieds) / 0.3048"),
]


def _lancer_script(nom_script, source_script, source_unites):
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        (d / nom_script).write_text(source_script, encoding="utf-8")
        (d / "unites.py").write_text(source_unites, encoding="utf-8")
        try:
            r = subprocess.run([sys.executable, "-X", "utf8", "-E", "-s", nom_script], capture_output=True, text=True,
                               encoding="utf-8", errors="replace", timeout=10, cwd=d)
        except subprocess.TimeoutExpired:
            raise Echec("le script ne s'arrête pas (plus de 10 secondes).")
    return r


def _ligne_fautive(stderr):
    lignes_ = [l for l in stderr.strip().splitlines() if l.strip()]
    code = ""
    for i, l in enumerate(lignes_):
        if l.lstrip().startswith("File ") and "test_unites.py" in l and i + 1 < len(lignes_) and lignes_[i + 1].startswith("    "):
            code = lignes_[i + 1].strip()
    return (lignes_[-1] if lignes_ else "erreur inconnue") + (f"  [ligne : {code}]" if code else "")


def t_E10(f):
    source = f.read_text(encoding="utf-8")
    if "___" in source:
        raise PasEncore()
    unites = f.parent / "unites.py"
    if not unites.exists():
        raise Echec("unites.py est introuvable dans le même dossier : fais d'abord l'exercice 9.")
    unites_src = unites.read_text(encoding="utf-8")
    if "___" in unites_src:
        raise Echec("unites.py contient encore des blancs ___ : termine d'abord l'exercice 9.")
    r = _lancer_script("test_unites.py", source, UNITES_REF)
    if r.returncode != 0 or r.stdout.strip() != "Tous les tests passent":
        raise Echec("avec une version CORRECTE de unites.py, ton script échoue : tes valeurs attendues ou tes types d'exceptions sont faux. "
                    + _ligne_fautive(r.stderr))
    r = _lancer_script("test_unites.py", source, unites_src)
    if r.returncode != 0 or r.stdout.strip() != "Tous les tests passent":
        raise Echec("ton script réussit avec la version de référence mais échoue avec TON unites.py (exercice 9) : "
                    + _ligne_fautive(r.stderr))
    for description, ancien, nouveau in MUTANTS_UNITES:
        assert ancien in UNITES_REF
        r = _lancer_script("test_unites.py", source, UNITES_REF.replace(ancien, nouveau, 1))
        if r.returncode == 0:
            raise Echec(f"ton script ne détecte pas ce bug de unites.py : « {description} ». Ajoute ou corrige un test pour qu'il échoue dans ce cas.")


TESTS = {k: globals()[f"t_{k}"] for k in ORDRE}
BONUS = {"B1", "B2", "B3"}


def initialiser(dossier):
    d = Path(dossier).expanduser()
    d.mkdir(parents=True, exist_ok=True)
    crees, gardes = 0, 0
    for nom, texte in SQUELETTES.items():
        p = d / nom
        if p.exists():
            gardes += 1
            continue
        p.write_text(texte, encoding="utf-8")
        crees += 1
    print(f"Dossier : {d.resolve()}")
    print(f"{crees} fichier(s) créé(s), {gardes} déjà présent(s) (jamais écrasés).")
    print("Ouvre-les dans ton éditeur, remplis les blancs ___ et vérifie avec :")
    print(f"    python3 {Path(sys.argv[0]).name} {d}")


def main():
    args = sys.argv[1:]
    if not args or args[0] in ("-h", "--help"):
        print(__doc__)
        sys.exit(0 if args else 1)
    if args[0] == "--init":
        initialiser(args[1] if len(args) > 1 else "m4_exercices")
        return
    dossier = Path(args[0]).expanduser()
    if not dossier.is_dir():
        print(f"Dossier introuvable : {dossier}")
        print(f"Crée-le d'abord avec :  python3 {Path(sys.argv[0]).name} --init {dossier}")
        sys.exit(1)
    demandes = [a.upper() for a in args[1:]]
    ids = list(ORDRE)
    if demandes:
        sel = []
        for d in demandes:
            if d in TESTS:
                sel.append(d)
            elif d in CHAPITRES:
                sel += [i for i in ORDRE if FICHIERS[i][1] == d]
            else:
                print(f"Argument inconnu : {d} (chapitres A à F, exercices E1 à E10, bonus B1 à B3)")
                sys.exit(1)
        ids = [i for i in ORDRE if i in sel]
    resultats = []
    for i in ids:
        nom, chap, titre = FICHIERS[i]
        f = dossier / nom
        if not f.exists():
            resultats.append((i, "ABSENT", f"fichier {nom} introuvable dans {dossier}"))
            continue
        try:
            TESTS[i](f)
            resultats.append((i, "OK", ""))
        except PasEncore:
            resultats.append((i, "PAS ENCORE", "il reste des blancs ___ à remplir" if i != "E9" else "lance le fichier et lis la première erreur"))
        except Echec as e:
            resultats.append((i, "ECHEC", str(e)))
        except Exception as e:
            resultats.append((i, "ECHEC", f"{type(e).__name__}: {e}"))
    courant = None
    marques = {"OK": "[OK]        ", "ECHEC": "[ECHEC]     ", "PAS ENCORE": "[pas encore]", "ABSENT": "[absent]    "}
    for i, statut, msg in resultats:
        chap = FICHIERS[i][1]
        if chap != courant:
            courant = chap
            print(f"\n=== Chapitre {chap} : {CHAPITRES[chap]} ===")
        etiquette = "[bonus]     " if (i in BONUS and statut != "OK") else marques[statut]
        print(f"{etiquette} {i} {FICHIERS[i][2]}")
        if msg:
            print(f"             -> {msg}")
    obligatoires = [r for r in resultats if r[0] not in BONUS]
    bonus = [r for r in resultats if r[0] in BONUS]
    ok = sum(1 for r in obligatoires if r[1] == "OK")
    if obligatoires:
        print(f"\nRésultat : {ok}/{len(obligatoires)} exercices obligatoires réussis.")
    else:
        print()
    if bonus:
        print(f"Bonus    : {sum(1 for r in bonus if r[1] == 'OK')}/{len(bonus)} réussis (facultatifs, hors score).")
    sys.exit(0 if ok == len(obligatoires) else 1)


if __name__ == "__main__":
    main()
