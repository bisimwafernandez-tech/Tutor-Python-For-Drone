"""
Vérificateur du Livre 1 (module 1 : Premiers pas en Python) - FlightBot.

Étape 1 : créer le dossier des exercices (squelettes avec des blancs ___) :
    python3 verif_livre1.py --init                 -> crée le dossier  m1_exercices/
    python3 verif_livre1.py --init mon_dossier     -> crée mon_dossier/
(il n'écrase JAMAIS un fichier existant : tes réponses sont en sécurité)

Étape 2 : vérifier ton travail :
    python3 verif_livre1.py m1_exercices           -> tout
    python3 verif_livre1.py m1_exercices C         -> un chapitre (A à H)
    python3 verif_livre1.py m1_exercices E3 E5     -> certains exercices (E1 à E10, bonus B1 à B3)

Il ne modifie jamais tes fichiers. Pour tester ton programme avec d'autres valeurs,
il en exécute une COPIE temporaire dans laquelle il remplace les valeurs de départ
(les lignes  nom = valeur  situées en haut du fichier) : ne renomme donc pas ces variables.
Rien à installer : il n'utilise que la bibliothèque standard de Python (3.9 ou plus récent).
"""
import os, sys
# Robustesse : ne pas laisser un fichier de l'élève (types.py, json.py, random.py...) masquer la bibliothèque standard
_ici = os.path.dirname(os.path.abspath(__file__))
sys.path[:] = [_p for _p in sys.path if os.path.abspath(_p or ".") != _ici]

import json
import math
import re
import subprocess
import sys
import tempfile
from pathlib import Path

SQUELETTES = json.loads(r'''{
 "ex01_premier_script.py": "# Exercice 1 : ton premier script\n# Objectif : afficher exactement ces deux lignes\n#   FlightBot prêt\n#   Mode : SIMULATION\n# Complète les blancs ___ (ils ne sont pas du Python valide tant que tu ne les as pas remplis).\n\n___(\"FlightBot prêt\")\nprint(\"Mode : ___\")\n",
 "ex02_variables.py": "# Exercice 2 : décrire l'état du drone avec des variables\n# Crée ces cinq variables avec le BON type (regarde bien les guillemets et la virgule) :\n#   altitude_m : un entier                      valeur 120\n#   vitesse_ms : un nombre à virgule (float)    valeur 18.5\n#   mode_vol   : un texte (str)                 valeur \"AUTO\"\n#   arme       : un booléen                     valeur False\n#   cap_deg    : « pas de valeur » (None)\n\naltitude_m = ___\nvitesse_ms = ___\nmode_vol = ___\narme = ___\ncap_deg = ___\n",
 "ex03_duree.py": "# Exercice 3 : durée d'un trajet\n# Le vérificateur remplacera les valeurs de distance_m et vitesse_ms pour tester ton calcul :\n# ne change donc PAS le nom de ces deux variables.\ndistance_m = 1500\nvitesse_ms = 20\n\nduree_s = ___ / ___        # durée totale en secondes (un float)\nminutes = int(duree_s ___ 60)   # nombre ENTIER de minutes complètes : // ou % ?\nsecondes = duree_s ___ 60       # secondes restantes : // ou % ?\n",
 "ex04_unites.py": "# Exercice 4 : conversions d'unités de vitesse\n# Le vérificateur remplacera la valeur de vitesse_kmh : ne change pas ce nom.\nKMH_PAR_NOEUD = 1.852      # constante (écrite en MAJUSCULES par convention) : 1 nœud = 1,852 km/h\nvitesse_kmh = 72\n\nvitesse_ms = vitesse_kmh / ___                    # km/h -> m/s  (diviser par quoi ?)\nvitesse_noeuds = vitesse_kmh / ___                # km/h -> nœuds (utilise la constante, pas le nombre !)\ndistance_10min_m = vitesse_ms * ___               # distance parcourue en 10 minutes, en mètres\n",
 "ex05_fstring.py": "# Exercice 5 : un affichage propre avec des f-strings\n# Le vérificateur remplacera les valeurs de ces quatre variables : garde ces noms.\naltitude_m = 120.5\nvitesse_ms = 18.0\nmode_vol = \"AUTO\"\nbatterie_pct = 87\n\n# Affiche EXACTEMENT ces deux lignes (avec tes variables) :\n#   Altitude : 120.5 m | Vitesse : 18.0 m/s\n#   Mode : AUTO | Batterie :  87 %\n# Format demandé : altitude et vitesse avec UNE décimale ;\n# batterie alignée à droite sur 3 caractères (donc 2 espaces devant 87, 3 devant 5).\nprint(f\"Altitude : {altitude_m:___} m | Vitesse : {___:.1f} m/s\")\nprint(f\"Mode : {___} | Batterie : {batterie_pct:___} %\")\n",
 "ex06_input.py": "# Exercice 6 : lire des nombres au clavier\n# Le programme lit une distance (km) et une vitesse (km/h), puis affiche la durée estimée.\n# La DERNIÈRE ligne affichée doit être exactement de la forme :\n#   Durée estimée : 1 h 15 min      (minutes sur 2 chiffres : 0 h 07 min)\ndistance_km = float(input(\"Distance (km) : \"))\nvitesse_kmh = ___(input(\"Vitesse (km/h) : \"))\nduree_min = round(distance_km / vitesse_kmh * 60)     # durée arrondie à la minute\nheures = duree_min // ___\nminutes = duree_min ___ 60\nprint(f\"Durée estimée : {___} h {___:02d} min\")\n",
 "ex07_flottants.py": "# Exercice 7 : les nombres à virgule ne sont pas exacts\nimport math\n\na = 0.1\nb = 0.2\nsomme = a + b\negal_exact = (somme ___ 0.3)             # que vaut ce test ? (opérateur de comparaison)\negal_proche = math.___(somme, 0.3)       # le BON moyen de comparer deux flottants\necart = ___                               # somme - 0.3, tel quel (sans arrondir)\nprint(egal_exact, egal_proche, ecart)\n",
 "ex08_conversions.py": "# Exercice 8 : du texte aux nombres\n# Le vérificateur remplacera ces deux textes : garde ces noms.\ntexte_a = \"12\"\ntexte_b = \"3.5\"\n\nsomme = ___(texte_a) + ___(texte_b)          # somme des deux NOMBRES (un float)\ncollage = texte_a ___ texte_b                # les deux TEXTES collés : \"123.5\"\npartie_entiere_b = ___(___(texte_b))         # partie entière de texte_b : 3 (int(\"3.5\") planterait)\n",
 "ex09_erreurs.py": "# Exercice 9 : chasse aux erreurs\n# Ce programme contient 5 erreurs. Corrige-les UNE PAR UNE :\n#   lance  ->  lis la DERNIÈRE ligne du message d'erreur  ->  corrige  ->  relance.\n# Quand tout est corrigé, il doit afficher exactement ces 5 lignes :\n#   Altitude : 120 m\n#   Vitesse : 20.0 m/s\n#   Durée : 75.0 s\n#   Valeur : 18.5\n#   Mode : AUTO\n\naltitude_m = 120\nprint(\"Altitude : \" + altitude_m + \" m\")\n\nvitesse_kmh = 72\nvitesse_ms = vitesse_kmh / 3.6\nprint(f\"Vitesse : {vitesse_mss} m/s\")\n\ndistance_m = \"1500\"\ntemps_s = distance_m / vitesse_ms\nprint(f\"Durée : {temps_s} s\")\n\nvaleur = float(\"18,5\")\nprint(f\"Valeur : {valeur}\")\n\nprint(\"Mode : AUTO)\n",
 "ex10_projet_etat.py": "# Exercice 10 : le tableau d'état FlightBot (mini-projet du module 1)\n# Lit une vitesse, une altitude et un niveau de batterie, puis affiche EXACTEMENT 4 lignes :\n#   === FlightBot : état ===\n#   Vitesse   : 72.0 km/h = 20.0 m/s = 38.9 nœuds\n#   Altitude  : 120.0 m = 393.7 ft\n#   Batterie  : 87 %\nKMH_PAR_NOEUD = 1.852\nMETRES_PAR_PIED = 0.3048\n\nvitesse_kmh = float(input(\"Vitesse (km/h) : \"))\naltitude_m = ___(input(\"Altitude (m) : \"))\nbatterie_pct = ___(input(\"Batterie (%) : \"))      # un ENTIER\n\nvitesse_ms = vitesse_kmh / ___\nvitesse_noeuds = ___ / KMH_PAR_NOEUD\naltitude_ft = altitude_m / ___\n\nprint(\"=== FlightBot : état ===\")\nprint(f\"Vitesse   : {vitesse_kmh:.1f} km/h = {___:.1f} m/s = {___:.1f} nœuds\")\nprint(f\"Altitude  : {altitude_m:.1f} m = {___:.1f} ft\")\nprint(f\"Batterie  : {___} %\")\n",
 "bonus_b1_divmod.py": "# Bonus B1 : convertir des secondes en heures, minutes, secondes avec divmod\n# divmod(a, b) renvoie deux valeurs : le quotient entier ET le reste.\n# Le vérificateur remplacera la valeur de duree_s : garde ce nom.\nduree_s = 3725\n\nheures, reste = divmod(duree_s, ___)\nminutes, secondes = divmod(___, 60)\nprint(f\"{heures} h {minutes:02d} min {secondes:02d} s\")     # attendu pour 3725 : 1 h 02 min 05 s\n",
 "bonus_b2_energie.py": "# Bonus B2 : énergie d'une batterie\n# Énergie (Wh) = capacité (Ah) x tension (V).  Attention : la capacité est donnée en mAh.\n# Le vérificateur remplacera capacite_mah et tension_v : garde ces noms.\ncapacite_mah = 5000\ntension_v = 11.1\n\nenergie_wh = ___ / 1000 * ___\nprint(f\"Énergie : {energie_wh:.1f} Wh\")          # attendu pour 5000 mAh et 11.1 V : Énergie : 55.5 Wh\n",
 "bonus_b3_autonomie.py": "# Bonus B3 : autonomie estimée (très grossière : on ignore le rendement et la réserve de sécurité)\n# Autonomie (minutes) = énergie (Wh) / puissance (W) x 60.\n# Le vérificateur remplacera energie_wh et puissance_w : garde ces noms.\nenergie_wh = 55.5\npuissance_w = 100\n\nautonomie_min = ___ / ___ * 60\nprint(f\"Autonomie : {autonomie_min:.0f} min\")     # attendu : Autonomie : 33 min\n"
}''')

HARNAIS = r'''
import builtins, json, runpy, sys

def _input(invite=""):
    sys.stdout.write(str(invite))
    ligne = sys.stdin.readline()
    if ligne == "":
        raise EOFError("le programme demande plus de saisies qu'il n'en reçoit")
    ligne = ligne.rstrip("\n")
    sys.stdout.write(ligne + "\n")      # comme un terminal : on voit ce qui a été tapé
    sys.stdout.flush()
    return ligne

builtins.input = _input
chemin, sortie = sys.argv[1], sys.argv[2]
espace = runpy.run_path(chemin, run_name="__main__")
res = {}
for nom, v in espace.items():
    if nom.startswith("__"):
        continue
    if v is None or isinstance(v, (bool, int, float, str)):
        if isinstance(v, float) and (v != v or v in (float("inf"), float("-inf"))):
            res[nom] = {"type": "float", "valeur": repr(v)}
        else:
            res[nom] = {"type": type(v).__name__, "valeur": v}
json.dump(res, open(sortie, "w", encoding="utf-8"))
'''

CHAPITRES = {"A": "Installer et lancer", "B": "Variables et types", "C": "Opérateurs et calculs",
             "D": "Textes et f-strings", "E": "Entrées et sorties", "F": "Conversions et flottants",
             "G": "Erreurs et débogage", "H": "Projet : le tableau d'état"}
FICHIERS = {
    "E1": ("ex01_premier_script.py", "A", "Premier script"),
    "E2": ("ex02_variables.py", "B", "Variables et types"),
    "E3": ("ex03_duree.py", "C", "Durée d'un trajet"),
    "E4": ("ex04_unites.py", "C", "Conversions d'unités"),
    "B1": ("bonus_b1_divmod.py", "C", "Bonus : divmod"),
    "E5": ("ex05_fstring.py", "D", "Affichage avec f-strings"),
    "E6": ("ex06_input.py", "E", "Lire au clavier"),
    "E7": ("ex07_flottants.py", "F", "Flottants non exacts"),
    "E8": ("ex08_conversions.py", "F", "Du texte aux nombres"),
    "E9": ("ex09_erreurs.py", "G", "Chasse aux erreurs"),
    "E10": ("ex10_projet_etat.py", "H", "Tableau d'état FlightBot"),
    "B2": ("bonus_b2_energie.py", "H", "Bonus : énergie d'une batterie"),
    "B3": ("bonus_b3_autonomie.py", "H", "Bonus : autonomie estimée"),
}
ORDRE = ["E1", "E2", "E3", "E4", "B1", "E5", "E6", "E7", "E8", "E9", "E10", "B2", "B3"]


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


def reste_des_blancs(source):
    """Vrai s'il reste un blanc ___ dans le CODE (les lignes de commentaire sont ignorées : le squelette de
    l'exercice 1 contient « ___ » dans son commentaire d'en-tête, que l'élève peut très bien conserver)."""
    return any("___" in ligne for ligne in source.splitlines() if not ligne.lstrip().startswith("#"))


def lancer(fichier, valeurs=None, saisies=""):
    source = fichier.read_text(encoding="utf-8")
    if reste_des_blancs(source):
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
            raise Echec("le programme ne s'arrête pas (plus de 10 secondes) : attend-il une saisie que personne ne tape ?")
        variables = {}
        if sortie.exists():
            variables = json.loads(sortie.read_text(encoding="utf-8"))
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


# ------------------------------------------------------------------ tests
def t_E1(f):
    sortie, _ = lancer(f)
    compare_lignes(lignes(sortie), ["FlightBot prêt", "Mode : SIMULATION"], "Exercice 1")


def t_E2(f):
    _, v = lancer(f)
    attend_type_valeur(v, "altitude_m", "int", 120, "Exercice 2 : ")
    attend_type_valeur(v, "vitesse_ms", "float", 18.5, "Exercice 2 : ")
    attend_type_valeur(v, "mode_vol", "str", "AUTO", "Exercice 2 : ")
    attend_type_valeur(v, "arme", "bool", False, "Exercice 2 : ")
    c = var(v, "cap_deg", "Exercice 2 : ")
    if c["type"] != "NoneType":
        raise Echec(f"Exercice 2 : cap_deg doit valoir None (sans guillemets), reçu {c['valeur']!r} ({c['type']}).")


def t_E3(f):
    for dist, vit in [(1500, 20), (900, 15), (100, 8), (7200, 10), (59, 1)]:
        ctx = f"avec distance_m = {dist} et vitesse_ms = {vit} : "
        _, v = lancer(f, {"distance_m": dist, "vitesse_ms": vit})
        duree = dist / vit
        attend_proche(v, "duree_s", duree, ctx)
        if v["duree_s"]["type"] != "float":
            raise Echec(ctx + "duree_s devrait être un float : une division avec / donne toujours un float.")
        m = var(v, "minutes", ctx)
        if m["type"] != "int":
            raise Echec(ctx + f"minutes doit être un ENTIER (int), reçu {m['valeur']!r} ({m['type']}) : utilise // puis int(...).")
        attend_type_valeur(v, "minutes", "int", int(duree // 60), ctx)
        attend_proche(v, "secondes", duree % 60, ctx)


def t_E4(f):
    for kmh in [72, 36, 0, 120.5, 7.2]:
        ctx = f"avec vitesse_kmh = {kmh} : "
        _, v = lancer(f, {"vitesse_kmh": kmh})
        attend_proche(v, "vitesse_ms", kmh / 3.6, ctx)
        attend_proche(v, "vitesse_noeuds", kmh / 1.852, ctx)
        attend_proche(v, "distance_10min_m", kmh / 3.6 * 600, ctx)


def t_E5(f):
    cas = [(120.5, 18.0, "AUTO", 87), (0, 3.14159, "RTL", 5), (1000.04, 25.55, "FBWA", 100)]
    for alt, vit, mode, bat in cas:
        ctx = f"avec altitude_m={alt}, vitesse_ms={vit}, mode_vol={mode!r}, batterie_pct={bat} : "
        sortie, _ = lancer(f, {"altitude_m": alt, "vitesse_ms": vit, "mode_vol": mode, "batterie_pct": bat})
        attendu = [f"Altitude : {alt:.1f} m | Vitesse : {vit:.1f} m/s", f"Mode : {mode} | Batterie : {bat:>3} %"]
        compare_lignes(lignes(sortie), attendu, ctx)


def duree_attendue(dist, vit):
    m = round(dist / vit * 60)
    return f"Durée estimée : {m // 60} h {m % 60:02d} min"


def t_E6(f):
    for dist, vit in [(30, 60), (100, 80), (7, 60), (250.5, 90), (0, 50), (100, 82.5)]:
        ctx = f"avec distance = {dist} et vitesse = {vit} : "
        sortie, _ = lancer(f, saisies=f"{dist}\n{vit}\n")
        obtenu = lignes_non_vides(sortie)
        if not obtenu:
            raise Echec(ctx + "rien n'est affiché.")
        compare_lignes([obtenu[-1]], [duree_attendue(dist, vit)], ctx + "dernière ligne affichée")


def t_E7(f):
    _, v = lancer(f)
    attend_type_valeur(v, "egal_exact", "bool", False, "Exercice 7 : ")
    attend_type_valeur(v, "egal_proche", "bool", True, "Exercice 7 : ")
    e = var(v, "ecart", "Exercice 7 : ")
    if e["type"] != "float" or not (0 < abs(e["valeur"]) < 1e-12):
        raise Echec(f"Exercice 7 : ecart doit être le petit écart non nul  somme - 0.3  (environ 5.55e-17), reçu {e['valeur']!r}. "
                    "Ne l'arrondis pas : le but est de VOIR cet écart.")
    source = f.read_text(encoding="utf-8")
    if "isclose" not in source:
        raise Echec("Exercice 7 : utilise math.isclose pour egal_proche.")


def t_E8(f):
    for a, b in [("12", "3.5"), ("7", "0.25"), ("100", "99.99"), ("1", "-2.7"), ("-5", "0")]:
        ctx = f"avec texte_a = {a!r} et texte_b = {b!r} : "
        _, v = lancer(f, {"texte_a": a, "texte_b": b})
        attend_proche(v, "somme", float(a) + float(b), ctx)
        if v["somme"]["type"] != "float":
            raise Echec(ctx + "somme doit être un float.")
        attend_type_valeur(v, "collage", "str", a + b, ctx)
        attend_type_valeur(v, "partie_entiere_b", "int", int(float(b)), ctx)


def t_E9(f):
    source = f.read_text(encoding="utf-8")
    if reste_des_blancs(source) or source == SQUELETTES[f.name]:
        raise PasEncore()
    for mot in ("vitesse_kmh", "distance_m", "valeur"):
        if mot not in source:
            raise Echec(f"Exercice 9 : le mot {mot} a disparu du fichier : corrige les erreurs sans supprimer le programme.")
    sortie, _ = lancer(f)
    attendu = ["Altitude : 120 m", "Vitesse : 20.0 m/s", "Durée : 75.0 s", "Valeur : 18.5", "Mode : AUTO"]
    compare_lignes(lignes(sortie), attendu, "Exercice 9")


def t_E10(f):
    for kmh, alt, bat in [(72, 120, 87), (0, 0, 100), (108.5, 1000, 5), (36, 33.5, 50)]:
        ctx = f"avec vitesse={kmh}, altitude={alt}, batterie={bat} : "
        sortie, _ = lancer(f, saisies=f"{kmh}\n{alt}\n{bat}\n")
        attendu = ["=== FlightBot : état ===",
                   f"Vitesse   : {float(kmh):.1f} km/h = {kmh / 3.6:.1f} m/s = {kmh / 1.852:.1f} nœuds",
                   f"Altitude  : {float(alt):.1f} m = {alt / 0.3048:.1f} ft",
                   f"Batterie  : {bat} %"]
        obtenu = lignes_non_vides(sortie)[-4:]
        compare_lignes(obtenu, attendu, ctx + "les 4 dernières lignes")


def t_B1(f):
    for s in [3725, 59, 86399, 0, 3600]:
        ctx = f"avec duree_s = {s} : "
        sortie, _ = lancer(f, {"duree_s": s})
        h, r = divmod(s, 3600)
        m, sec = divmod(r, 60)
        compare_lignes(lignes_non_vides(sortie)[-1:], [f"{h} h {m:02d} min {sec:02d} s"], ctx)


def t_B2(f):
    for mah, v_ in [(5000, 11.1), (2200, 7.4), (10000, 22.2), (0, 11.1)]:
        ctx = f"avec capacite_mah = {mah} et tension_v = {v_} : "
        sortie, v = lancer(f, {"capacite_mah": mah, "tension_v": v_})
        attend_proche(v, "energie_wh", mah / 1000 * v_, ctx)
        compare_lignes(lignes_non_vides(sortie)[-1:], [f"Énergie : {mah / 1000 * v_:.1f} Wh"], ctx)


def t_B3(f):
    for e, p in [(55.5, 100), (222, 150), (16.28, 40), (55.5, 250)]:
        ctx = f"avec energie_wh = {e} et puissance_w = {p} : "
        sortie, v = lancer(f, {"energie_wh": e, "puissance_w": p})
        attend_proche(v, "autonomie_min", e / p * 60, ctx)
        compare_lignes(lignes_non_vides(sortie)[-1:], [f"Autonomie : {e / p * 60:.0f} min"], ctx)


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
        initialiser(args[1] if len(args) > 1 else "m1_exercices")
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
