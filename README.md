# FlightBot Tuteur — appli Android (Kotlin + Jetpack Compose + Chaquopy)

Ton tuteur Python de poche, **hors ligne** : le cours complet (explications, exemples, questions et corrigés, **affichés directement dans l'appli**), les énoncés, les indices à 3 niveaux,
les corrigés, un éditeur de code, et la **correction automatique** (les mêmes `verif_*.py` que sur ton ordinateur,
exécutés par Python **dans** l'appli).

Contenu inclus : modules M1, M2, M3, M4 (cours + 10 exercices guidés + bonus + 5 défis chacun). Aucune permission Android, pas d'internet.

## Ce que l'appli fait
- **Accueil** : « Séance du jour » au format Objectif / Explication / À toi de jouer / Vérification, la progression par module, un bilan de séance (acquis / à revoir / prochain objectif), un bac à sable Python et un mode d'emploi.
- **Module** : trois onglets. *Cours* : avant de commencer, chapitres, test de sortie, aide-mémoire, glossaire, bilan, tout en lecture dans l'appli (les boutons « Ouvrir l'exercice » mènent à l'éditeur). *Exercices* : exercices guidés (squelette avec blancs `___`) avec ✅ ❌ ⬜ et « Tout vérifier ». *Défis* : 5 défis « cahier des charges » : on te dit seulement ce que le code doit faire, **tu écris tout le code** (programme complet ou fonctions).
- **Exercice** : onglet *Énoncé* (indices niveau 1/2/3, corrigé en dernier recours), onglet *Code* (éditeur + touches `( ) [ ] { } " : _ ⇥`, sauvegarde automatique, ▶ Lancer, ✔ Vérifier, ↺ squelette), onglet *Résultat*. Un champ « Entrée de test » alimente `input()` quand tu appuies sur ▶ Lancer. Les défis ont le même écran, mais leur fichier de départ ne contient que des commentaires ; le vérificateur te montre le cas qui échoue, l'attendu et l'obtenu.
- Tes fichiers sont dans la mémoire privée de l'appli (`files/cours/mX_exercices/`). **Désinstaller l'appli les efface.**

## Prérequis (sur Kali)
1. **Android Studio** (version stable récente) : télécharge l'archive Linux sur developer.android.com/studio, décompresse-la (par exemple dans `~/android-studio`), lance `~/android-studio/bin/studio.sh`. Il embarque son propre JDK 17+ et installe le SDK Android pour toi.
2. **Python 3 sur le PC, version 3.8 à 3.13** (Chaquopy s'en sert pour *construire* l'appli). Vérifie : `python3 --version`. Si ta version par défaut est 3.14, voir « Dépannage ».
3. **Internet pendant le premier build** (Gradle, bibliothèques, Chaquopy). Ensuite tout marche hors ligne.
4. Un téléphone Android 7.0+ (API 24) en 64 bits (arm64), avec le *débogage USB* activé, ou un émulateur.

## Compiler
1. Android Studio → **Open** → choisis le dossier `FlightBotTuteur` (celui qui contient `settings.gradle.kts`).
2. Si Android Studio propose de « mettre à jour le plugin Android Gradle (AGP) » : **refuse** (versions épinglées : AGP 8.9.1, Gradle 8.11.1, Kotlin 2.0.21, Chaquopy 16.1.0).
3. Attends la fin de la synchronisation Gradle (plusieurs minutes la première fois). Accepte l'installation des composants SDK manquants (SDK Platform 35).
4. **Pour obtenir l'APK** : menu *Build → Build Bundle(s) / APK(s) → Build APK(s)*. Le fichier est dans `app/build/outputs/apk/debug/app-debug.apk`.
5. **Installer sur ton téléphone** : branche-le en USB, puis `adb install -r app/build/outputs/apk/debug/app-debug.apk` (ou bouton ▶ *Run* dans Android Studio). Sans câble : copie l'APK sur le téléphone et ouvre-le (autorise « sources inconnues »).

## Dépannage
| Symptôme | Cause probable | Remède |
|---|---|---|
| Gradle : « Python … not found » / « couldn't find a compatible Python » | pas de Python 3.8–3.13 reconnu | installe-en un (`sudo apt install python3.12` ou via `pyenv`/`uv`), puis dans `local.properties` ajoute `buildPython=/chemin/vers/python3.12` |
| Ton `python3` est 3.14 | trop récent pour Chaquopy 16.1 | même remède : `buildPython=` pointe vers un 3.12 ou 3.13 |
| « SDK location not found » | `local.properties` sans `sdk.dir` | Android Studio le crée à l'ouverture ; sinon `sdk.dir=/home/toi/Android/Sdk` |
| « Unsupported class file major version » | mauvais JDK | *Settings → Build Tools → Gradle → Gradle JDK* : choisis le JDK embarqué (jbr-17 ou plus) |
| Écran rouge « Python n'a pas pu démarrer » | erreur dans le contenu ou Python | note le texte affiché et envoie-le moi |
| Appli non installable : « incompatible » | téléphone 32 bits | dans `app/build.gradle.kts`, ajoute `"armeabi-v7a"` à `abiFilters` |
| Sync échoue sur un plugin | versions de plugins refusées par ton Android Studio | envoie-moi le message : je réajuste les versions |

## Comment ça marche (pour comprendre, pas pour retenir)
- `app/src/main/java/com/flightbot/tuteur/` : l'interface Kotlin (Compose). `Etat.kt` = données, pont Python, progression.
- `app/src/main/python/tuteur/` : la partie Python. `api.py` expose des fonctions à Kotlin ; `verificateurs/` contient tes `verif_*.py` **inchangés** (sauf `verif_livre1.py` : voir plus bas) ; `execution.py` remplace `subprocess.run`.
- **Pourquoi `execution.py` ?** Sur ordinateur, `verif_*.py` lance ton code dans un *autre* processus `python3`. Sur Android il n'y a qu'un seul interpréteur, dans l'appli. `execution.py` exécute donc ton script dans un fil du même processus, capture ce qu'il affiche, impose un délai de 10 s (boucle infinie) et remet tout en état après (modules importés, dossier courant…).
- `app/src/main/assets/` : `lecons/*.json` (le cours en HTML), `exos/*.json` (énoncés, indices, corrigés des exercices guidés), `modules.json`. Les défis sont dans `app/src/main/python/tuteur/defis_data.py` (énoncés, cas de test, solutions de référence) et vérifiés par `defis.py`.

## Limites honnêtes
- Un programme qui appelle `os._exit()` ferme l'appli. Une boucle infinie est arrêtée au bout de 10 s ; `time.sleep(100)` n'est interrompu qu'à la fin de l'attente.
- Ton code tourne avec les droits de l'appli (aucune permission, donc il ne peut pas toucher le reste du téléphone, mais il n'y a pas de « bac isolé » pour autant).
- La partie Python a été testée sur PC (mêmes verdicts que les vérificateurs lancés normalement sur 190 cas). **Le code Kotlin / Android n'a pas pu être compilé ni lancé là où je l'ai écrit** : il a été relu et vérifié pour la syntaxe, mais une erreur de compilation reste possible à la première ouverture. Si Android Studio affiche des erreurs rouges, copie-les-moi telles quelles.
- Le cours du module M1 a été reconstruit à partir de son PDF : si tu vois une mise en page bizarre dans un tableau ou un cadre, dis-moi lequel.
- Les défis sont validés sur des cas de test précis (dont des cas limites) : un programme juste mais qui affiche un texte différent est refusé. C'est voulu, la consigne indique toujours le format exact.
- Pas de module M5 et suivants pour l'instant : chaque nouveau module sera livré avec les fichiers à ajouter (vérificateur, leçons JSON, exercices JSON, défis, ligne dans `modules.json`).

## Notes de version
- `verif_livre1.py` corrigé : l'exercice 1 affichait « pas encore » si tu gardais le commentaire d'en-tête du squelette (il contient `___`). Les lignes de commentaire sont maintenant ignorées. Mets aussi cette version à jour sur ton ordinateur (fichier envoyé séparément).

- **Version 2** : plus aucun PDF ni lecteur PDF. Le cours, les exercices, les indices et les corrigés sont affichés dans l'appli. Ajout de 20 défis (5 par module) où tu écris tout le code toi-même.
