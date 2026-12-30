package com.flightbot.tuteur

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.BackHandler
import androidx.activity.compose.setContent
import androidx.compose.foundation.isSystemInDarkTheme
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.material3.TopAppBar
import androidx.compose.material3.darkColorScheme
import androidx.compose.material3.lightColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContent {
            val scheme = if (isSystemInDarkTheme()) darkColorScheme() else lightColorScheme()
            MaterialTheme(colorScheme = scheme) {
                Racine()
            }
        }
    }
}

sealed class Ecran {
    data object Accueil : Ecran()
    data class VueCours(val id: String) : Ecran()
    data class VueExo(val coursId: String, val exoId: String) : Ecran()
    data class VueDefi(val coursId: String, val defiId: String) : Ecran()
    data class VueLecon(val coursId: String, val cle: String) : Ecran()
    data object ModeEmploi : Ecran()
    data object Bac : Ecran()
}

class Nav(val ouvrir: (Ecran) -> Unit, val retour: () -> Unit)

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun Racine() {
    val ctx = LocalContext.current
    val etat = remember { Etat(ctx) }
    var pile by remember { mutableStateOf<List<Ecran>>(listOf(Ecran.Accueil)) }
    val nav = remember {
        Nav(
            ouvrir = { e -> pile = pile + e },
            retour = { if (pile.size > 1) pile = pile.dropLast(1) },
        )
    }

    LaunchedEffect(Unit) { etat.charger() }
    BackHandler(enabled = pile.size > 1) { nav.retour() }

    val ecran = pile.last()
    val titre = when (ecran) {
        is Ecran.Accueil -> "FlightBot Tuteur"
        is Ecran.VueCours -> etat.cours(ecran.id)?.let { "M${it.numero} · ${it.titre}" } ?: "Module"
        is Ecran.VueExo -> ecran.exoId
        is Ecran.VueDefi -> "Défi ${ecran.defiId}"
        is Ecran.VueLecon -> etat.cours(ecran.coursId)?.let { "M${it.numero} · cours" } ?: "Cours"
        is Ecran.ModeEmploi -> "Mode d'emploi"
        is Ecran.Bac -> "Bac à sable"
    }

    Scaffold(
        topBar = {
            TopAppBar(
                title = { Text(titre) },
                navigationIcon = {
                    if (pile.size > 1) {
                        TextButton(onClick = { nav.retour() }) { Text("←") }
                    }
                },
            )
        },
    ) { marges ->
        Box(Modifier.padding(marges).fillMaxSize()) {
            val erreur = etat.erreur
            if (erreur != null) {
                Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                    Text("Python n'a pas pu démarrer ou le contenu est illisible :", style = MaterialTheme.typography.titleMedium)
                    Text(erreur)
                    Text("Voir la section « Dépannage » du README du projet.")
                }
            } else if (!etat.pret) {
                Column(Modifier.fillMaxSize(), verticalArrangement = Arrangement.Center, horizontalAlignment = Alignment.CenterHorizontally) {
                    CircularProgressIndicator()
                    Text("Démarrage de Python…", Modifier.padding(top = 12.dp))
                }
            } else {
                when (ecran) {
                    is Ecran.Accueil -> EcranAccueil(etat, nav)
                    is Ecran.VueCours -> EcranCours(etat, ecran.id, nav)
                    is Ecran.VueExo -> EcranExo(etat, ecran.coursId, ecran.exoId, nav)
                    is Ecran.VueDefi -> EcranDefi(etat, ecran.coursId, ecran.defiId, nav)
                    is Ecran.VueLecon -> EcranLecon(etat, ecran.coursId, ecran.cle, nav)
                    is Ecran.ModeEmploi -> PageHtml(pageModeEmploi(estSombre()), Modifier.fillMaxSize())
                    is Ecran.Bac -> EcranBac()
                }
            }
        }
    }
}
