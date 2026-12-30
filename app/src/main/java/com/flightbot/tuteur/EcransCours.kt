package com.flightbot.tuteur

import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Button
import androidx.compose.material3.Card
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.LinearProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.Tab
import androidx.compose.material3.TabRow
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import kotlinx.coroutines.launch

fun symbole(statut: String): String = when (statut) {
    "OK" -> "✅"
    "ECHEC" -> "❌"
    "ABSENT" -> "❓"
    else -> "⬜"
}

@Composable
fun EcranAccueil(etat: Etat, nav: Nav) {
    @Suppress("UNUSED_VARIABLE")
    val rafraichir = etat.progression.version.intValue
    val prochain = etat.prochain()
    var bilan by remember { mutableStateOf(false) }

    LazyColumn(
        Modifier.fillMaxSize(),
        contentPadding = PaddingValues(16.dp),
        verticalArrangement = Arrangement.spacedBy(12.dp),
    ) {
        item {
            Column {
                Text("Python pour FlightBot", style = MaterialTheme.typography.headlineSmall)
                Text("Ton tuteur de poche : cours, exercices et correction automatique, sans internet.")
            }
        }
        item { CarteSeance(etat, nav, prochain) }
        items(etat.cours) { c -> CarteCours(etat, c, nav) }
        item {
            Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                OutlinedButton(onClick = { nav.ouvrir(Ecran.Bac) }) { Text("Bac à sable") }
                OutlinedButton(onClick = { nav.ouvrir(Ecran.ModeEmploi) }) { Text("Mode d'emploi") }
                OutlinedButton(onClick = { bilan = true }) { Text("Bilan") }
            }
        }
        item {
            Text(
                "Sécurité : cette appli ne pilote aucun drone ni aucun matériel. Les exercices sont des simulations " +
                    "de calcul et de logique. Toute expérience réelle viendra plus tard, après simulation, tests à blanc " +
                    "et arrêt d'urgence prévus.",
                style = MaterialTheme.typography.bodySmall,
            )
        }
    }

    if (bilan) {
        val acquis = etat.progression.acquisSeance()
        val revoir = etat.progression.aRevoirSeance()
        AlertDialog(
            onDismissRequest = { bilan = false },
            confirmButton = { TextButton(onClick = { bilan = false }) { Text("Fermer") } },
            title = { Text("Bilan de séance") },
            text = {
                Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                    Text("Acquis : " + if (acquis.isEmpty()) "rien de nouveau validé pour l'instant." else acquis.joinToString(", ") { it.uppercase() })
                    Text("À revoir : " + if (revoir.isEmpty()) "rien." else revoir.joinToString(", ") { it.uppercase() })
                    Text(
                        "Prochain petit objectif : " +
                            (prochain?.let { "M${it.first.numero} · ${it.second.id} — ${it.second.titre}" } ?: "tous les exercices disponibles sont validés."),
                    )
                }
            },
        )
    }
}

@Composable
fun CarteSeance(etat: Etat, nav: Nav, prochain: Pair<Cours, Exercice>?) {
    Card(Modifier.fillMaxWidth()) {
        Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
            Text("Séance du jour", style = MaterialTheme.typography.titleMedium)
            if (prochain == null) {
                Text("Tous les exercices obligatoires des modules disponibles sont validés. Passe le test de sortie du dernier module, tente les défis, puis demande le module suivant.")
                return@Column
            }
            val c = prochain.first
            val e = prochain.second
            val chapTitre = etat.manifestes[c.id]?.chapitres?.get(e.chap) ?: ""
            Text("Objectif — Module M${c.numero} (${c.titre}), chapitre ${e.chap} : $chapTitre")
            Text("Explication — lis le chapitre ${e.chap}, avec ses exemples.")
            OutlinedButton(onClick = { nav.ouvrir(Ecran.VueLecon(c.id, e.chap)) }) { Text("Lire le chapitre ${e.chap}") }
            Text("À toi de jouer — ${e.id} · ${e.titre}")
            Button(onClick = { nav.ouvrir(Ecran.VueExo(c.id, e.id)) }) { Text("Ouvrir l'exercice") }
            Text("Vérification — dans l'exercice : Lancer, puis Vérifier.", style = MaterialTheme.typography.bodySmall)
        }
    }
}

@Composable
fun CarteCours(etat: Etat, c: Cours, nav: Nav) {
    val mf = etat.manifestes[c.id]
    val exos = mf?.exercices ?: emptyList()
    val oblig = exos.count { !it.bonus }
    val bon = exos.count { it.bonus }
    val okOblig = etat.progression.nbValides(c.id, exos, false)
    val okBonus = etat.progression.nbValides(c.id, exos, true)
    Card(onClick = { nav.ouvrir(Ecran.VueCours(c.id)) }, modifier = Modifier.fillMaxWidth()) {
        Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
            Text("M${c.numero} · ${c.titre}", style = MaterialTheme.typography.titleMedium)
            Text(c.sousTitre, style = MaterialTheme.typography.bodySmall)
            LinearProgressIndicator(progress = { if (oblig == 0) 0f else okOblig.toFloat() / oblig }, modifier = Modifier.fillMaxWidth())
            val defis = etat.defis[c.id] ?: emptyList()
            Text(
                "$okOblig/$oblig exercices · $okBonus/$bon bonus · ${etat.progression.nbDefisValides(defis)}/${defis.size} défis" +
                    if (okOblig == oblig && oblig > 0) "  ✅ à valider par le test de sortie" else "",
            )
        }
    }
}

@Composable
fun EcranCours(etat: Etat, coursId: String, nav: Nav) {
    val c = etat.cours(coursId) ?: return
    var onglet by remember { mutableIntStateOf(0) }
    Column(Modifier.fillMaxSize()) {
        TabRow(selectedTabIndex = onglet) {
            listOf("Cours", "Exercices", "Défis").forEachIndexed { i, t ->
                Tab(selected = onglet == i, onClick = { onglet = i }, text = { Text(t) })
            }
        }
        when (onglet) {
            0 -> ListeLecons(etat, c, nav)
            1 -> ListeExercices(etat, c, nav)
            else -> ListeDefis(etat, c, nav)
        }
    }
}

@Composable
private fun ListeLecons(etat: Etat, c: Cours, nav: Nav) {
    val lecons = remember(c.id) { etat.lecons(c.id) }
    LazyColumn(Modifier.fillMaxSize(), contentPadding = PaddingValues(16.dp), verticalArrangement = Arrangement.spacedBy(4.dp)) {
        item {
            Column(Modifier.padding(bottom = 8.dp)) {
                Text(c.sousTitre)
                Text(
                    "Tout le cours est ici, dans l'appli. Lis chaque chapitre dans l'ordre ; les boutons « Ouvrir l'exercice » t'envoient directement dans l'éditeur.",
                    Modifier.padding(top = 6.dp),
                    style = MaterialTheme.typography.bodySmall,
                )
            }
        }
        items(lecons, key = { it.cle }) { l ->
            Row(
                Modifier.fillMaxWidth().clickable { nav.ouvrir(Ecran.VueLecon(c.id, l.cle)) }.padding(vertical = 12.dp),
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.spacedBy(10.dp),
            ) {
                Text("📖")
                Text(l.titre, Modifier.weight(1f))
            }
            HorizontalDivider()
        }
    }
}

@Composable
private fun ListeExercices(etat: Etat, c: Cours, nav: Nav) {
    val mf = etat.manifestes[c.id] ?: return
    val ctx = LocalContext.current
    val portee = rememberCoroutineScope()
    var occupe by remember { mutableStateOf(false) }
    var resume by remember { mutableStateOf<String?>(null) }
    @Suppress("UNUSED_VARIABLE")
    val rafraichir = etat.progression.version.intValue

    LazyColumn(
        Modifier.fillMaxSize(),
        contentPadding = PaddingValues(16.dp),
        verticalArrangement = Arrangement.spacedBy(8.dp),
    ) {
        item {
            Column {
                Text("Exercices guidés : un squelette avec des blancs ___ à remplir.")
                OutlinedButton(
                    enabled = !occupe,
                    modifier = Modifier.padding(top = 8.dp),
                    onClick = {
                        portee.launch {
                            occupe = true
                            resume = null
                            try {
                                val verdicts = Moteur.verifier(ctx, c, etat.dossier(c), emptyList())
                                for (v in verdicts) etat.progression.enregistrer(c.id, v.id, v.statut)
                                val ok = verdicts.count { !mf.exercices.first { e -> e.id == it.id }.bonus && it.statut == "OK" }
                                resume = "$ok/${mf.exercices.count { !it.bonus }} exercices obligatoires réussis."
                            } catch (e: Exception) {
                                resume = "Erreur : ${e.message}"
                            }
                            occupe = false
                        }
                    },
                ) { Text("Tout vérifier") }
                if (occupe) {
                    Row(Modifier.padding(top = 8.dp), verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                        CircularProgressIndicator(Modifier.padding(4.dp))
                        Text("Vérification en cours (quelques secondes)…")
                    }
                }
                resume?.let { Text(it, Modifier.padding(top = 8.dp), style = MaterialTheme.typography.titleSmall) }
                Text(
                    "Porte de sortie : tous les exercices obligatoires en ✅, au moins 20/25 au « Test de sortie » (onglet Cours), puis « Ton bilan » rempli.",
                    Modifier.padding(top = 8.dp),
                    style = MaterialTheme.typography.bodySmall,
                )
            }
        }
        for ((lettre, titreChap) in mf.chapitres) {
            val exos = mf.exercices.filter { it.chap == lettre }
            if (exos.isEmpty()) continue
            item(key = "chap-$lettre") {
                Column {
                    HorizontalDivider(Modifier.padding(vertical = 4.dp))
                    Text("Chapitre $lettre · $titreChap", style = MaterialTheme.typography.titleSmall)
                }
            }
            items(exos, key = { it.id }) { e ->
                val s = etat.progression.statut(c.id, e.id)
                Row(
                    Modifier.fillMaxWidth().clickable { nav.ouvrir(Ecran.VueExo(c.id, e.id)) }.padding(vertical = 8.dp),
                    verticalAlignment = Alignment.CenterVertically,
                    horizontalArrangement = Arrangement.spacedBy(10.dp),
                ) {
                    Text(symbole(s))
                    Text("${e.id} · ${e.titre}" + if (e.bonus) "  (bonus)" else "", Modifier.weight(1f))
                }
            }
        }
    }
}

@Composable
private fun ListeDefis(etat: Etat, c: Cours, nav: Nav) {
    val defis = etat.defis[c.id] ?: emptyList()
    val ctx = LocalContext.current
    val portee = rememberCoroutineScope()
    var occupe by remember { mutableStateOf(false) }
    @Suppress("UNUSED_VARIABLE")
    val rafraichir = etat.progression.version.intValue
    LazyColumn(Modifier.fillMaxSize(), contentPadding = PaddingValues(16.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
        item {
            Column(Modifier.padding(bottom = 8.dp)) {
                Text("Défis « cahier des charges » : on te dit seulement ce que le code doit faire. Tu écris TOUT le code, sans squelette.")
                Text(
                    "Facultatifs, mais c'est ici que tu vérifies que tu sais écrire seul. Un défi est validé quand tous ses cas de test passent.",
                    Modifier.padding(top = 6.dp),
                    style = MaterialTheme.typography.bodySmall,
                )
                OutlinedButton(
                    enabled = !occupe,
                    modifier = Modifier.padding(top = 8.dp),
                    onClick = {
                        portee.launch {
                            occupe = true
                            try {
                                for (d in defis) {
                                    if (!etat.fichierDefi(c, d).exists()) continue
                                    val v = Moteur.defiVerifier(ctx, d, etat.dossierDefis(c)) ?: continue
                                    // un défi jamais commencé ne doit pas apparaître comme un échec
                                    if (v.statut != "PAS ENCORE" && v.statut != "ABSENT") etat.progression.enregistrer(c.id, d.id, v.statut)
                                }
                            } catch (e: Exception) {
                            }
                            occupe = false
                        }
                    },
                ) { Text("Tout vérifier") }
                if (occupe) Text("Vérification en cours…", Modifier.padding(top = 6.dp))
            }
        }
        items(defis, key = { it.id }) { d ->
            val s = etat.progression.statut(c.id, d.id)
            Row(
                Modifier.fillMaxWidth().clickable { nav.ouvrir(Ecran.VueDefi(c.id, d.id)) }.padding(vertical = 10.dp),
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.spacedBy(10.dp),
            ) {
                Text(symbole(s))
                Column(Modifier.weight(1f)) {
                    Text("${d.id} · ${d.titre}")
                    Text(if (d.type == "fonction") "tu écris une ou plusieurs fonctions" else "tu écris un programme complet", style = MaterialTheme.typography.bodySmall)
                }
            }
            HorizontalDivider()
        }
    }
}
