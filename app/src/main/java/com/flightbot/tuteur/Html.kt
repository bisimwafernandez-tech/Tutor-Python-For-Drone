package com.flightbot.tuteur

import android.webkit.WebResourceRequest
import android.webkit.WebView
import android.webkit.WebViewClient
import androidx.compose.foundation.isSystemInDarkTheme
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.viewinterop.AndroidView

private fun css(sombre: Boolean): String {
    val fond = if (sombre) "#121316" else "#ffffff"
    val texte = if (sombre) "#e6e6e6" else "#1b1b1b"
    val code = if (sombre) "#1f2430" else "#f1f3f6"
    val trait = if (sombre) "#3a3f4b" else "#d0d5dd"
    val accent = if (sombre) "#8ab4f8" else "#0b57d0"
    return """
    body{font-family:sans-serif;font-size:16px;line-height:1.45;margin:14px;background:$fond;color:$texte;}
    h2{font-size:20px;margin:6px 0 10px 0;} h3{font-size:17px;margin:16px 0 6px 0;}
    code{font-family:monospace;font-size:14px;background:$code;padding:1px 4px;border-radius:4px;}
    pre{font-family:monospace;font-size:13px;background:$code;padding:10px;border-radius:8px;overflow-x:auto;white-space:pre-wrap;word-break:break-word;}
    pre.txt{font-size:13px;}
    .codewrap{margin:8px 0;} .codelabel{font-size:12px;opacity:.7;margin-bottom:2px;}
    .box{border-left:4px solid $accent;padding:6px 10px;margin:10px 0;background:$code;border-radius:4px;}
    .boxtitle{font-weight:bold;margin-bottom:4px;} .warn{font-weight:normal;opacity:.8;font-size:14px;}
    table{border-collapse:collapse;width:100%;font-size:14px;} td,th{border:1px solid $trait;padding:4px 6px;text-align:left;}
    details{border:1px solid $trait;border-radius:8px;padding:6px 10px;margin:8px 0;}
    summary{font-weight:bold;cursor:pointer;color:$accent;}
    details.danger summary{color:#c62828;}
    .niv{margin:6px 0;} .cor{margin:6px 0;} .q{margin:8px 0;}
    p.note{font-size:14px;opacity:.85;}
    .sortie{font-family:monospace;font-size:13px;background:$code;border-left:4px solid #2e7d32;padding:8px 10px;margin:8px 0;border-radius:4px;white-space:pre-wrap;word-break:break-word;}
    .sortie .lab,.ex .lab{display:block;font-family:sans-serif;font-size:12px;opacity:.75;margin-bottom:3px;}
    .ex{border:1px solid $trait;border-radius:8px;padding:6px 10px;margin:8px 0;} .ex pre{margin:4px 0 8px 0;}
    .box.objectif{border-left-color:#2e7d32;} .box.piege{border-left-color:#c62828;} .box.savoir{border-left-color:#6a1b9a;}
    .box.pourquoi{border-left-color:#ef6c00;} .box.jouer,.box.verif{border-left-color:#0b57d0;} .box.indices{border-left-color:#757575;}
    .exobox{border:2px solid $accent;border-radius:10px;padding:8px 12px;margin:14px 0;}
    .exotitre{font-weight:bold;margin-bottom:4px;}
    a.btn{display:inline-block;margin-top:6px;padding:8px 14px;border-radius:20px;background:$accent;color:$fond;text-decoration:none;font-weight:bold;}
    .q .qh{font-weight:bold;margin-bottom:4px;} .q .qh .n{color:$accent;}
    details.corrige{margin:6px 0 12px 0;} details.corrige .cor{margin-top:6px;}
    .fill{background:#fff59d;color:#1b1b1b;padding:0 3px;border-radius:3px;}
    td pre,td code{white-space:pre-wrap;word-break:break-word;}
    img{max-width:100%;}
    """.trimIndent()
}

private fun echappe(s: String): String = s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

/** La page « énoncé » d'un exercice : énoncé, indices à ouvrir un par un, corrigé en tout dernier recours. */
fun pageExercice(carte: Carte?, exo: Exercice, sombre: Boolean): String {
    val sb = StringBuilder()
    sb.append("<html><head><meta name='viewport' content='width=device-width, initial-scale=1'><style>")
    sb.append(css(sombre)).append("</style></head><body>")
    sb.append("<h2>").append(echappe("${exo.id} · ${exo.titre}")).append("</h2>")
    sb.append("<p class='note'>Fichier : <code>").append(echappe(exo.fichier)).append("</code> (onglet Code). ")
    sb.append("Le chapitre correspondant est dans l'onglet « Cours » du module.</p>")
    if (carte == null) {
        sb.append("<p>Pas d'énoncé enregistré pour cet exercice.</p>")
    } else {
        sb.append(carte.enonce)
        sb.append("<h3>Si tu es bloqué</h3>")
        sb.append("<p class='note'>Ouvre un indice à la fois, seulement si le précédent ne suffit pas. Fais d'abord un vrai essai.</p>")
        if (carte.indices.isEmpty()) {
            sb.append("<p class='note'>Cet exercice n'a pas d'indices : relis le chapitre correspondant du cours.</p>")
        }
        carte.indices.forEachIndexed { i, h ->
            sb.append("<details><summary>Indice niveau ").append(i + 1).append("</summary>").append(h).append("</details>")
        }
        sb.append("<details class='danger'><summary>Corrigé (dernier recours)</summary>")
        sb.append("<p class='note'>Ouvre-le seulement après les trois indices et un essai sérieux. Après l'avoir lu, ferme-le et réécris la solution de mémoire.</p>")
        sb.append(carte.corrige ?: "<p>Pas de corrigé enregistré pour cet exercice : demande de l'aide à ton tuteur.</p>")
        sb.append("</details>")
    }
    sb.append("<h3>Vérification</h3><p>Onglet <b>Code</b> : écris ta réponse, puis <b>Lancer</b> pour voir ce que fait ton programme, ")
    sb.append("puis <b>Vérifier</b>. Avant de lancer, prédis le résultat dans ta tête ou sur papier.</p>")
    sb.append("</body></html>")
    return sb.toString()
}

private fun enveloppe(corps: String, sombre: Boolean): String =
    "<html><head><meta name='viewport' content='width=device-width, initial-scale=1'><style>" + css(sombre) +
        "</style></head><body>" + corps + "</body></html>"

/** La page d'un défi : cahier des charges, exemples, indices, et corrigé expliqué en dernier recours. */
fun pageDefi(d: Defi, sombre: Boolean): String {
    val sb = StringBuilder()
    sb.append("<h2>").append(echappe("Défi ${d.id} · ${d.titre}")).append("</h2>")
    sb.append("<div class='box objectif'><div class='boxtitle'>À toi de jouer</div>")
    sb.append("<p>Ici, <b>aucun code n'est fourni</b> : tu lis le cahier des charges et tu écris tout toi-même, dans l'onglet <b>Code</b> ")
    sb.append("(fichier <code>").append(echappe(d.fichier)).append("</code>).</p></div>")
    sb.append("<h3>Cahier des charges</h3>").append(d.enonce)
    sb.append("<h3>Si tu es bloqué</h3>")
    sb.append("<p class='note'>Commence par un petit morceau qui marche, lance-le, puis continue. Ouvre un indice à la fois, seulement après un vrai essai.</p>")
    d.indices.forEachIndexed { i, h ->
        sb.append("<details><summary>Indice niveau ").append(i + 1).append("</summary>").append(h).append("</details>")
    }
    sb.append("<details class='danger'><summary>Corrigé expliqué (dernier recours)</summary>")
    sb.append("<p class='note'>Ouvre-le après les trois indices et un essai sérieux. Une fois lu, ferme-le et réécris ta solution de mémoire.</p>")
    sb.append(d.corrige).append("</details>")
    sb.append("<h3>Vérification</h3><p>Onglet <b>Code</b> : écris ta solution, <b>Lancer</b> pour la voir tourner, puis <b>Vérifier</b>. ")
    sb.append("Le vérificateur te dit quel cas échoue, ce qui était attendu et ce que ton code a produit.</p>")
    return enveloppe(sb.toString(), sombre)
}

fun pageLecon(l: Lecon, sombre: Boolean): String = enveloppe(l.html, sombre)

fun pageModeEmploi(sombre: Boolean): String = enveloppe(
    """
    <h2>Comment travailler avec cette appli</h2>
    <div class='box objectif'><div class='boxtitle'>Objectif</div>
    <p>Apprendre Python assez solidement pour devenir autonome, étape par étape, jusqu'au projet FlightBot. Tout est dans l'appli : cours, exercices, indices, corrigés et vérificateur. Rien n'a besoin d'internet.</p></div>
    <h3>La boucle de travail</h3>
    <ol>
    <li><b>Lire</b> un chapitre (onglet « Cours » du module), sans te presser. Les petites questions « Prédiction » : réponds dans ta tête <i>avant</i> d'ouvrir le corrigé.</li>
    <li><b>Prédire</b> ce que fera le code avant de le lancer.</li>
    <li><b>Écrire</b> dans l'onglet Code, <b>Lancer</b> (▶) et lire la sortie ou l'erreur.</li>
    <li><b>Vérifier</b> (✔) : le vérificateur dit ✅ ou ❌, et pourquoi.</li>
    <li>Si c'est ❌ : relis le message, corrige <i>une</i> chose, relance.</li>
    </ol>
    <h3>Quand tu es bloqué : l'échelle d'aide</h3>
    <ol>
    <li>Relire le message d'erreur (la <b>dernière</b> ligne d'abord).</li>
    <li>Indice niveau 1 : une piste. Niveau 2 : l'outil à utiliser. Niveau 3 : presque la trame.</li>
    <li>Corrigé expliqué : <b>en dernier recours</b>. Ensuite ferme-le et réécris de mémoire.</li>
    </ol>
    <h3>Exercices guidés et défis</h3>
    <p><b>Exercices guidés</b> : un squelette avec des blancs <code>___</code> à remplir, pour apprendre une notion précise.</p>
    <p><b>Défis</b> : seulement un cahier des charges. Tu écris tout le code, comme dans un vrai projet. C'est là que tu deviens autonome. Un défi est validé quand tous les cas de test passent.</p>
    <h3>Les pastilles</h3>
    <p>✅ réussi · ❌ essayé mais pas juste · ⬜ pas encore commencé.</p>
    <h3>Ta porte de sortie d'un module</h3>
    <p>Tous les exercices obligatoires en ✅, au moins 20/25 au « Test de sortie » du module (à faire sans aide, puis compare avec les réponses), et le tableau « Ton bilan » rempli honnêtement. Les défis ne sont pas obligatoires pour passer au module suivant, mais ils te montrent si tu sais vraiment écrire du code seul.</p>
    <div class='box piege'><div class='boxtitle'>Sécurité</div>
    <p>Cette appli ne pilote aucun drone ni aucun matériel. Tout est simulation de calcul et de logique. Aucun essai réel n'est nécessaire pour apprendre Python. Quand viendra le matériel, ce sera toujours : simulation d'abord, tests à blanc, environnement sécurisé et arrêt d'urgence prévu.</p></div>
    <h3>Où sont tes fichiers ?</h3>
    <p>Ton code est enregistré automatiquement dans la mémoire privée de l'appli. Le bouton « ↺ Squelette » remet le départ mais garde une copie de ton code en <code>.bak</code>. Désinstaller l'appli efface tout : fais-en une copie avant si tu y tiens.</p>
    """.trimIndent(),
    sombre,
)

@Composable
fun PageHtml(html: String, modifier: Modifier = Modifier, onLien: ((String) -> Unit)? = null) {
    val lien = androidx.compose.runtime.rememberUpdatedState(onLien)
    AndroidView(
        modifier = modifier,
        factory = { contexte ->
            WebView(contexte).apply {
                settings.javaScriptEnabled = false
                setBackgroundColor(0)
                webViewClient = object : WebViewClient() {
                    override fun shouldOverrideUrlLoading(view: WebView, request: WebResourceRequest): Boolean {
                        val url = request.url.toString()
                        if (url.startsWith("app://")) {
                            lien.value?.invoke(url)
                        }
                        return true // jamais de navigation vers internet : l'appli reste hors ligne
                    }
                }
            }
        },
        update = { vue ->
            // on ne recharge que si le contenu a changé (sinon les « details » ouverts se refermeraient)
            if (vue.tag != html) {
                vue.tag = html
                vue.loadDataWithBaseURL(null, html, "text/html", "utf-8", null)
            }
        },
    )
}

@Composable
fun estSombre(): Boolean = isSystemInDarkTheme()
