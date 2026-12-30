# -*- coding: utf-8 -*-
"""Les 20 défis « cahier des charges » (5 par module).

Un défi = un énoncé précis, AUCUN code fourni : c'est à l'élève d'écrire le programme (ou la fonction) complet.
Chaque défi contient :
  - cahier   : ce que le code doit faire (HTML)
  - type     : "prog" (lit stdin, écrit stdout) ou "fonction" (une ou plusieurs fonctions à écrire)
  - cas      : les tests (les 2 premiers servent d'exemples dans l'énoncé)
  - indices  : 3 niveaux d'aide
  - solution : une solution de référence (affichée seulement dans le corrigé, dernier recours)
  - pourquoi : l'explication de la solution
Le contexte « drone » est toujours de la SIMULATION : aucune valeur ici ne sert à piloter un vrai appareil.
"""

# ---------------------------------------------------------------------------------------------------------------
# Modèle d'un cas :
#   prog     : (entrée tapée, sortie attendue)
#   fonction : {"fn": nom, "args": [...], "attendu": valeur}  ou  {"fn":..., "args":[...], "leve": ("ValueError", ["mot", ...])}
# ---------------------------------------------------------------------------------------------------------------


def _f(fn, args, attendu):
    return {"fn": fn, "args": list(args), "attendu": attendu}


def _e(fn, args, exc, contient=()):
    return {"fn": fn, "args": list(args), "leve": [exc, list(contient)]}


DEFIS = [
    # =========================================================================================== M1
    dict(
        id="D1", module="m1", titre="Vitesse en km/h", type="prog", contraintes=["fstring"],
        cahier=(
            "<p>Ton programme lit <b>une vitesse en mètres par seconde</b> (un nombre, éventuellement à virgule, "
            "écrit avec un point : <code>25.5</code>) puis affiche la même vitesse convertie en <b>km/h</b>.</p>"
            "<ul><li>1 m/s = 3,6 km/h.</li>"
            "<li>La vitesse lue <b>et</b> le résultat sont affichés avec <b>exactement 1 décimale</b>.</li>"
            "<li>Une seule ligne affichée, au format : <code>18.0 m/s = 64.8 km/h</code></li></ul>"
            "<p>Contrainte : utilise une f-string pour construire la ligne.</p>"
        ),
        indices=[
            "Il faut trois choses dans l'ordre : lire un texte, le transformer en nombre à virgule, calculer. Quel type donne un nombre à virgule ?",
            "<code>input()</code> renvoie du texte ; <code>float(...)</code> le convertit. Pour afficher « 1 décimale », une f-string accepte une option après le deux-points : <code>{valeur:.1f}</code>.",
            "Trame : <code>v = float(input())</code> ; <code>kmh = v * ___</code> ; <code>print(f\"{v:.1f} m/s = {___:.1f} km/h\")</code>.",
        ],
        cas=[("18\n", "18.0 m/s = 64.8 km/h"), ("25.5\n", "25.5 m/s = 91.8 km/h"), ("0\n", "0.0 m/s = 0.0 km/h"),
             ("12.34\n", "12.3 m/s = 44.4 km/h"), ("7\n", "7.0 m/s = 25.2 km/h"), ("100\n", "100.0 m/s = 360.0 km/h")],
        solution='v = float(input())\nkmh = v * 3.6\nprint(f"{v:.1f} m/s = {kmh:.1f} km/h")\n',
        pourquoi=(
            "<p><code>input()</code> renvoie toujours du <b>texte</b> : sans <code>float()</code>, on ne pourrait pas multiplier. "
            "Le format <code>:.1f</code> arrondit à l'affichage <i>sans changer la valeur</i> stockée dans <code>kmh</code> : "
            "on garde la précision dans les calculs et on arrondit seulement pour montrer.</p>"
            "<p><b>Erreurs fréquentes.</b> Oublier <code>float()</code> (erreur de type), écrire <code>int(input())</code> "
            "(« 25.5 » plante), mettre un message dans <code>input(\"...\")</code> (il s'affiche et fausse la comparaison).</p>"
        ),
    ),
    dict(
        id="D2", module="m1", titre="Autonomie restante", type="prog", contraintes=["fstring"],
        cahier=(
            "<p>Une batterie de simulation a une <b>capacité</b> en mAh et alimente un appareil qui consomme un "
            "<b>courant moyen</b> en mA. Ton programme lit deux entiers (un par ligne) : la capacité, puis le courant.</p>"
            "<ul><li>Autonomie en minutes = capacité × 60 ÷ courant, <b>arrondie vers le bas</b> à la minute.</li>"
            "<li>Affiche-la en heures et minutes, les minutes sur <b>2 chiffres</b> :</li></ul>"
            "<p><code>Autonomie : 2 h 30 min</code> (et <code>Autonomie : 0 h 05 min</code> pour 5 minutes).</p>"
            "<p>C'est une estimation d'apprentissage : elle ne sert jamais à décider d'un vol réel.</p>"
        ),
        indices=[
            "Calcule d'abord le nombre total de minutes (un entier), puis sépare-le en heures et en minutes restantes. Quel opérateur donne le quotient entier ? Lequel donne le reste ?",
            "<code>//</code> donne le quotient entier, <code>%</code> le reste. La fonction <code>divmod(a, b)</code> donne les deux d'un coup. Pour 2 chiffres : <code>{minutes:02d}</code>.",
            "Trame : <code>total = capacite * 60 // courant</code> ; <code>heures, minutes = divmod(total, ___)</code> ; <code>print(f\"Autonomie : {heures} h {minutes:___} min\")</code>.",
        ],
        cas=[("5000\n2000\n", "Autonomie : 2 h 30 min"), ("3000\n1800\n", "Autonomie : 1 h 40 min"),
             ("2200\n4000\n", "Autonomie : 0 h 33 min"), ("100\n1200\n", "Autonomie : 0 h 05 min"),
             ("10000\n3000\n", "Autonomie : 3 h 20 min"), ("1000\n700\n", "Autonomie : 1 h 25 min")],
        solution=('capacite = int(input())\ncourant = int(input())\nminutes_totales = capacite * 60 // courant\n'
                  'heures, minutes = divmod(minutes_totales, 60)\nprint(f"Autonomie : {heures} h {minutes:02d} min")\n'),
        pourquoi=(
            "<p>Le piège du cas <code>1000 / 700</code> : 85,71 minutes. <code>//</code> donne <b>85</b> (arrondi vers le bas), "
            "alors que <code>round()</code> donnerait 86. Pour une autonomie, on annonce toujours le plus prudent : jamais plus que ce qu'on a vraiment.</p>"
            "<p><code>divmod(total, 60)</code> évite d'écrire deux fois la même division. <code>:02d</code> ajoute le zéro qui manque (<code>05</code>).</p>"
            "<p><b>Erreurs fréquentes.</b> Utiliser <code>/</code> (on obtient un <code>float</code> et l'affichage devient « 2.5 h »), "
            "oublier le <code>:02d</code>, mélanger l'ordre des deux lectures.</p>"
        ),
    ),
    dict(
        id="D3", module="m1", titre="Distance parcourue", type="prog", contraintes=["fstring"],
        cahier=(
            "<p>Ton programme lit une <b>vitesse en km/h</b> (nombre à virgule possible) puis une <b>durée en minutes</b> (entier), "
            "un nombre par ligne. Il affiche la distance parcourue sur <b>deux lignes</b> :</p>"
            "<ul><li>ligne 1 : la distance en km avec <b>2 décimales</b> : <code>Distance : 36.00 km</code></li>"
            "<li>ligne 2 : la même distance en mètres, <b>arrondie à l'entier le plus proche</b> : <code>Soit 36000 m</code></li></ul>"
            "<p>Rappel : distance = vitesse × durée en heures, et une heure = 60 minutes.</p>"
        ),
        indices=[
            "Convertis d'abord la durée en heures (diviser par quoi ?), puis multiplie par la vitesse. Les mètres sont les km × 1000.",
            "Deux conversions de type : <code>float(input())</code> pour la vitesse, <code>int(input())</code> pour la durée. L'arrondi à l'entier le plus proche : <code>round(x)</code>.",
            "Trame : <code>km = vitesse * duree / ___</code> ; <code>print(f\"Distance : {km:.2f} km\")</code> ; <code>print(f\"Soit {round(km * ___)} m\")</code>.",
        ],
        cas=[("72\n30\n", "Distance : 36.00 km\nSoit 36000 m"), ("54.5\n40\n", "Distance : 36.33 km\nSoit 36333 m"),
             ("36\n10\n", "Distance : 6.00 km\nSoit 6000 m"), ("0\n25\n", "Distance : 0.00 km\nSoit 0 m"),
             ("90.5\n7\n", "Distance : 10.56 km\nSoit 10558 m")],
        solution=('vitesse = float(input())\nduree = int(input())\nkm = vitesse * duree / 60\n'
                  'print(f"Distance : {km:.2f} km")\nprint(f"Soit {round(km * 1000)} m")\n'),
        pourquoi=(
            "<p>On calcule <b>une seule fois</b> <code>km</code> avec toute sa précision, puis on l'affiche de deux façons. "
            "Si on avait arrondi à 2 décimales <i>avant</i> de convertir en mètres, on aurait perdu de la précision "
            "(36,33 km → 36330 m au lieu de 36333 m) : on arrondit toujours à la fin.</p>"
            "<p><code>round(x)</code> sans second argument renvoie un <code>int</code> ; <code>int(x)</code> aurait <i>coupé</i> la partie décimale au lieu d'arrondir.</p>"
        ),
    ),
    dict(
        id="D4", module="m1", titre="Fiche d'état alignée", type="prog", contraintes=["fstring"],
        cahier=(
            "<p>Ton programme lit trois lignes : un <b>nom</b> (texte), une <b>altitude</b> en mètres (nombre à virgule) "
            "et un <b>niveau de batterie</b> en % (entier). Il affiche une petite fiche de 3 lignes, "
            "dont les deux-points sont alignés :</p>"
            "<pre>Nom      : FlightBot\nAltitude :   120.5 m\nBatterie :  87 %</pre>"
            "<ul><li>Les étiquettes (<code>Nom</code>, <code>Altitude</code>, <code>Batterie</code>) occupent <b>8 caractères</b>, alignées à gauche, puis <code> : </code>.</li>"
            "<li>L'altitude est alignée <b>à droite sur 7 caractères</b>, avec 1 décimale, puis <code> m</code>.</li>"
            "<li>La batterie est alignée <b>à droite sur 3 caractères</b>, puis <code> %</code>.</li></ul>"
            "<p>Contrainte : tout se fait avec des f-strings (pas d'espaces tapés à la main pour aligner).</p>"
        ),
        indices=[
            "Les f-strings savent aligner : après les deux-points, <code>&lt;</code> aligne à gauche, <code>&gt;</code> à droite, suivis de la largeur.",
            "Exemples : <code>{texte:&lt;8}</code> (gauche, 8 car.), <code>{nombre:&gt;7.1f}</code> (droite, 7 car., 1 décimale). Pour une étiquette fixe, tu peux écrire <code>{'Nom':&lt;8}</code>.",
            "Trame : <code>print(f\"{'Nom':&lt;8} : {nom}\")</code> ; <code>print(f\"{'Altitude':&lt;8} : {altitude:&gt;7.1f} m\")</code> ; et la même idée pour la batterie avec <code>&gt;3</code>.",
        ],
        cas=[("FlightBot\n120.5\n87\n", "Nom      : FlightBot\nAltitude :   120.5 m\nBatterie :  87 %"),
             ("Sim\n5\n100\n", "Nom      : Sim\nAltitude :     5.0 m\nBatterie : 100 %"),
             ("X\n1234.56\n5\n", "Nom      : X\nAltitude :  1234.6 m\nBatterie :   5 %")],
        solution=('nom = input()\naltitude = float(input())\nbatterie = int(input())\n'
                  'print(f"{\'Nom\':<8} : {nom}")\nprint(f"{\'Altitude\':<8} : {altitude:>7.1f} m")\n'
                  'print(f"{\'Batterie\':<8} : {batterie:>3} %")\n'),
        pourquoi=(
            "<p>Un tableau lisible vient de <b>largeurs fixes</b> : <code>&lt;8</code> réserve 8 cases en alignant à gauche, "
            "<code>&gt;7.1f</code> réserve 7 cases en alignant à droite. Les chiffres s'alignent alors par leurs unités, "
            "ce qui est exactement ce qu'on veut pour une télémétrie lue d'un coup d'œil.</p>"
            "<p><b>Erreur fréquente.</b> Taper des espaces à la main : ça marche pour une valeur et ça casse pour la suivante (100 % a 3 chiffres, 5 % en a 1).</p>"
        ),
    ),
    dict(
        id="D5", module="m1", titre="Portée de plané (estimation)", type="prog", contraintes=["fstring"],
        cahier=(
            "<p>Un planeur a une <b>finesse</b> : un planeur de finesse 12 avance de 12 m pour chaque mètre d'altitude perdu "
            "(distance = altitude × finesse). Ton programme lit trois nombres, un par ligne :</p>"
            "<ol><li>l'altitude de départ en mètres,</li><li>la finesse,</li><li>la vitesse sol en km/h.</li></ol>"
            "<p>Il affiche deux lignes :</p>"
            "<ul><li><code>Portée : 3.6 km</code> : la portée en km, <b>1 décimale</b> ;</li>"
            "<li><code>Durée : 6 min</code> : la durée du plané en minutes, <b>arrondie à l'entier le plus proche</b>.</li></ul>"
            "<p>Estimation d'apprentissage en air calme : aucune décision de vol réel ne s'appuie sur ce calcul.</p>"
        ),
        indices=[
            "Trois étapes : portée en mètres (altitude × finesse), puis en km, puis durée = distance ÷ vitesse (en heures), à convertir en minutes.",
            "Les trois valeurs sont des nombres à virgule : <code>float(input())</code> trois fois. Durée en heures = <code>portee_km / vitesse</code>, en minutes : × 60.",
            "Trame : <code>portee_km = altitude * finesse / ___</code> ; <code>minutes = portee_km / vitesse * ___</code> ; <code>print(f\"Durée : {round(minutes)} min\")</code>.",
        ],
        cas=[("300\n12\n36\n", "Portée : 3.6 km\nDurée : 6 min"), ("120\n15.5\n40\n", "Portée : 1.9 km\nDurée : 3 min"),
             ("500\n10\n50\n", "Portée : 5.0 km\nDurée : 6 min"), ("80\n8\n30\n", "Portée : 0.6 km\nDurée : 1 min"),
             ("1000\n9.5\n45\n", "Portée : 9.5 km\nDurée : 13 min"),
             ("12000\n20\n60\n", "Portée : 240.0 km\nDurée : 240 min")],
        solution=('altitude = float(input())\nfinesse = float(input())\nvitesse = float(input())\n'
                  'portee_km = altitude * finesse / 1000\nminutes = portee_km / vitesse * 60\n'
                  'print(f"Portée : {portee_km:.1f} km")\nprint(f"Durée : {round(minutes)} min")\n'),
        pourquoi=(
            "<p>La durée se calcule avec la portée <b>exacte</b> (pas celle arrondie à 1 décimale à l'affichage) : "
            "pour <code>80, 8, 30</code>, la portée affichée est 0,6 km mais la vraie valeur est 0,64 km, et c'est elle qui donne 1,28 min → 1 min. "
            "Calculer avec la valeur arrondie donnerait un résultat légèrement faux.</p>"
            "<p><b>Idée à retenir :</b> on arrondit <i>pour afficher</i>, jamais pour calculer.</p>"
        ),
    ),

    # =========================================================================================== M2
    dict(
        id="D1", module="m2", titre="État de la batterie", type="prog", contraintes=[],
        cahier=(
            "<p>Ton programme lit <b>un pourcentage de batterie</b> (entier) et affiche <b>un seul mot</b> :</p>"
            "<ul><li><code>INVALIDE</code> si le nombre est inférieur à 0 ou supérieur à 100 ;</li>"
            "<li><code>OK</code> si le niveau est de 50 ou plus ;</li>"
            "<li><code>BAS</code> s'il est de 20 à 49 ;</li>"
            "<li><code>CRITIQUE</code> s'il est de 0 à 19.</li></ul>"
            "<p>Les bornes comptent : 50 est <code>OK</code>, 20 est <code>BAS</code>, 100 est <code>OK</code>, 101 est <code>INVALIDE</code>.</p>"
        ),
        indices=[
            "Plusieurs cas qui s'excluent : une chaîne <code>if / elif / else</code>. Quel cas doit être testé en premier pour ne pas classer 150 % comme « OK » ?",
            "Teste d'abord la validité (<code>&lt; 0</code> ou <code>&gt; 100</code>), ensuite du plus haut seuil au plus bas. <code>&gt;=</code> inclut la borne, <code>&gt;</code> l'exclut.",
            "Trame : <code>if p &lt; 0 or p &gt; 100:</code> → INVALIDE ; <code>elif p &gt;= ___:</code> → OK ; <code>elif p &gt;= ___:</code> → BAS ; <code>else:</code> → CRITIQUE.",
        ],
        cas=[("75\n", "OK"), ("49\n", "BAS"), ("19\n", "CRITIQUE"), ("50\n", "OK"), ("20\n", "BAS"), ("0\n", "CRITIQUE"),
             ("100\n", "OK"), ("101\n", "INVALIDE"), ("-1\n", "INVALIDE")],
        solution=('p = int(input())\nif p < 0 or p > 100:\n    print("INVALIDE")\nelif p >= 50:\n    print("OK")\n'
                  'elif p >= 20:\n    print("BAS")\nelse:\n    print("CRITIQUE")\n'),
        pourquoi=(
            "<p>Dans une chaîne <code>if/elif/else</code>, Python s'arrête au <b>premier</b> test vrai : l'ordre fait partie de la logique. "
            "Si on testait <code>p &gt;= 50</code> en premier, 150 afficherait « OK » : la validité doit passer avant tout.</p>"
            "<p>Les tests qui ont attrapé le plus d'erreurs sont les <b>bornes</b> (49/50, 19/20, 100/101) : c'est là que <code>&gt;</code> et <code>&gt;=</code> se confondent.</p>"
        ),
    ),
    dict(
        id="D2", module="m2", titre="Moyenne jusqu'à « fin »", type="prog", contraintes=["while"],
        cahier=(
            "<p>Ton programme lit des <b>mesures</b> (nombres, un par ligne) jusqu'à ce que l'utilisateur tape le mot <code>fin</code>. "
            "Il affiche alors la moyenne des mesures :</p>"
            "<ul><li><code>Moyenne : 20.00</code> (2 décimales) ;</li>"
            "<li>si aucune mesure n'a été saisie (la première ligne est <code>fin</code>) : <code>Aucune mesure</code>.</li></ul>"
            "<p>Ce qui suit <code>fin</code> est ignoré. Contrainte : utilise une boucle <code>while</code>.</p>"
        ),
        indices=[
            "Tu ne sais pas à l'avance combien de lignes arriveront : quelle boucle répète « tant que » une condition est vraie ?",
            "Il te faut deux compteurs : la somme et le nombre de mesures. Ne divise qu'à la fin, et seulement si le nombre n'est pas 0 (sinon <code>ZeroDivisionError</code>).",
            "Trame : lire une ligne ; <code>while ligne != \"fin\":</code> convertir, ajouter à la somme, compter, <b>relire une ligne</b> ; après la boucle : <code>if n == 0:</code> … <code>else:</code> …",
        ],
        cas=[("10\n20\n30\nfin\n", "Moyenne : 20.00"), ("fin\n", "Aucune mesure"), ("12.5\n13\nfin\n", "Moyenne : 12.75"),
             ("1\n2\nfin\n", "Moyenne : 1.50"), ("7\nfin\n", "Moyenne : 7.00"), ("-5\n5\n10\nfin\n", "Moyenne : 3.33"),
             ("4\nfin\n999\n", "Moyenne : 4.00")],
        solution=('somme = 0.0\nn = 0\nligne = input()\nwhile ligne != "fin":\n    somme += float(ligne)\n    n += 1\n'
                  '    ligne = input()\nif n == 0:\n    print("Aucune mesure")\nelse:\n    print(f"Moyenne : {somme / n:.2f}")\n'),
        pourquoi=(
            "<p>La lecture se fait <b>avant</b> la boucle puis <b>à la fin</b> de chaque tour : ainsi le test <code>ligne != \"fin\"</code> "
            "porte toujours sur la dernière ligne lue, et « fin » n'est jamais converti en nombre (<code>float(\"fin\")</code> planterait).</p>"
            "<p>Le cas « aucune mesure » existe parce qu'une division par zéro est une erreur : on prévoit le cas avant qu'il ne casse le programme. "
            "C'est exactement le réflexe d'un programme de télémétrie qui ne doit pas s'arrêter sur un capteur muet.</p>"
        ),
    ),
    dict(
        id="D3", module="m2", titre="Mesures au-dessus du seuil", type="prog", contraintes=["boucle"],
        cahier=(
            "<p>Ton programme lit :</p>"
            "<ol><li>un <b>seuil</b> (nombre à virgule) ;</li><li>un entier <b>n</b> : le nombre de mesures à venir ;</li>"
            "<li>puis <b>n</b> mesures, une par ligne.</li></ol>"
            "<p>Il affiche combien de mesures sont <b>strictement au-dessus</b> du seuil, sur le total :</p>"
            "<p><code>Au-dessus du seuil : 2/5</code></p>"
            "<p>Une mesure <i>égale</i> au seuil ne compte pas. Si n vaut 0, le résultat est <code>0/0</code>.</p>"
        ),
        indices=[
            "Le nombre de tours est connu à l'avance (n) : quelle boucle est faite pour répéter un nombre précis de fois ?",
            "<code>for _ in range(n):</code> répète n fois. Dans la boucle : lire, convertir en <code>float</code>, comparer avec <code>&gt;</code> (strictement), compter.",
            "Trame : <code>compteur = 0</code> ; <code>for _ in range(n):</code> → <code>mesure = float(input())</code> → <code>if mesure &gt; seuil:</code> → <code>compteur += 1</code> ; puis le <code>print</code> avec deux nombres séparés par <code>/</code>.",
        ],
        cas=[("30\n5\n28\n31\n30\n45.5\n12\n", "Au-dessus du seuil : 2/5"), ("10\n3\n50\n60\n70\n", "Au-dessus du seuil : 3/3"),
             ("10\n0\n", "Au-dessus du seuil : 0/0"), ("0\n2\n-1\n-2\n", "Au-dessus du seuil : 0/2"),
             ("25.5\n4\n25.5\n25.6\n25.4\n100\n", "Au-dessus du seuil : 2/4")],
        solution=('seuil = float(input())\nn = int(input())\nau_dessus = 0\nfor _ in range(n):\n    mesure = float(input())\n'
                  '    if mesure > seuil:\n        au_dessus += 1\nprint(f"Au-dessus du seuil : {au_dessus}/{n}")\n'),
        pourquoi=(
            "<p>Quand le nombre de répétitions est <b>connu</b>, <code>for … in range(n)</code> est plus sûr qu'un <code>while</code> : "
            "pas de compteur à incrémenter à la main, donc pas de boucle infinie par oubli. Le <code>_</code> dit « je n'utilise pas la variable de boucle ».</p>"
            "<p>« Strictement » = <code>&gt;</code> et non <code>&gt;=</code> : le cas <code>25.5</code> (égal au seuil) est là pour le vérifier.</p>"
        ),
    ),
    dict(
        id="D4", module="m2", titre="Compte à rebours avec bips", type="prog", contraintes=["boucle"],
        cahier=(
            "<p>Ton programme lit un entier <b>n ≥ 0</b> et affiche un compte à rebours, un nombre par ligne, de n jusqu'à 1 :</p>"
            "<ul><li>les nombres <b>divisibles par 5</b> sont suivis de <code> (bip)</code> : <code>10 (bip)</code> ;</li>"
            "<li>après 1, affiche la ligne <code>Décollage simulé !</code> ;</li>"
            "<li>si n vaut 0, seule la ligne <code>Décollage simulé !</code> est affichée.</li></ul>"
            "<p>Exemple pour n = 6 : <code>6</code>, <code>5 (bip)</code>, <code>4</code>, <code>3</code>, <code>2</code>, <code>1</code>, <code>Décollage simulé !</code></p>"
        ),
        indices=[
            "Il faut une boucle qui descend, et dans la boucle une décision : « divisible par 5 ou non ». Quel opérateur donne le reste d'une division ?",
            "<code>n % 5 == 0</code> teste la divisibilité par 5. Avec <code>while n &gt;= 1:</code>, n'oublie pas de <b>diminuer</b> n à chaque tour (<code>n -= 1</code>), sinon la boucle ne finit jamais.",
            "Trame : <code>while n &gt;= 1:</code> → <code>if n % 5 == 0:</code> afficher avec « (bip) » <code>else:</code> afficher seul → <code>n -= 1</code> ; après la boucle, le message final (une seule fois, à la bonne indentation).",
        ],
        cas=[("3\n", "3\n2\n1\nDécollage simulé !"), ("0\n", "Décollage simulé !"),
             ("10\n", "10 (bip)\n9\n8\n7\n6\n5 (bip)\n4\n3\n2\n1\nDécollage simulé !"), ("1\n", "1\nDécollage simulé !"),
             ("5\n", "5 (bip)\n4\n3\n2\n1\nDécollage simulé !"), ("12\n", "12\n11\n10 (bip)\n9\n8\n7\n6\n5 (bip)\n4\n3\n2\n1\nDécollage simulé !")],
        solution=('n = int(input())\nwhile n >= 1:\n    if n % 5 == 0:\n        print(f"{n} (bip)")\n    else:\n        print(n)\n'
                  '    n -= 1\nprint("Décollage simulé !")\n'),
        pourquoi=(
            "<p>Deux erreurs classiques sur ce défi : <b>oublier <code>n -= 1</code></b> (boucle infinie : le vérificateur la coupe au bout de quelques secondes) "
            "et <b>indenter le message final dans la boucle</b> (il s'afficherait à chaque tour). "
            "Le message final est <i>après</i> la boucle, au niveau d'indentation du <code>while</code>.</p>"
            "<p>Le cas <code>0</code> prouve que la boucle peut ne <i>jamais</i> s'exécuter : <code>while n &gt;= 1</code> est faux dès le départ, et le programme continue normalement.</p>"
        ),
    ),
    dict(
        id="D5", module="m2", titre="Première mesure sous le seuil", type="prog", contraintes=["while"],
        cahier=(
            "<p>Ton programme lit d'abord un <b>seuil</b> (nombre à virgule), puis des mesures (une par ligne) jusqu'au mot <code>fin</code>.</p>"
            "<p>Il affiche le <b>rang</b> (1 pour la première mesure, 2 pour la deuxième…) de la <b>première</b> mesure "
            "<b>strictement inférieure</b> au seuil :</p>"
            "<p><code>Première mesure sous le seuil : rang 3</code></p>"
            "<p>Si aucune mesure n'est sous le seuil (ou s'il n'y a aucune mesure) : <code>Aucune mesure sous le seuil</code>.</p>"
            "<p>Contrainte : utilise une boucle <code>while</code>.</p>"
        ),
        indices=[
            "Comme pour la moyenne : lecture jusqu'à « fin ». Il te faut en plus un numéro de rang qui avance à chaque mesure, et une façon de retenir <i>la première</i> trouvaille seulement.",
            "Garde une variable <code>trouve = 0</code> (0 = rien trouvé). Quand une mesure est sous le seuil <b>et</b> que <code>trouve</code> vaut encore 0, copie le rang dedans. Alternative : <code>break</code> dès la première trouvaille.",
            "Trame : <code>rang = 0</code> ; <code>while ligne != \"fin\":</code> → <code>rang += 1</code> → <code>if ... &lt; seuil and trouve == 0:</code> → <code>trouve = rang</code> → relire ; puis afficher selon que <code>trouve</code> est 0 ou non.",
        ],
        cas=[("20\n25\n22\n19\n30\nfin\n", "Première mesure sous le seuil : rang 3"), ("20\n25\n30\nfin\n", "Aucune mesure sous le seuil"),
             ("20\nfin\n", "Aucune mesure sous le seuil"), ("20\n20\n19.9\nfin\n", "Première mesure sous le seuil : rang 2"),
             ("10\n5\n3\nfin\n", "Première mesure sous le seuil : rang 1"),
             ("15\n40\n41\n42\n43\n14\n13\nfin\n", "Première mesure sous le seuil : rang 5")],
        solution=('seuil = float(input())\nrang = 0\ntrouve = 0\nligne = input()\nwhile ligne != "fin":\n    rang += 1\n'
                  '    if trouve == 0 and float(ligne) < seuil:\n        trouve = rang\n    ligne = input()\n'
                  'if trouve > 0:\n    print(f"Première mesure sous le seuil : rang {trouve}")\nelse:\n    print("Aucune mesure sous le seuil")\n'),
        pourquoi=(
            "<p>Le rang <b>0</b> sert de « drapeau » : il ne peut pas être un vrai rang (on compte à partir de 1), donc <code>trouve == 0</code> veut dire « rien trouvé pour l'instant ». "
            "La condition <code>trouve == 0 and …</code> empêche d'écraser la première trouvaille par les suivantes.</p>"
            "<p>On retrouve ce schéma partout : chercher le premier capteur en défaut, le premier point hors zone… "
            "Le test <b>strict</b> (<code>&lt;</code>) est vérifié par le cas où la mesure vaut exactement 20.</p>"
        ),
    ),

    # =========================================================================================== M3
    dict(
        id="D1", module="m3", titre="Moyenne mobile", type="prog", contraintes=["pas_import"],
        cahier=(
            "<p>La <b>moyenne mobile</b> lisse des mesures bruitées. Ton programme lit :</p>"
            "<ol><li>une ligne de <b>mesures</b> séparées par des espaces (nombres à virgule possibles) ;</li>"
            "<li>un entier <b>k ≥ 1</b> : la taille de la fenêtre.</li></ol>"
            "<p>Il affiche, sur <b>une seule ligne</b> séparées par des espaces, la moyenne de chaque groupe de k mesures consécutives, "
            "avec <b>1 décimale</b> chacune : pour <code>10 20 30 40 50</code> et k = 3 → <code>20.0 30.0 40.0</code>.</p>"
            "<p>Si k est plus grand que le nombre de mesures : <code>Fenêtre trop grande</code>.</p>"
            "<p>Contrainte : pas de bibliothèque (aucun <code>import</code>) : seulement les listes et leurs outils de base.</p>"
        ),
        indices=[
            "Il y a (n − k + 1) fenêtres. Pour chacune, quelle tranche de la liste faut-il prendre ? Rappelle-toi le découpage <code>liste[debut:fin]</code>.",
            "<code>input().split()</code> donne une liste de textes : convertis chaque élément avec <code>float</code> (compréhension de liste ou boucle). La fenêtre qui commence en <code>i</code> est <code>valeurs[i:i + k]</code> ; <code>sum()</code> additionne.",
            "Trame : <code>for i in range(len(valeurs) - k + ___):</code> → <code>fenetre = valeurs[i:i + k]</code> → ajouter <code>f\"{sum(fenetre) / k:.1f}\"</code> à une liste de textes ; à la fin <code>\" \".join(...)</code>.",
        ],
        cas=[("10 20 30 40 50\n3\n", "20.0 30.0 40.0"), ("2 4 9 3\n2\n", "3.0 6.5 6.0"), ("5 7\n2\n", "6.0"),
             ("1 2\n3\n", "Fenêtre trop grande"), ("10 11 12 13\n1\n", "10.0 11.0 12.0 13.0"), ("1.5 2.5 3.5\n3\n", "2.5")],
        solution=('valeurs = [float(x) for x in input().split()]\nk = int(input())\nif k > len(valeurs):\n    print("Fenêtre trop grande")\n'
                  'else:\n    moyennes = []\n    for i in range(len(valeurs) - k + 1):\n        fenetre = valeurs[i:i + k]\n'
                  '        moyennes.append(f"{sum(fenetre) / k:.1f}")\n    print(" ".join(moyennes))\n'),
        pourquoi=(
            "<p>Le nombre de fenêtres vaut <code>len(valeurs) - k + 1</code> : avec 5 mesures et k = 3, il y a 3 positions de départ (0, 1, 2). "
            "Un « +1 » oublié fait perdre la dernière fenêtre — c'est l'<b>erreur d'un cran</b> (off-by-one), la plus fréquente avec les tranches.</p>"
            "<p>Le découpage <code>valeurs[i:i + k]</code> exclut la borne de fin, donc il contient exactement k éléments. "
            "<code>\" \".join(...)</code> n'accepte que des textes : c'est pour ça qu'on formate chaque moyenne <i>avant</i>.</p>"
        ),
    ),
    dict(
        id="D2", module="m3", titre="Compter les modes de vol", type="prog", contraintes=["pas_import"],
        cahier=(
            "<p>Ton programme lit <b>une ligne</b> de modes de vol (simulés) séparés par des espaces, par exemple "
            "<code>AUTO MANUEL AUTO RTL AUTO MANUEL</code>. Il affiche <b>une ligne par mode différent</b> :</p>"
            "<p><code>AUTO : 3</code></p>"
            "<p>Ordre d'affichage : le mode le plus fréquent d'abord ; à égalité de nombre, ordre <b>alphabétique</b>.</p>"
            "<p>Contrainte : utilise un <b>dictionnaire</b> pour compter, sans bibliothèque (aucun <code>import</code>, donc pas de <code>Counter</code>).</p>"
        ),
        indices=[
            "Le mode est la clé, le nombre d'apparitions est la valeur. Pour chaque mot lu : s'il est déjà dans le dictionnaire, ajoute 1 ; sinon, il apparaît pour la 1re fois.",
            "<code>compte[m] = compte.get(m, 0) + 1</code> couvre les deux cas d'un coup. Pour trier sur deux critères, <code>sorted(..., key=...)</code> accepte un tuple : <code>(-nombre, nom)</code> met les plus grands nombres d'abord, puis l'ordre alphabétique.",
            "Trame : <code>compte = {}</code> ; <code>for m in modes:</code> … ; <code>for mode in sorted(compte, key=lambda m: (-compte[m], m)):</code> → <code>print(f\"{mode} : {compte[mode]}\")</code>.",
        ],
        cas=[("AUTO MANUEL AUTO RTL AUTO MANUEL\n", "AUTO : 3\nMANUEL : 2\nRTL : 1"), ("B A B A C\n", "A : 2\nB : 2\nC : 1"),
             ("RTL\n", "RTL : 1"), ("X X X X\n", "X : 4"), ("rtl AUTO auto AUTO\n", "AUTO : 2\nauto : 1\nrtl : 1")],
        solution=('modes = input().split()\ncompte = {}\nfor m in modes:\n    compte[m] = compte.get(m, 0) + 1\n'
                  'for mode in sorted(compte, key=lambda m: (-compte[m], m)):\n    print(f"{mode} : {compte[mode]}")\n'),
        pourquoi=(
            "<p>Un dictionnaire est fait pour « associer un nombre à un nom » : accès direct, sans reparcourir la liste. "
            "<code>.get(m, 0)</code> renvoie 0 quand la clé n'existe pas encore, ce qui évite un <code>KeyError</code> et un <code>if</code> de plus.</p>"
            "<p>Le tri par tuple <code>(-nombre, nom)</code> : Python compare les tuples élément par élément ; le signe moins inverse l'ordre numérique "
            "sans toucher à l'ordre alphabétique. Remarque : en ASCII, les majuscules sont avant les minuscules (<code>AUTO</code> avant <code>auto</code>), "
            "c'est l'ordre de <code>sorted</code> par défaut et il est attendu ici.</p>"
        ),
    ),
    dict(
        id="D3", module="m3", titre="Fusionner deux configurations", type="prog", contraintes=["pas_import"],
        cahier=(
            "<p>Une configuration est une liste de lignes <code>cle=valeur</code>. Ton programme lit :</p>"
            "<ol><li>la <b>configuration par défaut</b> : des lignes <code>cle=valeur</code>, jusqu'à une <b>ligne vide</b> ;</li>"
            "<li>la <b>configuration de l'utilisateur</b> : des lignes <code>cle=valeur</code>, jusqu'au mot <code>fin</code>.</li></ol>"
            "<p>Il affiche la configuration finale, <b>une ligne <code>cle=valeur</code> par clé</b>, triées par ordre alphabétique des clés. "
            "Quand une clé existe dans les deux configurations, c'est la valeur de l'utilisateur qui gagne.</p>"
            "<p>Les valeurs restent du texte, et <b>peuvent contenir un « = »</b> (<code>note=a=b</code> est la clé <code>note</code> et la valeur <code>a=b</code>). "
            "Si la configuration finale est vide, rien n'est affiché.</p>"
        ),
        indices=[
            "Un dictionnaire pour la configuration. Remplis-le avec les valeurs par défaut, puis avec celles de l'utilisateur : la deuxième écriture d'une clé écrase la première.",
            "Pour séparer clé et valeur sur le <b>premier</b> « = » seulement : <code>cle, valeur = ligne.split(\"=\", 1)</code> (le <code>1</code> limite à une coupure). Deux boucles de lecture : jusqu'à <code>\"\"</code>, puis jusqu'à <code>\"fin\"</code>.",
            "Trame : <code>config = {}</code> ; <code>ligne = input()</code> ; <code>while ligne != \"\":</code> → couper, stocker, relire ; même chose avec <code>\"fin\"</code> ; <code>for cle in sorted(config):</code> → <code>print(f\"{cle}={config[cle]}\")</code>.",
        ],
        cas=[("vitesse=18\nmode=AUTO\n\nmode=MANUEL\nbuzzer=oui\nfin\n", "buzzer=oui\nmode=MANUEL\nvitesse=18"),
             ("a=1\n\nfin\n", "a=1"), ("\nx=2\nfin\n", "x=2"), ("note=a=b\nz=1\n\nz=2\nfin\n", "note=a=b\nz=2"),
             ("\nfin\n", ""), ("a=1\n\nnote=x=y\nfin\n", "a=1\nnote=x=y")],
        solution=('config = {}\nligne = input()\nwhile ligne != "":\n    cle, valeur = ligne.split("=", 1)\n    config[cle] = valeur\n'
                  '    ligne = input()\nligne = input()\nwhile ligne != "fin":\n    cle, valeur = ligne.split("=", 1)\n'
                  '    config[cle] = valeur\n    ligne = input()\nfor cle in sorted(config):\n    print(f"{cle}={config[cle]}")\n'),
        pourquoi=(
            "<p>Affecter à une clé qui existe déjà <b>remplace</b> la valeur : c'est exactement la règle « l'utilisateur gagne », sans aucun <code>if</code>. "
            "(La méthode <code>.update()</code> fait la même chose en une ligne : à toi de la découvrir dans la documentation.)</p>"
            "<p><code>split(\"=\", 1)</code> : sans le <code>1</code>, <code>note=a=b</code> donnerait <i>trois</i> morceaux et la ligne plantait "
            "(« too many values to unpack »). C'est un cas limite que les cas de test visent exprès.</p>"
        ),
    ),
    dict(
        id="D4", module="m3", titre="Capteurs manquants et inattendus", type="prog", contraintes=["set", "pas_import"],
        cahier=(
            "<p>Ton programme lit deux lignes de noms de capteurs séparés par des espaces :</p>"
            "<ol><li>les capteurs <b>attendus</b> ;</li><li>les capteurs qui ont <b>répondu</b> (peut être une ligne vide).</li></ol>"
            "<p>Il affiche deux lignes :</p>"
            "<pre>Manquants : baro, lidar\nInattendus : temp</pre>"
            "<ul><li><b>Manquants</b> = attendus mais pas répondu ; <b>Inattendus</b> = répondu mais pas attendus ;</li>"
            "<li>les noms sont triés par ordre alphabétique et séparés par <code>, </code> (virgule + espace), <b>sans doublon</b> ;</li>"
            "<li>si une liste est vide, écris <code>aucun</code> à la place.</li></ul>"
            "<p>Contrainte : utilise des <b>ensembles</b> (<code>set</code>).</p>"
        ),
        indices=[
            "« Dans A mais pas dans B » est exactement une opération d'ensembles. Transforme chaque ligne en ensemble pour supprimer aussi les doublons.",
            "<code>set(texte.split())</code> construit l'ensemble ; <code>A - B</code> donne ce qui est dans A mais pas dans B. Un ensemble n'a pas d'ordre : <code>sorted(...)</code> avant d'afficher.",
            "Trame : <code>manquants = sorted(attendus - repondus)</code> ; <code>\", \".join(manquants)</code> si la liste n'est pas vide, sinon <code>\"aucun\"</code> ; même schéma pour les inattendus.",
        ],
        cas=[("gps lidar baro imu\ngps imu temp\n", "Manquants : baro, lidar\nInattendus : temp"),
             ("gps\ngps\n", "Manquants : aucun\nInattendus : aucun"), ("a b\n\n", "Manquants : a, b\nInattendus : aucun"),
             ("gps gps lidar\nlidar\n", "Manquants : gps\nInattendus : aucun"), ("\nimu\n", "Manquants : aucun\nInattendus : imu"),
             ("a\na z y x w v\n", "Manquants : aucun\nInattendus : v, w, x, y, z")],
        solution=('attendus = set(input().split())\nrepondus = set(input().split())\nmanquants = sorted(attendus - repondus)\n'
                  'inattendus = sorted(repondus - attendus)\n'
                  'print("Manquants : " + (", ".join(manquants) if manquants else "aucun"))\n'
                  'print("Inattendus : " + (", ".join(inattendus) if inattendus else "aucun"))\n'),
        pourquoi=(
            "<p>Les ensembles suppriment les doublons et répondent vite à « est-ce que X y est ? ». "
            "La différence <code>A - B</code> remplace une boucle avec <code>if x not in B</code> : moins de code, moins de bugs. "
            "Contrepartie : <b>pas d'ordre</b>. Afficher un ensemble tel quel donnerait un ordre qui varie d'une exécution à l'autre ; <code>sorted()</code> rend la sortie reproductible, donc testable.</p>"
            "<p>Côté drone : savoir <i>quels</i> capteurs manquent avant le démarrage (en simulation !) est un contrôle de sécurité classique.</p>"
        ),
    ),
    dict(
        id="D5", module="m3", titre="Trier des waypoints", type="prog", contraintes=["pas_import"],
        cahier=(
            "<p>Ton programme lit un entier <b>n ≥ 1</b>, puis n lignes de la forme <code>nom,altitude</code> "
            "(l'altitude est un entier en mètres) : des points de passage d'un parcours simulé.</p>"
            "<p>Il affiche les points <b>triés par altitude croissante</b> (à altitude égale : ordre alphabétique des noms), "
            "numérotés à partir de 1 :</p>"
            "<pre>1. WP2 - 80 m\n2. WP1 - 120 m\n3. WP3 - 150 m\nPlus haut : WP3</pre>"
            "<p>La dernière ligne donne le nom du <b>dernier</b> point de la liste triée.</p>"
        ),
        indices=[
            "Quelle structure garde ensemble un nom et une altitude ? Un tuple. Et une liste de tuples se trie toute seule... à condition que l'altitude soit un <b>nombre</b>, pas du texte (sinon « 120 » passe avant « 80 »).",
            "Range chaque point sous la forme <code>(altitude_entiere, nom)</code> : <code>liste.sort()</code> compare d'abord l'altitude, puis le nom en cas d'égalité. <code>enumerate(liste, start=1)</code> numérote.",
            "Trame : <code>nom, altitude = input().split(\",\")</code> ; <code>points.append((int(altitude), nom))</code> ; <code>points.sort()</code> ; <code>for rang, (altitude, nom) in enumerate(points, start=1):</code> → <code>print(...)</code>.",
        ],
        cas=[("3\nWP1,120\nWP2,80\nWP3,150\n", "1. WP2 - 80 m\n2. WP1 - 120 m\n3. WP3 - 150 m\nPlus haut : WP3"),
             ("2\nB,100\nA,100\n", "1. A - 100 m\n2. B - 100 m\nPlus haut : B"), ("1\nHOME,0\n", "1. HOME - 0 m\nPlus haut : HOME"),
             ("4\nW4,0\nW1,50\nW3,120\nW2,50\n", "1. W4 - 0 m\n2. W1 - 50 m\n3. W2 - 50 m\n4. W3 - 120 m\nPlus haut : W3")],
        solution=('n = int(input())\npoints = []\nfor _ in range(n):\n    nom, altitude = input().split(",")\n'
                  '    points.append((int(altitude), nom))\npoints.sort()\n'
                  'for rang, (altitude, nom) in enumerate(points, start=1):\n    print(f"{rang}. {nom} - {altitude} m")\n'
                  'print(f"Plus haut : {points[-1][1]}")\n'),
        pourquoi=(
            "<p>Le tri de tuples compare <b>élément par élément</b> : en plaçant l'altitude en premier, on trie sur elle ; "
            "le nom ne départage que les égalités. Il faut convertir l'altitude en <code>int</code> : comparées comme <i>textes</i>, "
            "<code>\"120\"</code> &lt; <code>\"80\"</code> (on compare caractère par caractère, et « 1 » est avant « 8 »). Le premier cas de test attrape exactement cette erreur.</p>"
            "<p><code>(altitude, nom)</code> est un <b>tuple</b> : immuable et comparable, parfait pour un enregistrement de petite taille.</p>"
        ),
    ),

    # =========================================================================================== M4
    dict(
        id="D1", module="m4", titre="Lire un entier dans une plage", type="fonction", contraintes=[],
        fonctions=["lire_entier_dans_plage(texte, minimum, maximum)"],
        cahier=(
            "<p>Écris la fonction <code>lire_entier_dans_plage(texte, minimum, maximum)</code> qui <b>renvoie</b> "
            "l'entier contenu dans <code>texte</code>, si cet entier est compris entre <code>minimum</code> et <code>maximum</code> "
            "(bornes incluses).</p>"
            "<ul><li>Si <code>texte</code> n'est pas un entier (<code>\"abc\"</code>, <code>\"3.5\"</code>, <code>\"\"</code>), "
            "lève <code>ValueError</code> avec un message qui contient le texte reçu.</li>"
            "<li>Si l'entier est hors plage, lève <code>ValueError</code> avec un message qui contient <b>la valeur, le minimum et le maximum</b> "
            "(par exemple <code>42 n'est pas entre 0 et 10</code>).</li>"
            "<li>Les espaces autour sont tolérés (<code>\" 5 \"</code> vaut 5).</li></ul>"
            "<p>La fonction <b>renvoie</b> la valeur (<code>return</code>) ; elle n'affiche rien et ne lit rien au clavier.</p>"
        ),
        indices=[
            "Deux choses peuvent mal tourner : la conversion elle-même, et ensuite la plage. Pense à deux endroits distincts où lever l'erreur.",
            "<code>int(texte)</code> lève déjà <code>ValueError</code> si le texte n'est pas un entier ; tu peux l'attraper avec <code>try/except ValueError</code> pour relancer <i>ton</i> message. Test de plage : <code>minimum &lt;= valeur &lt;= maximum</code>.",
            "Trame : <code>try:</code> <code>valeur = int(texte)</code> <code>except ValueError:</code> <code>raise ValueError(f\"...{texte}...\")</code> ; puis <code>if not (minimum &lt;= valeur &lt;= maximum):</code> <code>raise ValueError(...)</code> ; <code>return valeur</code>.",
        ],
        cas=[_f("lire_entier_dans_plage", ["7", 0, 10], 7), _e("lire_entier_dans_plage", ["abc", 0, 10], "ValueError", ["abc"]),
             _e("lire_entier_dans_plage", ["42", 0, 10], "ValueError", ["42", "0", "10"]),
             _f("lire_entier_dans_plage", [" 5 ", 0, 10], 5), _f("lire_entier_dans_plage", ["10", 0, 10], 10),
             _f("lire_entier_dans_plage", ["0", 0, 10], 0), _e("lire_entier_dans_plage", ["-1", 0, 10], "ValueError", ["-1", "0", "10"]),
             _e("lire_entier_dans_plage", ["3.5", 0, 10], "ValueError", ["3.5"]), _e("lire_entier_dans_plage", ["", 0, 10], "ValueError"),
             _f("lire_entier_dans_plage", ["-3", -5, -1], -3)],
        solution=('def lire_entier_dans_plage(texte, minimum, maximum):\n    try:\n        valeur = int(texte)\n    except ValueError:\n'
                  '        raise ValueError(f"\'{texte}\' n\'est pas un entier") from None\n'
                  '    if not minimum <= valeur <= maximum:\n        raise ValueError(f"{valeur} n\'est pas entre {minimum} et {maximum}")\n'
                  '    return valeur\n'),
        pourquoi=(
            "<p>Une fonction de validation <b>ne décide pas quoi faire</b> de l'erreur (afficher, redemander, arrêter) : elle la <i>signale</i> avec <code>raise</code>, "
            "et c'est l'appelant qui choisit. C'est pour ça qu'elle ne fait ni <code>print</code> ni <code>input</code> : elle reste réutilisable et testable.</p>"
            "<p>Le message d'erreur contient les valeurs concernées : « 42 n'est pas entre 0 et 10 » se comprend sans relire le code. "
            "<code>from None</code> masque l'erreur interne d'<code>int()</code> pour ne montrer que la tienne (plus lisible).</p>"
            "<p><b>Erreur fréquente.</b> Retourner <code>None</code> ou <code>-1</code> en cas d'erreur : l'appelant peut l'oublier de tester, et la valeur fausse se propage.</p>"
        ),
    ),
    dict(
        id="D2", module="m4", titre="Convertir des unités de vitesse", type="fonction", contraintes=[],
        fonctions=["convertir(valeur, source, cible)"],
        cahier=(
            "<p>Écris la fonction <code>convertir(valeur, source, cible)</code> qui convertit une vitesse entre trois unités : "
            "<code>\"m/s\"</code>, <code>\"km/h\"</code> et <code>\"kt\"</code> (nœuds).</p>"
            "<ul><li>1 m/s = 3,6 km/h ; 1 kt = 1,852 km/h.</li>"
            "<li>Le résultat est un <code>float</code> <b>arrondi à 2 décimales</b>.</li>"
            "<li>Si l'une des unités est inconnue (<code>\"mph\"</code>…), lève <code>ValueError</code> avec un message qui contient le nom de l'unité inconnue.</li></ul>"
            "<p>Exemples : <code>convertir(10, \"m/s\", \"km/h\")</code> → <code>36.0</code> ; <code>convertir(100, \"km/h\", \"kt\")</code> → <code>54.0</code>.</p>"
            "<p>Ne fais pas 6 formules séparées : cherche une organisation où ajouter une 4e unité ne demande qu'<b>une</b> ligne.</p>"
        ),
        indices=[
            "Pour passer de n'importe quelle unité à n'importe quelle autre sans écrire toutes les paires : passe par une unité « pivot ». Laquelle choisir ?",
            "Un dictionnaire <code>{unité: facteur pour passer en m/s}</code> : convertir = multiplier par le facteur de la source (→ m/s), puis diviser par le facteur de la cible. Les facteurs : m/s → 1 ; km/h → 1/3.6 ; kt → 1.852/3.6.",
            "Trame : <code>FACTEURS = {\"m/s\": 1.0, \"km/h\": 1 / 3.6, \"kt\": 1.852 / 3.6}</code> (au niveau du module) ; dans la fonction : tester chaque unité avec <code>in FACTEURS</code>, <code>raise ValueError(...)</code> sinon ; <code>return round(valeur * FACTEURS[source] / FACTEURS[cible], 2)</code>.",
        ],
        cas=[_f("convertir", [10, "m/s", "km/h"], 36.0), _f("convertir", [36, "km/h", "m/s"], 10.0),
             _f("convertir", [100, "km/h", "kt"], 54.0), _f("convertir", [10, "kt", "km/h"], 18.52),
             _f("convertir", [10, "kt", "m/s"], 5.14), _f("convertir", [0, "m/s", "kt"], 0.0), _f("convertir", [5, "m/s", "m/s"], 5.0),
             _f("convertir", [250, "km/h", "m/s"], 69.44), _f("convertir", [12.5, "m/s", "kt"], 24.3),
             _e("convertir", [1, "mph", "km/h"], "ValueError", ["mph"]), _e("convertir", [1, "km/h", "mach"], "ValueError", ["mach"])],
        solution=('FACTEURS = {"m/s": 1.0, "km/h": 1 / 3.6, "kt": 1.852 / 3.6}\n\n\ndef convertir(valeur, source, cible):\n'
                  '    for unite in (source, cible):\n        if unite not in FACTEURS:\n            raise ValueError(f"unité inconnue : {unite}")\n'
                  '    en_ms = valeur * FACTEURS[source]\n    return round(en_ms / FACTEURS[cible], 2)\n'),
        pourquoi=(
            "<p>Avec 3 unités il y a 6 conversions possibles, avec 5 unités il y en a 20 : écrire chaque formule est impossible à maintenir. "
            "En passant par un <b>pivot</b> (le m/s), chaque unité n'a besoin que d'<i>un</i> nombre, stocké dans un dictionnaire : on ajoute une unité en ajoutant une ligne.</p>"
            "<p>Les constantes sont <b>hors</b> de la fonction (en majuscules par convention) : elles ne sont créées qu'une fois. "
            "Vérifier les deux unités <i>avant</i> de calculer garantit un message clair au lieu d'un obscur <code>KeyError</code>.</p>"
        ),
    ),
    dict(
        id="D3", module="m4", titre="Moyenne sûre", type="fonction", contraintes=[],
        fonctions=["moyenne_sure(valeurs)"],
        cahier=(
            "<p>Écris la fonction <code>moyenne_sure(valeurs)</code> qui reçoit une liste de mesures et <b>renvoie</b> leur moyenne "
            "(un <code>float</code>), en <b>ignorant</b> tout ce qui n'est pas un nombre (<code>None</code>, texte…) :</p>"
            "<ul><li><code>moyenne_sure([10, None, 30])</code> → <code>20.0</code> ;</li>"
            "<li>un texte, même numérique (<code>\"12\"</code>), est ignoré ;</li>"
            "<li>s'il ne reste <b>aucun</b> nombre (liste vide, ou rien que des valeurs ignorées), renvoie <code>None</code> ;</li>"
            "<li>la fonction ne doit <b>pas modifier</b> la liste reçue et ne doit jamais lever d'erreur.</li></ul>"
        ),
        indices=[
            "Deux étapes : d'abord ne garder que les nombres, ensuite faire la moyenne de ce qui reste — sans oublier le cas où il ne reste rien.",
            "<code>isinstance(v, (int, float))</code> teste « est-ce un nombre ». Une compréhension de liste construit une <b>nouvelle</b> liste filtrée (la liste d'origine reste intacte). <code>sum()</code> et <code>len()</code> font le reste.",
            "Trame : <code>bonnes = [v for v in valeurs if isinstance(v, (int, float))]</code> ; <code>if not bonnes:</code> <code>return None</code> ; <code>return sum(bonnes) / len(bonnes)</code>.",
        ],
        cas=[_f("moyenne_sure", [[10, 20, 30]], 20.0), _f("moyenne_sure", [[10, None, 30]], 20.0), _f("moyenne_sure", [[None, None]], None),
             _f("moyenne_sure", [[]], None), _f("moyenne_sure", [[1, "x", 3.0, 5]], 3.0), _f("moyenne_sure", [[2.5]], 2.5),
             _f("moyenne_sure", [["12", 4]], 4.0)],
        solution=('def moyenne_sure(valeurs):\n    bonnes = [v for v in valeurs if isinstance(v, (int, float))]\n    if not bonnes:\n        return None\n'
                  '    return sum(bonnes) / len(bonnes)\n'),
        pourquoi=(
            "<p>Le cas « aucune valeur valable » est traité <b>explicitement</b> : sans lui, <code>sum([]) / len([])</code> donnerait un <code>ZeroDivisionError</code>. "
            "Une fonction qui <i>ne doit jamais planter</i> (capteur muet, trame vide) décide ici de renvoyer <code>None</code>, et l'appelant sait qu'il doit le tester.</p>"
            "<p>On filtre dans une <b>nouvelle</b> liste au lieu de <code>valeurs.remove(...)</code> : modifier l'argument de l'appelant est un <i>effet de bord</i> surprenant. "
            "Le vérificateur compare la liste avant et après l'appel pour s'en assurer.</p>"
        ),
    ),
    dict(
        id="D4", module="m4", titre="Valider un waypoint", type="fonction", contraintes=[],
        fonctions=["valider_waypoint(wp)"],
        cahier=(
            "<p>Un waypoint (point de passage d'un parcours <b>simulé</b>) est un dictionnaire : "
            "<code>{\"nom\": \"A\", \"lat\": -1.95, \"lon\": 30.06, \"alt\": 100}</code>.</p>"
            "<p>Écris <code>valider_waypoint(wp)</code> qui <b>renvoie <code>True</code></b> si le waypoint est valide, "
            "et sinon lève l'exception adaptée. Les vérifications se font <b>dans cet ordre</b> :</p>"
            "<ol><li>une clé manque (dans l'ordre <code>nom</code>, <code>lat</code>, <code>lon</code>, <code>alt</code>) → <code>KeyError</code> avec le nom de la clé ;</li>"
            "<li>un type est mauvais (<code>nom</code> doit être un texte ; <code>lat</code>, <code>lon</code>, <code>alt</code> des nombres) → <code>TypeError</code> dont le message contient la clé ;</li>"
            "<li>une valeur est inacceptable → <code>ValueError</code> dont le message contient la clé : "
            "<code>nom</code> vide ; <code>lat</code> hors de −90…90 ; <code>lon</code> hors de −180…180 ; <code>alt</code> hors de 0…120 (bornes incluses).</li></ol>"
        ),
        indices=[
            "Trois familles d'erreurs, donc trois types d'exceptions différents : celui qui convient à une clé absente, à un mauvais type, à une valeur hors plage. Respecte l'ordre demandé.",
            "<code>\"lat\" in wp</code> teste la présence d'une clé ; <code>isinstance(x, str)</code> et <code>isinstance(x, (int, float))</code> testent les types. Un dictionnaire <code>LIMITES = {\"lat\": (-90, 90), ...}</code> évite de répéter trois fois le même test de plage.",
            "Trame : boucle sur <code>(\"nom\", \"lat\", \"lon\", \"alt\")</code> → <code>raise KeyError(cle)</code> ; puis les types ; puis <code>if wp[\"nom\"] == \"\"</code> ; puis <code>for cle, (bas, haut) in LIMITES.items():</code> → <code>if not bas &lt;= wp[cle] &lt;= haut:</code> <code>raise ValueError(...)</code> ; enfin <code>return True</code>.",
        ],
        cas=[_f("valider_waypoint", [{"nom": "A", "lat": -1.95, "lon": 30.06, "alt": 100}], True),
             _e("valider_waypoint", [{"nom": "A", "lat": -1.95, "lon": 30.06, "alt": 121}], "ValueError", ["alt"]),
             _e("valider_waypoint", [{"nom": "A", "lat": 91, "lon": 30.06, "alt": 10}], "ValueError", ["lat"]),
             _e("valider_waypoint", [{"nom": "A", "lat": 0, "lon": -181, "alt": 10}], "ValueError", ["lon"]),
             _e("valider_waypoint", [{"nom": "A", "lat": 0, "alt": 10}], "KeyError", ["lon"]),
             _e("valider_waypoint", [{"nom": "", "lat": 0, "lon": 0, "alt": 10}], "ValueError", ["nom"]),
             _e("valider_waypoint", [{"nom": "A", "lat": 0, "lon": 0, "alt": "haut"}], "TypeError", ["alt"]),
             _f("valider_waypoint", [{"nom": "B", "lat": 90, "lon": -180, "alt": 0}], True),
             _f("valider_waypoint", [{"nom": "B", "lat": -90, "lon": 180, "alt": 120}], True),
             _e("valider_waypoint", [{"nom": 5, "lat": 0, "lon": 0, "alt": 10}], "TypeError", ["nom"]),
             _e("valider_waypoint", [{"nom": "A", "lat": 0, "lon": 0, "alt": -1}], "ValueError", ["alt"]),
             _e("valider_waypoint", [{"nom": "A", "lat": -91, "lon": 0, "alt": 10}], "ValueError", ["lat"]),
             _e("valider_waypoint", [{"nom": "A", "lat": 0, "lon": 181, "alt": 10}], "ValueError", ["lon"]),
             _e("valider_waypoint", [{"lat": 0, "lon": 0, "alt": 10}], "KeyError", ["nom"])],
        solution=('LIMITES = {"lat": (-90, 90), "lon": (-180, 180), "alt": (0, 120)}\n\n\ndef valider_waypoint(wp):\n'
                  '    for cle in ("nom", "lat", "lon", "alt"):\n        if cle not in wp:\n            raise KeyError(cle)\n'
                  '    if not isinstance(wp["nom"], str):\n        raise TypeError("nom doit être un texte")\n'
                  '    for cle in LIMITES:\n        if not isinstance(wp[cle], (int, float)):\n            raise TypeError(f"{cle} doit être un nombre")\n'
                  '    if wp["nom"] == "":\n        raise ValueError("nom ne doit pas être vide")\n'
                  '    for cle, (bas, haut) in LIMITES.items():\n        if not bas <= wp[cle] <= haut:\n'
                  '            raise ValueError(f"{cle}={wp[cle]} hors de [{bas}, {haut}]")\n    return True\n'),
        pourquoi=(
            "<p>Choisir le <b>bon type d'exception</b> a un sens : <code>KeyError</code> (donnée absente), <code>TypeError</code> (mauvais type), "
            "<code>ValueError</code> (bon type, valeur inacceptable). L'appelant peut ainsi réagir différemment à chaque cas avec plusieurs <code>except</code>.</p>"
            "<p>Vérifier <b>les types avant les valeurs</b> évite qu'une comparaison comme <code>\"haut\" &lt;= 120</code> plante avec une erreur obscure. "
            "Le dictionnaire <code>LIMITES</code> rassemble les règles métier au même endroit : changer le plafond de 120 à 100 se fait en un seul chiffre.</p>"
            "<p>Rappel sécurité : ces limites sont celles d'un <b>exercice</b>. Les limites réelles d'un vol dépendent de la réglementation et se valident hors de ce cours.</p>"
        ),
    ),
    dict(
        id="D5", module="m4", titre="Analyser une ligne de télémétrie", type="fonction", contraintes=[],
        fonctions=["parse_ligne_telemetrie(ligne)"],
        cahier=(
            "<p>Une ligne de télémétrie simulée ressemble à <code>alt=120.5;bat=87;mode=AUTO</code> : des couples "
            "<code>cle=valeur</code> séparés par des points-virgules.</p>"
            "<p>Écris <code>parse_ligne_telemetrie(ligne)</code> qui <b>renvoie un dictionnaire</b> :</p>"
            "<ul><li>chaque valeur est convertie en <code>int</code> si c'est possible (<code>87</code>, <code>-3</code>), sinon en <code>float</code> (<code>120.5</code>, <code>1e3</code>), sinon elle reste un texte ;</li>"
            "<li>une ligne vide donne un dictionnaire vide <code>{}</code> ;</li>"
            "<li>si une clé apparaît deux fois, la dernière valeur gagne ;</li>"
            "<li>un morceau qui ne contient pas de <code>=</code> (<code>\"bat=87;oops;alt=3\"</code>) lève <code>ValueError</code> avec un message qui contient le morceau fautif (<code>oops</code>).</li></ul>"
            "<p>Exemple : <code>parse_ligne_telemetrie(\"alt=120.5;bat=87\")</code> → <code>{\"alt\": 120.5, \"bat\": 87}</code>.</p>"
        ),
        indices=[
            "Découpe en deux temps : d'abord la ligne en morceaux, puis chaque morceau en clé et valeur. Et la conversion « int, sinon float, sinon texte » mérite sa propre petite fonction.",
            "<code>ligne.split(\";\")</code> puis <code>morceau.split(\"=\", 1)</code>. Pour la conversion : <code>try: return int(texte)</code> / <code>except ValueError: pass</code>, puis la même chose avec <code>float</code>, sinon <code>return texte</code>. Attention : <code>\"\".split(\";\")</code> donne <code>[\"\"]</code>, pas une liste vide.",
            "Trame : <code>def convertir_valeur(texte):</code> (3 essais) ; <code>def parse_ligne_telemetrie(ligne):</code> → <code>if ligne == \"\": return {}</code> → <code>for morceau in ligne.split(\";\"):</code> → <code>if \"=\" not in morceau: raise ValueError(...)</code> → <code>cle, valeur = morceau.split(\"=\", 1)</code> → <code>resultat[cle] = convertir_valeur(valeur)</code>.",
        ],
        cas=[_f("parse_ligne_telemetrie", ["alt=120.5;bat=87"], {"alt": 120.5, "bat": 87}),
             _f("parse_ligne_telemetrie", ["mode=AUTO"], {"mode": "AUTO"}), _f("parse_ligne_telemetrie", [""], {}),
             _f("parse_ligne_telemetrie", ["a=1;a=2"], {"a": 2}),
             _e("parse_ligne_telemetrie", ["bat=87;oops;alt=3"], "ValueError", ["oops"]),
             _f("parse_ligne_telemetrie", ["t=-3"], {"t": -3}), _f("parse_ligne_telemetrie", ["v=1e3"], {"v": 1000.0}),
             _f("parse_ligne_telemetrie", ["mode=AUTO;bat=87;alt=0.5"], {"mode": "AUTO", "bat": 87, "alt": 0.5}),
             _f("parse_ligne_telemetrie", ["note=a=b"], {"note": "a=b"})],
        solution=('def convertir_valeur(texte):\n    try:\n        return int(texte)\n    except ValueError:\n        pass\n    try:\n'
                  '        return float(texte)\n    except ValueError:\n        return texte\n\n\ndef parse_ligne_telemetrie(ligne):\n'
                  '    resultat = {}\n    if ligne == "":\n        return resultat\n    for morceau in ligne.split(";"):\n'
                  '        if "=" not in morceau:\n            raise ValueError(f"morceau invalide : \'{morceau}\'")\n'
                  '        cle, valeur = morceau.split("=", 1)\n        resultat[cle] = convertir_valeur(valeur)\n    return resultat\n'),
        pourquoi=(
            "<p>Deux petites fonctions valent mieux qu'une grosse : <code>convertir_valeur</code> ne fait <b>qu'une chose</b> (et se teste seule), "
            "<code>parse_ligne_telemetrie</code> ne s'occupe que du découpage. Chacune tient en quelques lignes et se comprend sans l'autre.</p>"
            "<p>L'ordre <b>int puis float</b> compte : <code>float(\"87\")</code> réussit aussi, et on obtiendrait <code>87.0</code> au lieu de <code>87</code>. "
            "<code>split(\"=\", 1)</code> garde les « = » de la valeur (<code>note=a=b</code>). Et on traite la ligne vide à part, car <code>\"\".split(\";\")</code> renvoie <code>[\"\"]</code> : un morceau vide sans <code>=</code>.</p>"
        ),
    ),
]
