"""
Vérificateur du module M3 (Structures de données) - FlightBot.

Étape 1 : créer le dossier des exercices (squelettes avec des blancs ___) :
    python3 verif_m3.py --init                 -> crée le dossier  m3_exercices/
    python3 verif_m3.py --init mon_dossier     -> crée mon_dossier/
(il n'écrase JAMAIS un fichier existant : tes réponses sont en sécurité)

Étape 2 : vérifier ton travail :
    python3 verif_m3.py m3_exercices           -> tout
    python3 verif_m3.py m3_exercices E          -> un chapitre (A à H)
    python3 verif_m3.py m3_exercices E3 E5     -> certains exercices (E1 à E10, bonus B1 à B3)

Il ne modifie jamais tes fichiers. Il en exécute une COPIE temporaire dans laquelle il remplace les valeurs de
départ (les lignes  nom = valeur  en haut du fichier), il envoie des saisies au clavier, ou il appelle tes
fonctions avec ses propres valeurs : ne renomme donc pas ces variables ni ces fonctions.
Rien à installer : bibliothèque standard de Python (3.9 ou plus récent). Tout se passe sur ordinateur.
"""
import os, sys
# Robustesse : ne pas laisser un fichier de l'élève (types.py, json.py, random.py...) masquer la bibliothèque standard
_ici = os.path.dirname(os.path.abspath(__file__))
sys.path[:] = [_p for _p in sys.path if os.path.abspath(_p or ".") != _ici]

import ast
import json
import math
import re
import subprocess
import sys
import tempfile
from pathlib import Path

SQUELETTES = json.loads(r'''{
 "ex01_listes.py": "# Exercice 1 : les listes de base\n# Le vérificateur remplacera mesures et nouvelle_mesure : garde ces noms.\nmesures = [12.5, 13.1, 11.8]\nnouvelle_mesure = 14.0\n\nmesures.___(nouvelle_mesure)         # ajoute la nouvelle mesure à la FIN de la liste\npremiere = mesures[___]              # la première mesure (quel indice ?)\nderniere = mesures[___]              # la dernière mesure, sans calculer la longueur (indice négatif)\nnombre = ___(mesures)                # combien de mesures dans la liste\nmoyenne = ___(mesures) / nombre      # la moyenne (somme / nombre)\n",
 "ex02_parcours.py": "# Exercice 2 : parcourir une liste\n# Le vérificateur remplacera altitudes_m et seuil_m : garde ces noms.\naltitudes_m = [80.0, 112.0, 95.5, 130.2, 101.0]\nseuil_m = 100\n\ndepassements = []\nfor altitude_m in ___:\n    if altitude_m ___ seuil_m:                 # STRICTEMENT au-dessus du seuil\n        depassements.___(altitude_m)\n\nnombre_depassements = len(___)\nposition_max = altitudes_m.___(max(altitudes_m))     # numéro (indice) de la plus grande valeur\n",
 "ex03_decoupage.py": "# Exercice 3 : le découpage (slicing). Rappel : la FIN est exclue, comme dans range.\n# Le vérificateur remplacera mesures (au moins 6 valeurs) : garde ce nom.\n# Attention : mesures elle-même ne doit pas être modifiée.\nmesures = [3, 8, 1, 9, 4, 7, 2]\n\ntrois_premieres = mesures[___]       # les 3 premières valeurs\ndeux_dernieres = mesures[___]        # les 2 dernières valeurs\ninversee = mesures[___]              # la liste à l'envers\nune_sur_deux = mesures[___]          # les valeurs d'indice 0, 2, 4, ...\nsans_extremes = mesures[___]         # sans la première ni la dernière valeur\ntriee = ___(mesures)                 # une NOUVELLE liste triée (croissant) ; mesures reste intacte\n",
 "ex04_alias_copie.py": "# Exercice 4 : alias et copies\n# Le vérificateur remplacera reference (liste de nombres) et nb_colonnes : garde ces noms.\nreference = [10, 20, 30]\nnb_colonnes = 3\n\n# 1) essai doit être une COPIE de reference : modifier essai ne doit PAS modifier reference.\nessai = ___\nessai.append(40)\nessai[0] = 99\n\n# 2) Une grille de 3 lignes et nb_colonnes colonnes, remplie de 0.\n#    Chaque ligne doit être une liste DIFFÉRENTE (sinon modifier une ligne les modifie toutes).\ngrille = []\nfor numero_ligne in range(3):\n    grille.append(___)\ngrille[0][0] = 1\n",
 "ex05_tuples_ensembles.py": "# Exercice 5 : tuples et ensembles\n# Le vérificateur remplacera waypoint, capteurs_a et capteurs_b : garde ces noms.\nwaypoint = (-11.66, 27.48, 120)          # (latitude, longitude, altitude en m)\ncapteurs_a = {\"gps\", \"baro\", \"imu\"}\ncapteurs_b = {\"imu\", \"lidar\"}\n\nlat, lon, alt = ___                      # déballe le tuple en trois variables\nwaypoint_haut = (lat, lon, ___)          # même point, 50 m plus haut (un tuple ne se modifie pas : on en fabrique un autre)\ncommuns = capteurs_a ___ capteurs_b      # dans A ET dans B\ntous = capteurs_a ___ capteurs_b         # dans A OU dans B\nseulement_a = capteurs_a ___ capteurs_b  # dans A mais PAS dans B\n",
 "ex06_dictionnaire.py": "# Exercice 6 : un dictionnaire de capteurs\n# Le vérificateur remplacera table et requis : garde ces noms.\ntable = {\"gps\": 8, \"baro\": 101.3, \"imu\": 0.02}       # dernière valeur de chaque capteur\nrequis = [\"gps\", \"baro\", \"imu\", \"lidar\"]             # capteurs qui DEVRAIENT être présents\n\nmanquants = []\nfor nom in requis:\n    if nom ___ table:                                # le capteur est-il absent de la table ?\n        manquants.append(nom)\n\ntable[\"lidar\"] = ___                                 # ajoute le lidar avec la valeur 4.2\nsonar = table.___(\"sonar\", -1)                       # valeur du sonar, ou -1 s'il n'existe pas (sans erreur !)\nnb_capteurs = len(___)                               # combien de capteurs dans la table maintenant\n",
 "ex07_texte.py": "# Exercice 7 : lire une ligne de texte de capteurs\n# Une ligne contient des mesures  nom=valeur  séparées par des points-virgules, avec des espaces parasites.\n# Le vérificateur remplacera ligne : garde ce nom.\nligne = \"gps=8; baro=101.3 ;imu=0.02\"\n\nmesures = {}\nfor morceau in ligne.___(\";\"):                       # coupe la ligne en morceaux\n    nom, valeur = morceau.___().split(\"=\")           # enlève les espaces autour, puis coupe sur le =\n    mesures[nom.strip()] = ___(valeur)               # la valeur devient un nombre à virgule\nresume = \", \".___(mesures)                           # les noms collés avec \", \" : \"gps, baro, imu\"\n",
 "ex08_comprehensions.py": "# Exercice 8 : compréhensions de liste et de dictionnaire\n# Le vérificateur remplacera altitudes_m et seuil_m : garde ces noms.\naltitudes_m = [80.0, 112.0, 95.5, 130.2, 101.0, 80.0]\nseuil_m = 100\n\nen_pieds = [round(a / ___, 1) for a in altitudes_m]        # chaque altitude en pieds (÷ 0.3048), 1 décimale\nhautes = [a for a in altitudes_m if a ___ seuil_m]         # seulement celles STRICTEMENT au-dessus du seuil\ntable_ft = {a: ___ for a in altitudes_m}                   # clé : altitude en m ; valeur : la même en pieds (1 décimale)\n",
 "ex09_fonctions.py": "# Exercice 9 : trois petites fonctions (la porte de sortie du module)\n# AVANT le module M4 (qui expliquera tout sur def) : une fonction est un bloc NOMMÉ qui reçoit des valeurs\n# (les paramètres, entre parenthèses) et RENVOIE un résultat avec return.\n# Complète les blancs. Ne change ni les noms ni les paramètres. N'écris ni print ni input dans ces fonctions.\n# Elles ne doivent PAS modifier les valeurs reçues.\n\ndef compter_mots(texte):\n    \"\"\"Renvoie un dictionnaire {mot: nombre d'occurrences}. Mots en minuscules, séparés par des espaces.\"\"\"\n    comptes = {}\n    for mot in texte.___().split():\n        comptes[mot] = comptes.get(mot, ___) + 1\n    return ___\n\n\ndef uniques_tries(valeurs):\n    \"\"\"Renvoie la liste des valeurs DISTINCTES, triée par ordre croissant.\"\"\"\n    return ___(set(valeurs))\n\n\ndef max_par_capteur(mesures):\n    \"\"\"mesures : liste de paires (capteur, valeur). Renvoie {capteur: plus grande valeur vue}.\"\"\"\n    maxima = {}\n    for capteur, valeur in mesures:\n        if capteur not in maxima or valeur ___ maxima[capteur]:\n            maxima[capteur] = ___\n    return ___\n",
 "ex10_tableau_capteurs.py": "# Exercice 10 : la table de bord des capteurs (projet du module 3)\n# Lis des lignes de la forme   nom valeur   (par exemple   gps 8   ou   baro 101.3 ) jusqu'à   fin .\n# Pour chaque capteur, garde la DERNIÈRE valeur et la PLUS GRANDE valeur. À la fin, affiche :\n#   === Table des capteurs ===\n#   baro  : dernière  101.3 | max  101.5      (capteurs triés par nom ; nom sur 6 caractères à gauche ;\n#   gps   : dernière    9.0 | max    9.0       valeurs sur 6 caractères à droite avec 1 décimale)\n#   Capteurs actifs : baro, gps                (triés, séparés par \", \")\n#   Waypoint maison : lat -11.6600, lon 27.4800, alt 0 m\n# S'il n'y a eu aucune ligne : affiche seulement   Aucune mesure\n# SIMULATION : ces valeurs sont tapées par toi, aucun capteur réel n'est lu.\nWAYPOINT_MAISON = (-11.66, 27.48, 0)\n\nderniere = {}\nmaximum = {}\nactifs = set()\nwhile True:\n    ligne = input(\"Mesure (nom valeur) ou fin : \")\n    if ligne == \"fin\":\n        break\n    nom, texte_valeur = ligne.___()\n    valeur = float(texte_valeur)\n    derniere[___] = valeur\n    if nom not in maximum or valeur > maximum[nom]:\n        maximum[nom] = ___\n    actifs.___(nom)\n\nif len(derniere) == 0:\n    print(\"Aucune mesure\")\nelse:\n    print(\"=== Table des capteurs ===\")\n    for nom in ___(derniere):\n        print(f\"{nom:<6}: dernière {derniere[nom]:>6.1f} | max {maximum[nom]:>6.1f}\")\n    print(\"Capteurs actifs : \" + \", \".___(sorted(actifs)))\n    lat, lon, alt = WAYPOINT_MAISON\n    print(f\"Waypoint maison : lat {lat:.4f}, lon {lon:.4f}, alt {alt} m\")\n",
 "bonus_b1_manquants.py": "# Bonus B1 : quels capteurs requis manquent ? (ensembles et clés de dictionnaire)\n# Le vérificateur remplacera requis (un ensemble) et actifs (un dictionnaire nom -> dernière valeur).\nrequis = {\"gps\", \"baro\", \"imu\", \"lidar\"}\nactifs = {\"gps\": 8, \"imu\": 0.02}\n\nmanquants = requis - ___                 # les capteurs requis qui ne sont PAS clés du dictionnaire\nif manquants:\n    print(\"Manquants : \" + \", \".join(sorted(manquants)))\nelse:\n    print(\"Tous les capteurs sont actifs\")\n",
 "bonus_b2_mediane.py": "# Bonus B2 : la médiane (la valeur du milieu d'une série triée)\n# Si le nombre de valeurs est impair : la valeur du milieu. S'il est pair : la moyenne des deux valeurs du milieu.\n# Le vérificateur remplacera mesures (au moins une valeur) : garde ce nom.\nmesures = [7, 3, 9, 1, 5]\n\nordonnees = sorted(mesures)\nn = len(ordonnees)\nmilieu = ___ // 2\nif n % 2 == 1:\n    mediane = ordonnees[___]\nelse:\n    mediane = (ordonnees[milieu - 1] + ordonnees[___]) / 2\n",
 "bonus_b3_waypoint.py": "# Bonus B3 : lire un waypoint écrit sous forme de texte\n# Format :  ETIQUETTE:latitude,longitude,altitude   par exemple   WP1:-11.66,27.48,120\n# Le vérificateur remplacera ligne : garde ce nom.\nligne = \"WP1:-11.66,27.48,120\"\n\netiquette, coordonnees = ligne.split(___)\nlat_txt, lon_txt, alt_txt = coordonnees.split(___)\nwaypoint = (float(lat_txt), float(lon_txt), ___(alt_txt))     # un tuple de trois nombres à virgule\n"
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

APPEL = r'''
import ast, json, runpy, sys
espace = runpy.run_path(sys.argv[1], run_name="__importe__")
nom = sys.argv[2]
if nom not in espace or not callable(espace[nom]):
    print(json.dumps({"absente": True}))
    sys.exit(0)
args = ast.literal_eval(sys.argv[3])
avant = repr(args)
resultat = espace[nom](*args)
print(json.dumps({"repr": repr(resultat), "type": type(resultat).__name__, "modifie": repr(args) != avant}))
'''

def convertir(brut):
    import ast
    sortie = {}
    for nom, info in brut.items():
        try:
            valeur = ast.literal_eval(info["repr"])
        except Exception:
            valeur = info["repr"]
        sortie[nom] = {"type": info["type"], "valeur": valeur}
    return sortie


def appeler(fichier, fonction, args):
    source = fichier.read_text(encoding="utf-8")
    if "___" in source:
        raise PasEncore()
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        cible = d / fichier.name
        cible.write_text(source, encoding="utf-8")
        (d / "_appel.py").write_text(APPEL, encoding="utf-8")
        try:
            r = subprocess.run([sys.executable, "-I", "-X", "utf8", str(d / "_appel.py"), str(cible), fonction, repr(tuple(args))],
                               capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=10, cwd=d)
        except subprocess.TimeoutExpired:
            raise Echec(f"{fonction} ne s'arrête pas (plus de 10 secondes) : boucle infinie ?")
    if r.returncode != 0:
        raise Echec(f"{fonction}{tuple(args)!r} : le programme s'arrête sur une erreur : {derniere_erreur(r.stderr)}")
    lignes_ = [l for l in r.stdout.splitlines() if l.startswith("{")]
    if not lignes_:
        raise Echec(f"{fonction} : pas de résultat (as-tu bien écrit return ?)")
    info = json.loads(lignes_[-1])
    if info.get("absente"):
        raise Echec(f"la fonction {fonction} n'existe pas dans ton fichier (nom mal écrit ? ligne def supprimée ?)")
    import ast
    try:
        info["valeur"] = ast.literal_eval(info["repr"])
    except Exception:
        info["valeur"] = info["repr"]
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



CHAPITRES = {"A": "Les listes", "B": "Découpage et tri", "C": "Alias et copies", "D": "Tuples et ensembles",
             "E": "Les dictionnaires", "F": "Les textes", "G": "Compréhensions", "H": "Projet : la table des capteurs"}
FICHIERS = {
    "E1": ("ex01_listes.py", "A", "Les listes de base"),
    "E2": ("ex02_parcours.py", "A", "Parcourir une liste"),
    "E3": ("ex03_decoupage.py", "B", "Découpage (slicing) et tri"),
    "B2": ("bonus_b2_mediane.py", "B", "Bonus : la médiane"),
    "E4": ("ex04_alias_copie.py", "C", "Alias et copies"),
    "E5": ("ex05_tuples_ensembles.py", "D", "Tuples et ensembles"),
    "B1": ("bonus_b1_manquants.py", "D", "Bonus : capteurs manquants"),
    "E6": ("ex06_dictionnaire.py", "E", "Un dictionnaire de capteurs"),
    "E7": ("ex07_texte.py", "F", "Lire une ligne de capteurs"),
    "B3": ("bonus_b3_waypoint.py", "F", "Bonus : lire un waypoint"),
    "E8": ("ex08_comprehensions.py", "G", "Compréhensions"),
    "E9": ("ex09_fonctions.py", "H", "Trois fonctions (porte de sortie)"),
    "E10": ("ex10_tableau_capteurs.py", "H", "Table des capteurs"),
}
ORDRE = ["E1", "E2", "E3", "B2", "E4", "E5", "B1", "E6", "E7", "B3", "E8", "E9", "E10"]


def egal(v, nom, valeur, ctx=""):
    x = var(v, nom, ctx)
    if x["type"] != type(valeur).__name__ or x["valeur"] != valeur:
        raise Echec(f"{ctx}{nom} : attendu {valeur!r} ({type(valeur).__name__}), reçu {x['valeur']!r} ({x['type']}).")


def proche(v, nom, valeur, ctx=""):
    x = var(v, nom, ctx)
    ok = x["type"] in ("int", "float") and math.isclose(x["valeur"], valeur, rel_tol=1e-9, abs_tol=1e-9)
    if not ok:
        raise Echec(f"{ctx}{nom} : attendu environ {valeur!r}, reçu {x['valeur']!r} ({x['type']}).")


def t_E1(f):
    for mesures, nouvelle in [([12.5, 13.1, 11.8], 14.0), ([5.0], 6.5), ([1.0, 2.0, 3.0, 4.0], 10.0), ([100.0, 90.0], 80.0)]:
        ctx = f"avec mesures = {mesures} et nouvelle_mesure = {nouvelle} : "
        _, v = lancer(f, {"mesures": mesures, "nouvelle_mesure": nouvelle})
        final = mesures + [nouvelle]
        egal(v, "mesures", final, ctx)
        egal(v, "premiere", final[0], ctx)
        egal(v, "derniere", final[-1], ctx)
        egal(v, "nombre", len(final), ctx)
        proche(v, "moyenne", sum(final) / len(final), ctx)


def t_E2(f):
    for alts, seuil in [([80.0, 112.0, 95.5, 130.2, 101.0], 100), ([100, 100, 100], 100), ([5.0], 3), ([50, 60, 70], 100),
                        ([120, 130, 130, 90], 100), ([-5, -2, -9], -3)]:
        ctx = f"avec altitudes_m = {alts} et seuil_m = {seuil} : "
        _, v = lancer(f, {"altitudes_m": alts, "seuil_m": seuil})
        dep = [a for a in alts if a > seuil]
        egal(v, "depassements", dep, ctx)
        egal(v, "nombre_depassements", len(dep), ctx)
        egal(v, "position_max", alts.index(max(alts)), ctx)


def t_E3(f):
    for m in [[3, 8, 1, 9, 4, 7, 2], [10, 20, 30, 40, 50, 60], [5, 4, 3, 2, 1, 0, -1, -2], [1.5, 0.5, 2.5, 3.5, 9.0, 4.0]]:
        ctx = f"avec mesures = {m} : "
        _, v = lancer(f, {"mesures": m})
        egal(v, "mesures", m, ctx + "la liste d'origine ne doit pas changer, ")
        egal(v, "trois_premieres", m[:3], ctx)
        egal(v, "deux_dernieres", m[-2:], ctx)
        egal(v, "inversee", m[::-1], ctx)
        egal(v, "une_sur_deux", m[::2], ctx)
        egal(v, "sans_extremes", m[1:-1], ctx)
        egal(v, "triee", sorted(m), ctx)


def t_B2(f):
    for m in [[7, 3, 9, 1, 5], [4, 1, 3, 2], [10], [2, 8], [5, 1, 9, 3, 7, 11], [-3, -1, -2], [1.5, 0.5, 2.5, 3.5]]:
        ctx = f"avec mesures = {m} : "
        _, v = lancer(f, {"mesures": m})
        o = sorted(m)
        med = o[len(o) // 2] if len(o) % 2 else (o[len(o) // 2 - 1] + o[len(o) // 2]) / 2
        proche(v, "mediane", med, ctx)


def t_E4(f):
    for ref, nb in [([10, 20, 30], 3), ([5], 4), ([1, 2, 3, 4], 2), ([7, 7], 5)]:
        ctx = f"avec reference = {ref} et nb_colonnes = {nb} : "
        _, v = lancer(f, {"reference": ref, "nb_colonnes": nb})
        egal(v, "reference", ref, ctx + "reference ne doit PAS changer (essai est-il une vraie copie ?) ")
        attendu = list(ref)
        attendu.append(40)
        attendu[0] = 99
        egal(v, "essai", attendu, ctx)
        grille = [[0] * nb for _ in range(3)]
        grille[0][0] = 1
        egal(v, "grille", grille, ctx + "(chaque ligne doit être une liste différente) ")


def t_E5(f):
    for wp, a, b in [((-11.66, 27.48, 120), {"gps", "baro", "imu"}, {"imu", "lidar"}), ((0.0, 1.5, 0), {"x"}, {"y"}),
                     ((10.5, -3.25, 300), {"a", "b", "c"}, {"a", "b", "c"}), ((1.0, 2.0, 3), set(), {"z"})]:
        ctx = f"avec waypoint = {wp}, capteurs_a = {a}, capteurs_b = {b} : "
        _, v = lancer(f, {"waypoint": wp, "capteurs_a": a, "capteurs_b": b})
        egal(v, "lat", wp[0], ctx)
        egal(v, "lon", wp[1], ctx)
        egal(v, "alt", wp[2], ctx)
        egal(v, "waypoint_haut", (wp[0], wp[1], wp[2] + 50), ctx)
        egal(v, "communs", a & b, ctx)
        egal(v, "tous", a | b, ctx)
        egal(v, "seulement_a", a - b, ctx)


def t_B1(f):
    for req, act in [({"gps", "baro", "imu", "lidar"}, {"gps": 8, "imu": 0.02}), ({"gps"}, {"gps": 1}),
                     ({"gps", "imu"}, {"gps": 1, "imu": 2, "extra": 3}), ({"a", "b", "c"}, {})]:
        ctx = f"avec requis = {req} et actifs = {act} : "
        sortie, _ = lancer(f, {"requis": req, "actifs": act})
        man = req - set(act)
        attendu = ["Manquants : " + ", ".join(sorted(man))] if man else ["Tous les capteurs sont actifs"]
        compare_lignes(lignes_non_vides(sortie), attendu, ctx)


def t_E6(f):
    cas = [({"gps": 8, "baro": 101.3, "imu": 0.02}, ["gps", "baro", "imu", "lidar"]), ({"gps": 8}, ["gps", "baro", "lidar"]),
           ({"lidar": 1.0, "sonar": 3.0}, ["lidar", "sonar", "gps"]), ({}, ["gps"]), ({"gps": 8, "baro": 1.0}, ["gps", "baro"])]
    for table, requis in cas:
        ctx = f"avec table = {table} et requis = {requis} : "
        _, v = lancer(f, {"table": table, "requis": requis})
        t = dict(table)
        man = [n for n in requis if n not in t]
        t["lidar"] = 4.2
        egal(v, "manquants", man, ctx + "(calculés AVANT d'ajouter le lidar) ")
        egal(v, "table", t, ctx)
        egal(v, "sonar", t.get("sonar", -1), ctx)
        egal(v, "nb_capteurs", len(t), ctx)


def t_E7(f):
    for ligne in ["gps=8; baro=101.3 ;imu=0.02", "  lidar = 4.2  ", "a=1;b=2;c=3", " x=0.5 ; y = -2 ", "baro=1013.25"]:
        ctx = f"avec ligne = {ligne!r} : "
        _, v = lancer(f, {"ligne": ligne})
        d = {}
        for m in ligne.split(";"):
            n, val = m.strip().split("=")
            d[n.strip()] = float(val)
        egal(v, "mesures", d, ctx)
        egal(v, "resume", ", ".join(d), ctx)


def t_B3(f):
    for ligne in ["WP1:-11.66,27.48,120", "HOME:0.5,-3.25,0", "A:10,20,30.5"]:
        ctx = f"avec ligne = {ligne!r} : "
        _, v = lancer(f, {"ligne": ligne})
        e, co = ligne.split(":")
        a, b, c_ = co.split(",")
        egal(v, "etiquette", e, ctx)
        egal(v, "waypoint", (float(a), float(b), float(c_)), ctx)


def t_E8(f):
    for alts, seuil in [([80.0, 112.0, 95.5, 130.2, 101.0, 80.0], 100), ([100.0, 100.0], 100), ([50.0], 10), ([10.0, 20.0, 10.0], 15),
                        ([0.3048, 3.048], 1)]:
        ctx = f"avec altitudes_m = {alts} et seuil_m = {seuil} : "
        _, v = lancer(f, {"altitudes_m": alts, "seuil_m": seuil})
        egal(v, "en_pieds", [round(a / 0.3048, 1) for a in alts], ctx)
        egal(v, "hautes", [a for a in alts if a > seuil], ctx)
        egal(v, "table_ft", {a: round(a / 0.3048, 1) for a in alts}, ctx)


def verifier_appel(f, fonction, args, attendu, type_attendu, ctx=""):
    info = appeler(f, fonction, args)
    if info["type"] != type_attendu:
        raise Echec(f"{fonction}{tuple(args)!r} : doit renvoyer un {type_attendu}, reçu {info['valeur']!r} ({info['type']}).")
    if info["valeur"] != attendu:
        raise Echec(f"{fonction}{tuple(args)!r} : attendu {attendu!r}, reçu {info['valeur']!r}.")
    if info["modifie"]:
        raise Echec(f"{fonction}{tuple(args)!r} : la fonction a MODIFIÉ la valeur qu'elle a reçue ; elle ne doit que la lire.")


def t_E9(f):
    for texte in ["Gps gps BARO imu baro gps", "", " a  b a ", "UN un Un", "x"]:
        d = {}
        for m in texte.lower().split():
            d[m] = d.get(m, 0) + 1
        verifier_appel(f, "compter_mots", [texte], d, "dict")
    for vals in [[3, 1, 2, 3, 1], [], ["b", "a", "b"], [5], [2.5, 1.5, 2.5], [-1, -3, -1, 0]]:
        verifier_appel(f, "uniques_tries", [vals], sorted(set(vals)), "list")
    for ms in [[("gps", 8), ("baro", 101.3), ("gps", 9), ("baro", 100.0)], [], [("a", -5), ("a", -2), ("a", -9)], [("x", 1)],
               [("imu", 0.1), ("gps", 8), ("imu", 0.3), ("imu", 0.2)]]:
        d = {}
        for c_, val in ms:
            if c_ not in d or val > d[c_]:
                d[c_] = val
        verifier_appel(f, "max_par_capteur", [ms], d, "dict")


def attendu_table(lignes):
    der, mx, act = {}, {}, set()
    for l in lignes:
        n, t = l.split()
        x = float(t)
        der[n] = x
        if n not in mx or x > mx[n]:
            mx[n] = x
        act.add(n)
    if not der:
        return ["Aucune mesure"]
    out = ["=== Table des capteurs ==="]
    for n in sorted(der):
        out.append(f"{n:<6}: dernière {der[n]:>6.1f} | max {mx[n]:>6.1f}")
    out.append("Capteurs actifs : " + ", ".join(sorted(act)))
    out.append("Waypoint maison : lat -11.6600, lon 27.4800, alt 0 m")
    return out


def t_E10(f):
    scen = [["gps 8", "baro 101.3", "gps 9", "baro 101.5", "baro 100.9"], [], ["imu 0.02"], ["gps   7", "gps 5", "gps 6.5"],
            ["lidar 4.2", "baro 1013.25", "gps -1", "gps -3", "imu 0.5"]]
    for lignes_ in scen:
        ctx = f"avec les lignes {lignes_} puis fin : "
        sortie, _ = lancer(f, saisies="\n".join(lignes_ + ["fin"]) + "\n")
        obtenu = [l for l in lignes_non_vides(sortie) if not l.startswith("Mesure (nom")]
        compare_lignes(obtenu, attendu_table(lignes_), ctx)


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
        initialiser(args[1] if len(args) > 1 else "m3_exercices")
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
                print(f"Argument inconnu : {d} (chapitres A à H, exercices E1 à E10, bonus B1 à B3)")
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
            resultats.append((i, "PAS ENCORE", "il reste des blancs ___ à remplir" ))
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
