# -*- coding: utf-8 -*-
"""Point d'entrée Python de l'appli (appelé depuis Kotlin avec Chaquopy).

Toutes les fonctions renvoient du TEXTE (souvent du JSON) : c'est le plus simple et le plus sûr à traverser
entre Kotlin et Python. Les vérificateurs (verif_*.py) sont ceux des exercices guidés, sans modification :
l'appli lit leurs tables (FICHIERS, ORDRE, CHAPITRES, SQUELETTES) et appelle leurs tests (TESTS).
"""
import importlib
import json
import os
import sys
import tempfile
import time
import traceback
from pathlib import Path

from . import execution

execution.installer_shim()

_cache = {}


def _charger(fichier_verif):
    """Charge un vérificateur (« verif_m4.py ») comme un module Python ordinaire et renvoie ses variables.

    On passe par `import` (et non par l'ouverture d'un chemin de fichier) parce que, dans une appli Android,
    les fichiers Python vivent dans l'APK : seul le mécanisme d'import sait les lire.
    """
    if fichier_verif not in _cache:
        nom = fichier_verif[:-3] if fichier_verif.endswith(".py") else fichier_verif
        with execution.VERROU:
            etat = (list(sys.path), list(sys.argv))
            try:
                module = importlib.import_module(f"tuteur.verificateurs.{nom}")
            finally:
                sys.path[:] = etat[0]
                sys.argv[:] = etat[1]
        _cache[fichier_verif] = vars(module)
    return _cache[fichier_verif]


def manifeste(fichier_verif):
    g = _charger(fichier_verif)
    exos = []
    for i in g["ORDRE"]:
        nom, chap, titre = g["FICHIERS"][i]
        exos.append({"id": i, "fichier": nom, "chap": chap, "titre": titre, "bonus": i in g["BONUS"]})
    chapitres = [[k, v] for k, v in g["CHAPITRES"].items()]
    return json.dumps({"chapitres": chapitres, "exercices": exos}, ensure_ascii=False)


def initialiser(fichier_verif, dossier):
    """Crée les squelettes manquants. N'écrase JAMAIS un fichier existant. Renvoie « créés,gardés »."""
    g = _charger(fichier_verif)
    d = Path(dossier)
    d.mkdir(parents=True, exist_ok=True)
    crees = gardes = 0
    for nom, texte in g["SQUELETTES"].items():
        p = d / nom
        if p.exists():
            gardes += 1
        else:
            p.write_text(texte, encoding="utf-8")
            crees += 1
    return f"{crees},{gardes}"


def squelette(fichier_verif, nom_fichier):
    return _charger(fichier_verif)["SQUELETTES"].get(nom_fichier, "")


def verifier(fichier_verif, dossier, ids_csv=""):
    """Vérifie les exercices demandés (tous si ids_csv est vide). Même logique que main() des vérificateurs."""
    g = _charger(fichier_verif)
    PasEncore, Echec = g["PasEncore"], g["Echec"]
    TESTS, FICHIERS, ORDRE, BONUS = g["TESTS"], g["FICHIERS"], g["ORDRE"], g["BONUS"]
    voulus = [x for x in ids_csv.split(",") if x] or list(ORDRE)
    d = Path(dossier)
    resultats = []
    debut = time.time()
    for i in [x for x in ORDRE if x in voulus]:
        nom, chap, titre = FICHIERS[i]
        f = d / nom
        statut, msg = "OK", ""
        if not f.exists():
            statut, msg = "ABSENT", f"fichier {nom} introuvable"
        else:
            try:
                with execution.VERROU:
                    TESTS[i](f)
            except PasEncore:
                statut = "PAS ENCORE"
                msg = "lance le fichier et lis la première erreur" if (i == "E9" and "m4" in fichier_verif) \
                    else "il reste des blancs ___ à remplir"
            except Echec as e:
                statut, msg = "ECHEC", str(e)
            except Exception as e:  # noqa: BLE001
                statut, msg = "ECHEC", f"{type(e).__name__}: {e}"
        resultats.append({"id": i, "statut": statut, "message": msg, "titre": titre, "bonus": i in BONUS})
    return json.dumps({"resultats": resultats, "duree_s": round(time.time() - debut, 1)}, ensure_ascii=False)


def lancer(chemin_fichier, timeout=10, entree=""):
    """Lance un fichier de l'élève comme `python3 fichier.py`. `entree` = ce que input() lira (une ligne par appel)."""
    t0 = time.time()
    code, sortie, erreur, delai = execution.executer_script(chemin_fichier, entree=entree, timeout=timeout)
    return json.dumps({"code": code, "sortie": sortie, "erreur": erreur, "delai": delai,
                       "duree_s": round(time.time() - t0, 2)}, ensure_ascii=False)


def lancer_code(source, timeout=10):
    """Bac à sable : lance un petit bout de code saisi à la volée."""
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "bac_a_sable.py"
        p.write_text(source, encoding="utf-8")
        return lancer(str(p), timeout)


# ------------------------------------------------------------------------------------------------ défis
def defis_manifeste(module=""):
    from . import defis
    return defis.manifeste(module)


def defis_initialiser(module, dossier):
    from . import defis
    return defis.initialiser(module, dossier)


def defis_squelette(module, id_defi):
    from . import defis
    return defis.squelette(module, id_defi)


def defis_verifier(module, dossier, ids_csv=""):
    from . import defis
    return defis.verifier(module, dossier, ids_csv)
