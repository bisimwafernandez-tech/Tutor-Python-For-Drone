"""
Vérificateur du Livre 2 (module 2 : Décider et répéter) - FlightBot.

Étape 1 : créer le dossier des exercices (squelettes avec des blancs ___) :
    python3 verif_livre2.py --init                 -> crée le dossier  m2_exercices/
    python3 verif_livre2.py --init mon_dossier     -> crée mon_dossier/
(il n'écrase JAMAIS un fichier existant : tes réponses sont en sécurité)

Étape 2 : vérifier ton travail :
    python3 verif_livre2.py m2_exercices           -> tout
    python3 verif_livre2.py m2_exercices D         -> un chapitre (A à H)
    python3 verif_livre2.py m2_exercices E2 E5     -> certains exercices (E1 à E10, bonus B1 à B3)

Il ne modifie jamais tes fichiers. Pour tester ton programme avec d'autres valeurs, il en exécute une COPIE
temporaire dans laquelle il remplace les valeurs de départ (les lignes  nom = valeur  situées en haut du
fichier) ou il lui envoie des saisies au clavier : ne renomme donc pas ces variables.
Les tests visent surtout les BORNES (4.9 / 5 / 14.9 / 15 ...) : c'est là que les programmes se trompent.
Rien à installer : il n'utilise que la bibliothèque standard de Python (3.9 ou plus récent).
Tout se passe sur ordinateur : aucun drone, aucun matériel.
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
 "ex01_decision.py": "# Exercice 1 : une première décision\n# Si la batterie est STRICTEMENT sous 20 %, affiche   ALERTE batterie basse\n# Sinon, affiche   Batterie OK\n# Le vérificateur remplacera batterie_pct : garde ce nom.\n# Attention : en Python, ce qui est DANS le if est décalé de 4 espaces vers la droite.\nbatterie_pct = 18\n\nif batterie_pct ___ 20:\n    print(\"ALERTE batterie basse\")\n___:\n    print(\"Batterie OK\")\n",
 "ex02_classement.py": "# Exercice 2 : classer la vitesse (if / elif / else)\n#   lent   : strictement moins de 5 m/s\n#   normal : de 5 m/s INCLUS à 15 m/s EXCLU\n#   rapide : 15 m/s et plus\n# Le vérificateur remplacera vitesse_ms : garde ce nom (et le nom classe).\nvitesse_ms = 12.0\n\nif vitesse_ms ___ 5:\n    classe = \"lent\"\nelif vitesse_ms ___ 15:\n    classe = \"normal\"\n___:\n    classe = \"rapide\"\n\nprint(f\"Vitesse {vitesse_ms} m/s : {classe}\")\n",
 "ex03_checklist.py": "# Exercice 3 : check-list avant une SIMULATION de vol (aucun vrai drone n'est concerné)\n# GO seulement si TOUT est vrai à la fois :\n#   - batterie d'au moins 80 %\n#   - GPS valide\n#   - vent STRICTEMENT inférieur à 30 km/h\n# Sinon : NO GO.\n# Le vérificateur remplacera les trois valeurs de départ : garde ces noms (et le nom pret).\nbatterie_pct = 90\ngps_ok = True\nvent_kmh = 12.5\n\npret = batterie_pct ___ 80 ___ gps_ok ___ vent_kmh ___ 30\n\nif pret:\n    print(\"GO\")\nelse:\n    print(\"NO GO\")\n",
 "ex04_bornes_bugs.py": "# Exercice 4 : chasse aux bugs de LOGIQUE (aucun message d'erreur ne t'aidera !)\n# Ce programme tourne sans planter, mais il contient 4 bugs. Règles voulues :\n#   Zone     : altitude < 30 m -> TROP BAS ; de 30 m à 120 m INCLUS -> OK ; au-dessus de 120 m -> TROP HAUT\n#   Batterie : moins de 10 % -> CRITIQUE ; de 10 % (inclus) à 20 % (exclu) -> ALERTE ; sinon OK\n#   Liaison  : PERDUE si le GPS OU la radiocommande est perdu(e) ; sinon OK\n#   Mode     : reconnu seulement si c'est exactement \"AUTO\" ou \"RTL\" ; sinon inconnu\n# Méthode : choisis des valeurs AUX BORNES (29, 30, 120, 121, 9, 10, 19, 20 ...), PRÉDIS la sortie, lance, compare.\n# Le vérificateur remplacera ces 5 valeurs de départ : garde ces noms.\naltitude_m = 100\nbatterie_pct = 50\ngps_ok = True\nrc_ok = True\nmode_vol = \"AUTO\"\n\nif altitude_m < 30:\n    zone = \"TROP BAS\"\nelif altitude_m < 120:\n    zone = \"OK\"\nelse:\n    zone = \"TROP HAUT\"\n\nif batterie_pct < 20:\n    niveau = \"ALERTE\"\nelif batterie_pct < 10:\n    niveau = \"CRITIQUE\"\nelse:\n    niveau = \"OK\"\n\nif not gps_ok and not rc_ok:\n    liaison = \"PERDUE\"\nelse:\n    liaison = \"OK\"\n\nif mode_vol == \"AUTO\" or \"RTL\":\n    mode = \"reconnu\"\nelse:\n    mode = \"inconnu\"\n\nprint(f\"Zone : {zone}\")\nprint(f\"Batterie : {niveau}\")\nprint(f\"Liaison : {liaison}\")\nprint(f\"Mode : {mode}\")\n",
 "ex05_compte_a_rebours.py": "# Exercice 5 : un compte à rebours avec while\n# Affiche n, n-1, ... jusqu'à 1 (un nombre par ligne), puis la ligne   Terminé\n# Si n vaut 0 (ou moins), on n'affiche que   Terminé\n# Le vérificateur remplacera n : garde ce nom.\nn = 5\n\nwhile n ___ 0:\n    print(n)\n    n ___ 1\nprint(\"Terminé\")\n",
 "ex06_saisie_validee.py": "# Exercice 6 : redemander tant que la valeur est invalide\n# Lis un niveau de batterie (entier). Il doit être compris entre 0 et 100, bornes INCLUSES.\n# Si la valeur est invalide : affiche   Valeur invalide, recommence   et redemande.\n# Quand elle est valide : affiche   Batterie acceptée : <valeur>\n# (Si on tape du texte au lieu d'un nombre, int() plante : c'est normal ici, on verra try/except au module M4.)\nbatterie_pct = int(input(\"Batterie (%) : \"))\n\nwhile batterie_pct ___ 0 ___ batterie_pct ___ 100:\n    print(\"Valeur invalide, recommence\")\n    batterie_pct = ___(input(\"Batterie (%) : \"))\n\nprint(f\"Batterie acceptée : {batterie_pct}\")\n",
 "ex07_table_range.py": "# Exercice 7 : une table de conversion avec for et range\n# Pour chaque vitesse v de pas_ms jusqu'à maximum_ms INCLUS, de pas_ms en pas_ms, affiche une ligne comme :\n#    5 m/s =  18.0 km/h         (v sur 2 caractères à droite ; km/h sur 5 caractères à droite, 1 décimale)\n# Si maximum_ms est plus petit que pas_ms, on n'affiche rien.\n# Rappel : range(debut, fin, pas) s'arrête AVANT fin.\n# Le vérificateur remplacera pas_ms et maximum_ms : garde ces noms.\npas_ms = 5\nmaximum_ms = 30\n\nfor v in range(___, ___ + 1, ___):\n    print(f\"{v:>2} m/s = {v * 3.6:>5.1f} km/h\")\n",
 "ex08_energie.py": "# Exercice 8 : un accumulateur\n# La puissance consommée augmente de 10 W chaque minute : minute 0 -> 100 W, minute 1 -> 110 W, minute 2 -> 120 W...\n# Calcule l'énergie totale (en Wh) consommée pendant duree_min minutes (une minute = 1/60 d'heure).\n# Le vérificateur remplacera duree_min : garde ce nom (et le nom energie_wh).\nduree_min = 10\n\nenergie_wh = ___                       # où et avec quelle valeur démarre un accumulateur ?\nfor minute in range(___):              # les minutes 0, 1, ..., duree_min - 1\n    puissance_w = 100 + 10 * ___\n    energie_wh += puissance_w / ___    # énergie de CETTE minute, en Wh\nprint(f\"Énergie : {energie_wh:.2f} Wh\")\n",
 "ex09_stats.py": "# Exercice 9 : statistiques d'un flux de mesures\n# Lis des altitudes (nombres, éventuellement NÉGATIVES) une par une, jusqu'à ce que l'utilisateur tape   fin\n# Affiche ensuite 3 lignes :\n#   Nombre : 4\n#   Maximum : 120.5            (la valeur telle quelle, sans format)\n#   Moyenne : 80.25            (2 décimales)\n# S'il n'y a eu aucune mesure, affiche seulement :   Aucune mesure\nnombre = 0\nsomme = ___\nmaximum = None\n\nwhile True:\n    texte = input(\"Altitude (m) ou fin : \")\n    if texte == \"fin\":\n        ___\n    altitude_m = float(texte)\n    nombre += 1\n    somme += ___\n    if maximum is None or altitude_m ___ maximum:\n        maximum = ___\n\nif nombre == 0:\n    print(\"Aucune mesure\")\nelse:\n    print(f\"Nombre : {nombre}\")\n    print(f\"Maximum : {maximum}\")\n    print(f\"Moyenne : {somme / ___:.2f}\")\n",
 "ex10_moniteur.py": "# Exercice 10 : le moniteur de télémétrie FlightBot (projet du module 2)\n# Chaque cycle, le programme lit une batterie (%) puis une vitesse (m/s). Taper   fin   à la place de la batterie arrête tout.\n# Pour chaque cycle il :\n#   1. classe la vitesse :  lent (< 5)  |  normal (de 5 inclus à 15 exclu)  |  rapide (15 et plus)\n#   2. gère l'alerte batterie AVEC HYSTÉRÉSIS : elle s'allume quand la batterie passe SOUS 20 %\n#      (affiche   !!! ALERTE batterie basse   et compte une alerte) ; une fois allumée, elle ne s'éteint\n#      que lorsque la batterie remonte à 25 % ou PLUS (affiche   --- Alerte terminée)\n#   3. affiche la ligne   Cycle 1 : batterie  87 % | vitesse  18.0 m/s | rapide\n# À la fin : affiche   Bilan : 3 cycles, 1 alerte(s)\n# SIMULATION SEULEMENT : ce programme affiche des messages, il ne pilote rien.\nALERTE_ON_PCT = 20\nALERTE_OFF_PCT = 25\nVITESSE_LENT_MS = 5\nVITESSE_RAPIDE_MS = 15\n\nalerte = False\ncycles = 0\nalertes_declenchees = 0\n\nwhile True:\n    texte = input(\"Batterie (%) ou fin : \")\n    if texte == \"fin\":\n        break\n    batterie_pct = int(texte)\n    vitesse_ms = float(input(\"Vitesse (m/s) : \"))\n    cycles += 1\n\n    if vitesse_ms ___ VITESSE_LENT_MS:\n        classe = \"lent\"\n    elif vitesse_ms ___ VITESSE_RAPIDE_MS:\n        classe = \"normal\"\n    else:\n        classe = \"rapide\"\n\n    if not alerte and batterie_pct ___ ALERTE_ON_PCT:\n        alerte = ___\n        alertes_declenchees += ___\n        print(\"!!! ALERTE batterie basse\")\n    elif alerte and batterie_pct ___ ALERTE_OFF_PCT:\n        alerte = ___\n        print(\"--- Alerte terminée\")\n\n    print(f\"Cycle {cycles} : batterie {batterie_pct:>3} % | vitesse {vitesse_ms:>5.1f} m/s | {classe}\")\n\nprint(f\"Bilan : {cycles} cycles, {alertes_declenchees} alerte(s)\")\n",
 "bonus_b1_recherche.py": "# Bonus B1 : chercher le PREMIER dépassement d'un seuil (recherche + break)\n# Lis des altitudes jusqu'à   fin . Dès que tu lis une altitude STRICTEMENT supérieure à seuil_m, retiens son\n# numéro (la 1re mesure a le numéro 1), arrête de lire, et affiche :\n#   Premier dépassement : mesure n°3 (112.0 m)\n# Si aucune mesure ne dépasse le seuil : affiche   Aucun dépassement\n# Le vérificateur remplacera seuil_m : garde ce nom.\nseuil_m = 100\n\nnumero = 0\ntrouve = None\nwhile True:\n    texte = input(\"Altitude (m) ou fin : \")\n    if texte == \"fin\":\n        break\n    numero += 1\n    altitude_m = float(texte)\n    if altitude_m ___ seuil_m:\n        trouve = altitude_m\n        ___\n\nif trouve is None:\n    print(\"Aucun dépassement\")\nelse:\n    print(f\"Premier dépassement : mesure n°{___} ({trouve} m)\")\n",
 "bonus_b2_montee.py": "# Bonus B2 : simuler une montée avec while\n# L'altitude part de 0 m et augmente de taux_montee_ms mètres chaque seconde.\n# Combien de secondes faut-il pour atteindre AU MOINS cible_m ? (simulation sur papier : aucun vrai drone)\n# Le vérificateur remplacera cible_m et taux_montee_ms : garde ces noms. (taux_montee_ms est toujours positif.)\ncible_m = 120\ntaux_montee_ms = 2.5\n\naltitude_m = 0.0\ntemps_s = 0\nwhile altitude_m ___ cible_m:\n    altitude_m += ___\n    temps_s += ___\nprint(f\"Altitude {cible_m} m atteinte en {temps_s} s\")\n",
 "bonus_b3_clignotements.py": "# Bonus B3 : seuil simple ou hystérésis ? Compte les changements d'état de l'alerte.\n# Lis des niveaux de batterie jusqu'à   fin . Deux alertes tournent en parallèle sur les mêmes mesures :\n#   - seuil simple : alerte vraie si batterie < 20 (elle change d'état dès que la mesure franchit 20)\n#   - hystérésis   : s'allume sous 20, ne s'éteint qu'à 25 ou plus\n# Affiche à la fin :\n#   Seuil simple : 6 changement(s)\n#   Hystérésis : 2 changement(s)\nsimple = False\nhyst = False\nchangements_simple = 0\nchangements_hyst = 0\n\nwhile True:\n    texte = input(\"Batterie (%) ou fin : \")\n    if texte == \"fin\":\n        break\n    batterie_pct = int(texte)\n\n    nouveau_simple = batterie_pct < 20\n    if nouveau_simple ___ simple:\n        changements_simple += 1\n    simple = nouveau_simple\n\n    if not hyst and batterie_pct < 20:\n        hyst = True\n        changements_hyst ___ 1\n    elif hyst and batterie_pct ___ 25:\n        hyst = False\n        changements_hyst += 1\n\nprint(f\"Seuil simple : {changements_simple} changement(s)\")\nprint(f\"Hystérésis : {changements_hyst} changement(s)\")\n"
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
            raise Echec("le programme ne s'arrête pas (plus de 10 secondes) : boucle infinie ? (la condition du while devient-elle fausse un jour ? oublies-tu de modifier la variable ?)")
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



CHAPITRES = {"A": "Décider avec if", "B": "Conditions composées", "C": "Bornes et cas limites",
             "D": "La boucle while", "E": "La boucle for et range", "F": "Compteurs et petits algorithmes",
             "G": "Hystérésis", "H": "Projet : le moniteur de télémétrie"}
FICHIERS = {
    "E1": ("ex01_decision.py", "A", "Première décision"),
    "E2": ("ex02_classement.py", "B", "Classement lent / normal / rapide"),
    "E3": ("ex03_checklist.py", "B", "Check-list ET / OU"),
    "E4": ("ex04_bornes_bugs.py", "C", "Chasse aux bugs de logique"),
    "E5": ("ex05_compte_a_rebours.py", "D", "Compte à rebours"),
    "E6": ("ex06_saisie_validee.py", "D", "Saisie validée"),
    "B2": ("bonus_b2_montee.py", "D", "Bonus : simuler une montée"),
    "E7": ("ex07_table_range.py", "E", "Table de conversion (range)"),
    "E8": ("ex08_energie.py", "E", "Accumulateur d'énergie"),
    "E9": ("ex09_stats.py", "F", "Statistiques d'un flux"),
    "B1": ("bonus_b1_recherche.py", "F", "Bonus : premier dépassement"),
    "B3": ("bonus_b3_clignotements.py", "G", "Bonus : seuil simple ou hystérésis"),
    "E10": ("ex10_moniteur.py", "H", "Moniteur de télémétrie"),
}
ORDRE = ["E1", "E2", "E3", "E4", "E5", "E6", "B2", "E7", "E8", "E9", "B1", "B3", "E10"]


def avec_prefixes(texte, prefixes):
    return [l for l in lignes(texte) if l.startswith(prefixes)]


# ------------------------------------------------------------------ tests
def t_E1(f):
    for b in [18, 19, 20, 21, 0, 100, 5]:
        sortie, _ = lancer(f, {"batterie_pct": b})
        attendu = ["ALERTE batterie basse" if b < 20 else "Batterie OK"]
        compare_lignes(lignes_non_vides(sortie), attendu, f"avec batterie_pct = {b} :")


def classe_de(v):
    return "lent" if v < 5 else "normal" if v < 15 else "rapide"


def t_E2(f):
    for v in [0, 4.9, 5, 14.9, 15, 15.1, 30, 4.999, 5.0, 12.0]:
        ctx = f"avec vitesse_ms = {v} :"
        sortie, var_ = lancer(f, {"vitesse_ms": v})
        attend_type_valeur(var_, "classe", "str", classe_de(v), ctx + " ")
        compare_lignes(lignes_non_vides(sortie), [f"Vitesse {v} m/s : {classe_de(v)}"], ctx)


def t_E3(f):
    cas = [(90, True, 12.5), (80, True, 29.9), (79, True, 10), (100, False, 0), (100, True, 30), (80, True, 0),
           (50, False, 50), (79.9, True, 29.9), (100, True, 100)]
    for b, g, w in cas:
        ctx = f"avec batterie_pct = {b}, gps_ok = {g}, vent_kmh = {w} :"
        sortie, var_ = lancer(f, {"batterie_pct": b, "gps_ok": g, "vent_kmh": w})
        go = b >= 80 and g and w < 30
        attend_type_valeur(var_, "pret", "bool", go, ctx + " ")
        compare_lignes(lignes_non_vides(sortie), ["GO" if go else "NO GO"], ctx)


def t_E4(f):
    if f.read_text(encoding="utf-8") == SQUELETTES[f.name]:
        raise PasEncore()
    base = {"altitude_m": 100, "batterie_pct": 50, "gps_ok": True, "rc_ok": True, "mode_vol": "AUTO"}

    def zone(a):
        return "TROP BAS" if a < 30 else "OK" if a <= 120 else "TROP HAUT"

    def niveau(b):
        return "CRITIQUE" if b < 10 else "ALERTE" if b < 20 else "OK"

    def liaison(g, r):
        return "PERDUE" if (not g or not r) else "OK"

    def mode(m):
        return "reconnu" if m in ("AUTO", "RTL") else "inconnu"

    familles = [
        ("Zone", "altitude_m", [0, 29, 30, 31, 119, 120, 121, 200], lambda a: {"altitude_m": a}, lambda a: zone(a), 0,
         "les bornes 30 et 120 : inclus ou exclu ?"),
        ("Batterie", "batterie_pct", [0, 9, 10, 15, 19, 20, 21, 100], lambda b: {"batterie_pct": b}, lambda b: niveau(b), 1,
         "l'ORDRE des tests dans un if / elif : le premier vrai gagne"),
        ("Liaison", "gps/rc", [(True, True), (True, False), (False, True), (False, False)],
         lambda gr: {"gps_ok": gr[0], "rc_ok": gr[1]}, lambda gr: liaison(*gr), 2, "et / ou : relis la règle « GPS OU radio perdu »"),
        ("Mode", "mode_vol", ["AUTO", "RTL", "MANUAL", "auto", "", "FBWA"], lambda m: {"mode_vol": m}, lambda m: mode(m), 3,
         "comparer UNE valeur à DEUX possibilités : a == x or a == y"),
    ]
    problemes = []
    for nom, var_nom, valeurs, regle, exp, idx, aide in familles:
        for v in valeurs:
            vals = dict(base)
            vals.update(regle(v))
            sortie, _ = lancer(f, vals)
            obtenu = lignes_non_vides(sortie)
            attendu = f"{nom} : {exp(v)}"
            ligne = [l for l in obtenu if l.startswith(nom + " :")]
            recu = ligne[0] if ligne else "(ligne absente)"
            if recu != attendu:
                problemes.append(f"ligne « {nom} » : avec {var_nom} = {v!r}, attendu {attendu!r}, reçu {recu!r}. Piste : {aide}")
                break
    if problemes:
        n = len(problemes)
        raise Echec(f"il reste au moins {n} famille(s) de bugs (les 4 lignes sont testées indépendamment) :\n" +
                    "\n".join("             - " + p for p in problemes))


def t_E5(f):
    for n in [5, 1, 0, 3, -2]:
        sortie, _ = lancer(f, {"n": n})
        attendu = [str(i) for i in range(n, 0, -1)] + ["Terminé"]
        compare_lignes(lignes_non_vides(sortie), attendu, f"avec n = {n} :")


def t_E6(f):
    for saisies in [["87"], ["150", "-3", "87"], ["0"], ["100"], ["101", "100"], ["-1", "0"], ["200", "300", "400", "50"]]:
        ctx = f"avec les saisies {saisies} :"
        sortie, _ = lancer(f, saisies="\n".join(saisies) + "\n")
        invalides = 0
        for s in saisies:
            if 0 <= int(s) <= 100:
                valide = s
                break
            invalides += 1
        attendu = ["Valeur invalide, recommence"] * invalides + [f"Batterie acceptée : {valide}"]
        compare_lignes(avec_prefixes(sortie, ("Valeur invalide", "Batterie acceptée")), attendu, ctx)


def t_E7(f):
    for pas, mx in [(5, 30), (10, 35), (2, 9), (7, 7), (10, 5), (1, 4)]:
        sortie, _ = lancer(f, {"pas_ms": pas, "maximum_ms": mx})
        attendu = [f"{v:>2} m/s = {v * 3.6:>5.1f} km/h" for v in range(pas, mx + 1, pas)]
        compare_lignes(lignes_non_vides(sortie), attendu, f"avec pas_ms = {pas} et maximum_ms = {mx} :")


def t_E8(f):
    for d in [10, 1, 0, 30, 60, 2]:
        ctx = f"avec duree_min = {d} :"
        sortie, var_ = lancer(f, {"duree_min": d})
        e = sum((100 + 10 * m) / 60 for m in range(d))
        attend_proche(var_, "energie_wh", e, ctx + " ")
        compare_lignes(lignes_non_vides(sortie), [f"Énergie : {e:.2f} Wh"], ctx)


def t_E9(f):
    for mesures in [["10", "20.5", "15"], ["-5", "-2", "-9"], [], ["7"], ["100", "0", "100"], ["120.5", "40", "100", "60.5"]]:
        ctx = f"avec les saisies {mesures} puis fin :"
        sortie, _ = lancer(f, saisies="\n".join(mesures + ["fin"]) + "\n")
        vals = [float(m) for m in mesures]
        if vals:
            attendu = [f"Nombre : {len(vals)}", f"Maximum : {max(vals)}", f"Moyenne : {sum(vals) / len(vals):.2f}"]
        else:
            attendu = ["Aucune mesure"]
        compare_lignes(avec_prefixes(sortie, ("Nombre", "Maximum", "Moyenne", "Aucune")), attendu, ctx)


def t_B1(f):
    for seuil, mesures in [(100, ["50", "90", "112", "130"]), (100, ["50", "100", "99"]), (100, []), (0, ["-3", "0", "1"]),
                           (100, ["101"])]:
        ctx = f"avec seuil_m = {seuil} et les saisies {mesures} :"
        sortie, _ = lancer(f, {"seuil_m": seuil}, saisies="\n".join(mesures + ["fin"]) + "\n")
        attendu = ["Aucun dépassement"]
        for i, m in enumerate(mesures, 1):
            if float(m) > seuil:
                attendu = [f"Premier dépassement : mesure n°{i} ({float(m)} m)"]
                break
        compare_lignes(avec_prefixes(sortie, ("Premier", "Aucun")), attendu, ctx)


def t_B2(f):
    for cible, taux in [(120, 2.5), (100, 10), (0, 3), (10, 3), (1, 0.4)]:
        sortie, _ = lancer(f, {"cible_m": cible, "taux_montee_ms": taux})
        alt, t = 0.0, 0
        while alt < cible:
            alt += taux
            t += 1
        compare_lignes(lignes_non_vides(sortie), [f"Altitude {cible} m atteinte en {t} s"],
                       f"avec cible_m = {cible} et taux_montee_ms = {taux} :")


def modele_hysteresis(niveaux):
    simple, hyst, cs, ch = False, False, 0, 0
    for b in niveaux:
        n = b < 20
        if n != simple:
            cs += 1
        simple = n
        if not hyst and b < 20:
            hyst = True
            ch += 1
        elif hyst and b >= 25:
            hyst = False
            ch += 1
    return cs, ch


def t_B3(f):
    for niveaux in [[22, 19, 21, 19, 22, 19, 30], [50, 40, 30], [19], [20, 20, 19, 24, 25, 19], [], [18, 18, 18, 26, 26]]:
        sortie, _ = lancer(f, saisies="\n".join([str(n) for n in niveaux] + ["fin"]) + "\n")
        cs, ch = modele_hysteresis(niveaux)
        compare_lignes(avec_prefixes(sortie, ("Seuil", "Hyst")),
                       [f"Seuil simple : {cs} changement(s)", f"Hystérésis : {ch} changement(s)"],
                       f"avec les niveaux {niveaux} :")


def modele_moniteur(cycles):
    sortie, alerte, n, nb = [], False, 0, 0
    for b, v in cycles:
        n += 1
        classe = "lent" if v < 5 else "normal" if v < 15 else "rapide"
        if not alerte and b < 20:
            alerte = True
            nb += 1
            sortie.append("!!! ALERTE batterie basse")
        elif alerte and b >= 25:
            alerte = False
            sortie.append("--- Alerte terminée")
        sortie.append(f"Cycle {n} : batterie {b:>3} % | vitesse {v:>5.1f} m/s | {classe}")
    sortie.append(f"Bilan : {n} cycles, {nb} alerte(s)")
    return sortie


def t_E10(f):
    scenarios = [
        [(87, 18.0), (60, 4.9), (45, 5.0), (30, 14.9), (28, 15.0)],
        [(30, 10), (22, 10), (19, 10), (20, 10), (24, 10), (25, 10), (19, 10), (19.0, 10)][:7],
        [(20, 3), (19, 3), (24, 3), (24, 20), (25, 20), (26, 20), (18, 20), (100, 7.25)],
        [],
        [(100, 0)],
        [(18, 6), (18, 6), (30, 6), (30, 6), (5, 6)],
    ]
    for sc in scenarios:
        sc = [(int(b), float(v)) for b, v in sc]
        saisies = "".join(f"{b}\n{v}\n" for b, v in sc) + "fin\n"
        sortie, _ = lancer(f, saisies=saisies)
        obtenu = avec_prefixes(sortie, ("Cycle", "!!!", "---", "Bilan"))
        compare_lignes(obtenu, modele_moniteur(sc), f"avec les cycles (batterie, vitesse) {sc} :")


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
        initialiser(args[1] if len(args) > 1 else "m2_exercices")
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
            resultats.append((i, "PAS ENCORE", "il reste des blancs ___ à remplir" if i != "E4" else "lance le fichier, prédis les sorties aux bornes, et cherche les 4 bugs"))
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
