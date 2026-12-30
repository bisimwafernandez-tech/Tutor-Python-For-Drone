package com.flightbot.tuteur

import android.content.Context
import androidx.compose.foundation.background
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.defaultMinSize
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.imePadding
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.BasicTextField
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Button
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Tab
import androidx.compose.material3.TabRow
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.rememberUpdatedState
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.SolidColor
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.TextRange
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.input.TextFieldValue
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch
import java.io.File

/** Touches utiles que le clavier du téléphone cache : (étiquette, texte inséré, nombre de caractères dont on recule le curseur). */
private val SYMBOLES = listOf(
    Triple("⇥", "    ", 0),
    Triple("( )", "()", 1),
    Triple("[ ]", "[]", 1),
    Triple("{ }", "{}", 1),
    Triple("\" \"", "\"\"", 1),
    Triple("' '", "''", 1),
    Triple(":", ":", 0),
    Triple("=", "=", 0),
    Triple("_", "_", 0),
    Triple("#", "#", 0),
    Triple("!=", "!=", 0),
    Triple("f\"", "f\"\"", 1),
)

private fun insere(tv: TextFieldValue, ajout: String, recul: Int): TextFieldValue {
    val debut = tv.selection.min
    val fin = tv.selection.max
    val nouveau = tv.text.replaceRange(debut, fin, ajout)
    return TextFieldValue(nouveau, TextRange(debut + ajout.length - recul))
}

/**
 * Ce qui distingue un exercice guidé d'un défi pour l'écran de travail (énoncé / code / résultat).
 * Les deux partagent le même éditeur, le même ▶ Lancer et le même affichage des résultats.
 */
class Travail(
    val coursId: String,
    val id: String,
    val nomFichier: String,
    val fichier: File,
    val defi: Boolean,
    val page: (Boolean) -> String,
    val verifier: suspend (Context) -> Verdict?,
    val squelette: suspend (Context) -> String,
    val suivant: () -> Ecran?,
)

@Composable
fun EcranExo(etat: Etat, coursId: String, exoId: String, nav: Nav) {
    val c = etat.cours(coursId) ?: return
    val mf = etat.manifestes[c.id] ?: return
    val exo = mf.exercices.firstOrNull { it.id == exoId } ?: return
    val carte = etat.cartes[c.id]?.get(exo.id)
    val travail = Travail(
        coursId = c.id,
        id = exo.id,
        nomFichier = exo.fichier,
        fichier = etat.fichier(c, exo),
        defi = false,
        page = { sombre -> pageExercice(carte, exo, sombre) },
        verifier = { ctx -> Moteur.verifier(ctx, c, etat.dossier(c), listOf(exo.id)).firstOrNull() },
        squelette = { ctx -> Moteur.squelette(ctx, c, exo.fichier) },
        suivant = {
            mf.exercices.dropWhile { it.id != exo.id }.drop(1)
                .firstOrNull { etat.progression.statut(c.id, it.id) != "OK" }?.let { Ecran.VueExo(c.id, it.id) }
        },
    )
    EcranTravail(etat, travail, nav)
}

@Composable
fun EcranDefi(etat: Etat, coursId: String, defiId: String, nav: Nav) {
    val c = etat.cours(coursId) ?: return
    val liste = etat.defis[c.id] ?: return
    val defi = liste.firstOrNull { it.id == defiId } ?: return
    val travail = Travail(
        coursId = c.id,
        id = defi.id,
        nomFichier = defi.fichier,
        fichier = etat.fichierDefi(c, defi),
        defi = true,
        page = { sombre -> pageDefi(defi, sombre) },
        verifier = { ctx -> Moteur.defiVerifier(ctx, defi, etat.dossierDefis(c)) },
        squelette = { ctx -> Moteur.defiSquelette(ctx, defi) },
        suivant = {
            liste.dropWhile { it.id != defi.id }.drop(1)
                .firstOrNull { etat.progression.statut(c.id, it.id) != "OK" }?.let { Ecran.VueDefi(c.id, it.id) }
        },
    )
    EcranTravail(etat, travail, nav)
}

/** Une page de cours (chapitre, test de sortie, aide-mémoire...). Les boutons « Ouvrir l'exercice » mènent à l'éditeur. */
@Composable
fun EcranLecon(etat: Etat, coursId: String, cle: String, nav: Nav) {
    val lecons = remember(coursId) { etat.lecons(coursId) }
    val lecon = lecons.firstOrNull { it.cle == cle } ?: return
    val sombre = estSombre()
    PageHtml(pageLecon(lecon, sombre), Modifier.fillMaxSize()) { url ->
        // liens internes : app://exo/E3, app://defi/D2, app://lecon/B
        val morceaux = url.removePrefix("app://").split("/")
        if (morceaux.size == 2) {
            when (morceaux[0]) {
                "exo" -> nav.ouvrir(Ecran.VueExo(coursId, morceaux[1]))
                "defi" -> nav.ouvrir(Ecran.VueDefi(coursId, morceaux[1]))
                "lecon" -> nav.ouvrir(Ecran.VueLecon(coursId, morceaux[1]))
            }
        }
    }
}

@Composable
fun EcranTravail(etat: Etat, t: Travail, nav: Nav) {
    val ctx = LocalContext.current
    val portee = rememberCoroutineScope()
    val fichier: File = t.fichier

    var onglet by remember { mutableIntStateOf(0) }
    var texte by remember(t.id) { mutableStateOf(TextFieldValue(if (fichier.exists()) fichier.readText() else "")) }
    val texteActuel by rememberUpdatedState(texte.text)
    var verdict by remember(t.id) { mutableStateOf<Verdict?>(null) }
    var execution by remember(t.id) { mutableStateOf<Execution?>(null) }
    var occupe by remember { mutableStateOf(false) }
    var confirmer by remember { mutableStateOf(false) }
    var entree by remember(t.id) { mutableStateOf("") }

    // sauvegarde automatique (0,6 s après la dernière frappe, et à la sortie de l'écran)
    LaunchedEffect(texte.text) {
        delay(600)
        fichier.writeText(texte.text)
    }
    DisposableEffect(t.id) { onDispose { fichier.writeText(texteActuel) } }

    fun lancer() {
        portee.launch {
            occupe = true
            fichier.writeText(texte.text)
            execution = try {
                Moteur.lancer(ctx, fichier, entree = if (entree.isEmpty() || entree.endsWith("\n")) entree else entree + "\n")
            } catch (e: Exception) {
                Execution(1, "", "Erreur interne : ${e.message}", false, 0.0)
            }
            occupe = false
            onglet = 2
        }
    }

    fun verifier() {
        portee.launch {
            occupe = true
            fichier.writeText(texte.text)
            val v = try {
                t.verifier(ctx)
            } catch (e: Exception) {
                Verdict(t.id, "ECHEC", "Erreur interne : ${e.message}")
            }
            verdict = v
            if (v != null) etat.progression.enregistrer(t.coursId, v.id, v.statut)
            occupe = false
            onglet = 2
        }
    }

    Column(Modifier.fillMaxSize()) {
        TabRow(selectedTabIndex = onglet) {
            listOf("Énoncé", "Code", "Résultat").forEachIndexed { i, titre ->
                Tab(selected = onglet == i, onClick = { onglet = i }, text = { Text(titre) })
            }
        }
        when (onglet) {
            0 -> PageHtml(t.page(estSombre()), Modifier.fillMaxSize())
            1 -> Column(Modifier.fillMaxSize().imePadding()) {
                Row(Modifier.fillMaxWidth().horizontalScroll(rememberScrollState()).padding(4.dp), horizontalArrangement = Arrangement.spacedBy(4.dp)) {
                    for ((etiquette, ajout, recul) in SYMBOLES) {
                        OutlinedButton(onClick = { texte = insere(texte, ajout, recul) }, contentPadding = PaddingValues(horizontal = 12.dp)) { Text(etiquette) }
                    }
                }
                Box(Modifier.weight(1f).fillMaxWidth().verticalScroll(rememberScrollState()).padding(8.dp)) {
                    BasicTextField(
                        value = texte,
                        onValueChange = { texte = it },
                        textStyle = TextStyle(fontFamily = FontFamily.Monospace, fontSize = 14.sp, color = MaterialTheme.colorScheme.onSurface),
                        cursorBrush = SolidColor(MaterialTheme.colorScheme.primary),
                        modifier = Modifier.fillMaxWidth().defaultMinSize(minHeight = 300.dp),
                    )
                }
                OutlinedTextField(
                    value = entree,
                    onValueChange = { entree = it },
                    label = { Text("Entrée de test pour ▶ Lancer (une ligne par input())") },
                    textStyle = TextStyle(fontFamily = FontFamily.Monospace, fontSize = 13.sp),
                    minLines = 1,
                    maxLines = 4,
                    modifier = Modifier.fillMaxWidth().padding(horizontal = 8.dp),
                )
                Row(Modifier.fillMaxWidth().padding(8.dp), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    OutlinedButton(enabled = !occupe, onClick = { lancer() }) { Text("▶ Lancer") }
                    Button(enabled = !occupe, onClick = { verifier() }) { Text("✔ Vérifier") }
                    TextButton(enabled = !occupe, onClick = { confirmer = true }) { Text(if (t.defi) "↺ Page vide" else "↺ Squelette") }
                }
            }
            else -> ResultatExo(etat, t, verdict, execution, occupe, nav)
        }
    }

    if (confirmer) {
        AlertDialog(
            onDismissRequest = { confirmer = false },
            title = { Text(if (t.defi) "Repartir d'une page vide ?" else "Remettre le squelette ?") },
            text = { Text("Ton code actuel sera remplacé par le fichier de départ. Une copie est gardée dans ${t.nomFichier}.bak.") },
            confirmButton = {
                TextButton(onClick = {
                    confirmer = false
                    portee.launch {
                        File(fichier.path + ".bak").writeText(texte.text)
                        val neuf = t.squelette(ctx)
                        texte = TextFieldValue(neuf)
                        fichier.writeText(neuf)
                        verdict = null
                        execution = null
                    }
                }) { Text("Remettre") }
            },
            dismissButton = { TextButton(onClick = { confirmer = false }) { Text("Annuler") } },
        )
    }
}

@Composable
private fun ResultatExo(
    etat: Etat,
    t: Travail,
    verdict: Verdict?,
    execution: Execution?,
    occupe: Boolean,
    nav: Nav,
) {
    val vert = Color(0xFF2E7D32)
    val rouge = Color(0xFFC62828)
    val orange = Color(0xFFEF6C00)
    Column(
        Modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(12.dp),
        verticalArrangement = Arrangement.spacedBy(10.dp),
    ) {
        if (occupe) {
            Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                CircularProgressIndicator()
                Text("Python travaille…")
            }
        }
        if (verdict == null) {
            Text("Pas encore de vérification. Onglet Code : écris ta réponse, prédis le résultat, puis Vérifier.")
        } else {
            val couleur = when (verdict.statut) {
                "OK" -> vert
                "ECHEC" -> rouge
                else -> orange
            }
            val titre = when (verdict.statut) {
                "OK" -> "✅ Réussi"
                "ECHEC" -> "❌ Pas encore juste"
                "ABSENT" -> "❓ Fichier introuvable"
                else -> if (t.defi) "⬜ Pas encore de code" else "⬜ Il reste des blancs ___ à remplir"
            }
            Column(
                Modifier.fillMaxWidth().clip(RoundedCornerShape(8.dp)).background(couleur.copy(alpha = 0.15f)).padding(12.dp),
                verticalArrangement = Arrangement.spacedBy(6.dp),
            ) {
                Text(titre, style = MaterialTheme.typography.titleMedium, color = couleur)
                if (verdict.message.isNotBlank()) {
                    Text(verdict.message, fontFamily = FontFamily.Monospace, fontSize = 13.sp)
                }
                if (verdict.statut == "ECHEC") {
                    Text("Que faire : lis le message (il dit ce qui est attendu et ce qui a été reçu), relance ton fichier avec ▶ Lancer, corrige UNE chose, puis revérifie. Après plusieurs essais seulement, ouvre l'indice niveau 1 dans l'onglet Énoncé.", style = MaterialTheme.typography.bodySmall)
                }
                if (verdict.statut == "OK") {
                    Text("Bien. Explique à voix haute pourquoi ça marche, puis passe à la suite.", style = MaterialTheme.typography.bodySmall)
                }
            }
            if (verdict.statut == "OK") {
                val suivant = t.suivant()
                if (suivant != null) {
                    Button(onClick = { nav.retour(); nav.ouvrir(suivant) }) { Text(if (t.defi) "Défi suivant" else "Exercice suivant") }
                }
            }
        }
        if (execution != null) {
            Text("Dernier lancement (code ${execution.code}, ${execution.dureeS} s)", style = MaterialTheme.typography.titleSmall)
            if (execution.delai) {
                Text("Le programme a été arrêté : plus de 10 secondes (boucle infinie ?).", color = orange)
            }
            if (execution.sortie.isNotEmpty()) {
                Text("Sortie :", style = MaterialTheme.typography.labelMedium)
                Text(execution.sortie, fontFamily = FontFamily.Monospace, fontSize = 13.sp)
            }
            if (execution.erreur.isNotEmpty()) {
                Text("Erreur (lis la DERNIÈRE ligne en premier) :", style = MaterialTheme.typography.labelMedium, color = rouge)
                Text(execution.erreur, fontFamily = FontFamily.Monospace, fontSize = 12.sp, color = rouge)
            }
            if (execution.sortie.isEmpty() && execution.erreur.isEmpty() && !execution.delai) {
                Text("Le programme n'a rien affiché (normal pour un module qui ne contient que des fonctions).")
            }
        }
    }
}

@Composable
fun EcranBac() {
    val ctx = LocalContext.current
    val portee = rememberCoroutineScope()
    var texte by remember { mutableStateOf(TextFieldValue("print(2 + 3)\n")) }
    var execution by remember { mutableStateOf<Execution?>(null) }
    var occupe by remember { mutableStateOf(false) }
    Column(Modifier.fillMaxSize().imePadding().padding(12.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
        Text("Teste un petit bout de Python. Rien ici ne touche à un drone ni à du matériel.", style = MaterialTheme.typography.bodySmall)
        Row(Modifier.fillMaxWidth().horizontalScroll(rememberScrollState()), horizontalArrangement = Arrangement.spacedBy(4.dp)) {
            for ((etiquette, ajout, recul) in SYMBOLES) {
                OutlinedButton(onClick = { texte = insere(texte, ajout, recul) }, contentPadding = PaddingValues(horizontal = 12.dp)) { Text(etiquette) }
            }
        }
        Box(Modifier.weight(1f).fillMaxWidth().verticalScroll(rememberScrollState())) {
            BasicTextField(
                value = texte,
                onValueChange = { texte = it },
                textStyle = TextStyle(fontFamily = FontFamily.Monospace, fontSize = 14.sp, color = MaterialTheme.colorScheme.onSurface),
                cursorBrush = SolidColor(MaterialTheme.colorScheme.primary),
                modifier = Modifier.fillMaxWidth().defaultMinSize(minHeight = 200.dp),
            )
        }
        Button(
            enabled = !occupe,
            onClick = {
                portee.launch {
                    occupe = true
                    execution = try {
                        Moteur.lancerCode(ctx, texte.text)
                    } catch (e: Exception) {
                        Execution(1, "", "Erreur interne : ${e.message}", false, 0.0)
                    }
                    occupe = false
                }
            },
        ) { Text("▶ Lancer") }
        val ex = execution
        Column(Modifier.weight(1f).fillMaxWidth().verticalScroll(rememberScrollState())) {
            if (occupe) Text("Python travaille…")
            if (ex != null) {
                if (ex.delai) Text("Arrêté : plus de 10 secondes.", color = Color(0xFFEF6C00))
                Text(ex.sortie, fontFamily = FontFamily.Monospace, fontSize = 13.sp)
                if (ex.erreur.isNotEmpty()) Text(ex.erreur, fontFamily = FontFamily.Monospace, fontSize = 12.sp, color = Color(0xFFC62828))
            }
        }
    }
}
