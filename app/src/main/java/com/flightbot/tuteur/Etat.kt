package com.flightbot.tuteur

import android.content.Context
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue
import com.chaquo.python.PyObject
import com.chaquo.python.Python
import com.chaquo.python.android.AndroidPlatform
import kotlinx.coroutines.asCoroutineDispatcher
import kotlinx.coroutines.withContext
import org.json.JSONObject
import java.io.File
import java.util.concurrent.Executors

// ------------------------------------------------------------------------------------------ données du cours

/** Un module du cours. `verif` = le vérificateur Python de ses exercices guidés. */
data class Cours(
    val id: String,
    val numero: Int,
    val titre: String,
    val sousTitre: String,
    val verif: String,
    val dossier: String,
)

/** Une page de cours affichée dans l'appli (un chapitre, le test de sortie, l'aide-mémoire...). */
data class Lecon(val cle: String, val titre: String, val html: String)

/** Un défi « cahier des charges » : un énoncé précis, et c'est TOI qui écris tout le code. */
data class Defi(
    val coursId: String,
    val id: String,
    val titre: String,
    val fichier: String,
    val type: String,
    val enonce: String,
    val indices: List<String>,
    val corrige: String,
)

data class Exercice(val id: String, val fichier: String, val chap: String, val titre: String, val bonus: Boolean)

data class Manifeste(val chapitres: Map<String, String>, val exercices: List<Exercice>)

/** Énoncé, indices et corrigé d'un exercice guidé. */
data class Carte(
    val titre: String,
    val enonce: String,
    val indices: List<String>,
    val corrige: String?,
)

object Contenu {
    fun lire(ctx: Context, chemin: String): String =
        ctx.assets.open(chemin).bufferedReader(Charsets.UTF_8).use { it.readText() }

    fun cours(ctx: Context): List<Cours> {
        val tableau = JSONObject(lire(ctx, "modules.json")).getJSONArray("modules")
        val liste = ArrayList<Cours>()
        for (i in 0 until tableau.length()) {
            val o = tableau.getJSONObject(i)
            liste.add(
                Cours(
                    id = o.getString("id"),
                    numero = o.getInt("numero"),
                    titre = o.getString("titre"),
                    sousTitre = o.getString("sous_titre"),
                    verif = o.getString("verif"),
                    dossier = o.getString("dossier"),
                )
            )
        }
        return liste
    }

    /** Les pages de cours d'un module, dans l'ordre : avant de commencer, chapitres A.., puis test de sortie, aide-mémoire... */
    fun lecons(ctx: Context, id: String): List<Lecon> {
        val j = JSONObject(lire(ctx, "lecons/$id.json"))
        val res = ArrayList<Lecon>()
        res.add(Lecon("depart", "Avant de commencer", j.getString("depart")))
        val ch = j.getJSONArray("chapitres")
        for (i in 0 until ch.length()) {
            val o = ch.getJSONObject(i)
            val cle = o.getString("id")
            val sous = o.optString("sous_titre", "")
            val entete = "<h2>Chapitre $cle · ${o.getString("titre")}</h2>" + if (sous.isNotBlank()) "<p class='note'>$sous</p>" else ""
            res.add(Lecon(cle, "Chapitre $cle · ${o.getString("titre")}", entete + o.getString("html")))
        }
        val fin = j.getJSONArray("fin")
        for (i in 0 until fin.length()) {
            val o = fin.getJSONObject(i)
            res.add(Lecon("fin$i", o.getString("titre"), "<h2>${o.getString("titre")}</h2>" + o.getString("html")))
        }
        return res
    }

    fun cartes(ctx: Context, id: String): Map<String, Carte> {
        val racine = JSONObject(lire(ctx, "exos/$id.json"))
        val res = LinkedHashMap<String, Carte>()
        val cles = racine.keys()
        while (cles.hasNext()) {
            val k = cles.next()
            val o = racine.getJSONObject(k)
            val ind = ArrayList<String>()
            val ia = o.getJSONArray("indices")
            for (i in 0 until ia.length()) ind.add(ia.getString(i))
            res[k] = Carte(
                titre = o.getString("titre"),
                enonce = o.getString("enonce"),
                indices = ind,
                corrige = if (o.isNull("corrige")) null else o.getString("corrige"),
            )
        }
        return res
    }
}

// ------------------------------------------------------------------------------------------ pont vers Python

data class Verdict(val id: String, val statut: String, val message: String)

data class Execution(val code: Int, val sortie: String, val erreur: String, val delai: Boolean, val dureeS: Double)

/**
 * Tous les appels Python passent par UN seul fil, avec une grande pile : le code d'un exercice
 * (récursion, boucles) s'exécute ainsi toujours au même endroit, l'un après l'autre.
 */
object Moteur {
    private val executeur = Executors.newSingleThreadExecutor { r ->
        Thread(null, r, "python-tuteur", 64L * 1024L * 1024L).also { it.isDaemon = true }
    }
    private val dispatcher = executeur.asCoroutineDispatcher()

    private fun api(ctx: Context): PyObject {
        if (!Python.isStarted()) {
            Python.start(AndroidPlatform(ctx.applicationContext))
        }
        return Python.getInstance().getModule("tuteur.api")
    }

    suspend fun manifeste(ctx: Context, c: Cours): Manifeste = withContext(dispatcher) {
        val j = JSONObject(api(ctx).callAttr("manifeste", c.verif).toString())
        val chap = LinkedHashMap<String, String>()
        val ca = j.getJSONArray("chapitres")
        for (i in 0 until ca.length()) {
            val p = ca.getJSONArray(i)
            chap[p.getString(0)] = p.getString(1)
        }
        val exos = ArrayList<Exercice>()
        val ea = j.getJSONArray("exercices")
        for (i in 0 until ea.length()) {
            val o = ea.getJSONObject(i)
            exos.add(Exercice(o.getString("id"), o.getString("fichier"), o.getString("chap"), o.getString("titre"), o.getBoolean("bonus")))
        }
        Manifeste(chap, exos)
    }

    /** Crée les squelettes qui manquent (n'écrase jamais tes réponses). */
    suspend fun initialiser(ctx: Context, c: Cours, dossier: File) {
        withContext(dispatcher) {
            api(ctx).callAttr("initialiser", c.verif, dossier.absolutePath)
        }
    }

    suspend fun squelette(ctx: Context, c: Cours, fichier: String): String = withContext(dispatcher) {
        api(ctx).callAttr("squelette", c.verif, fichier).toString()
    }

    suspend fun verifier(ctx: Context, c: Cours, dossier: File, ids: List<String>): List<Verdict> = withContext(dispatcher) {
        val j = JSONObject(api(ctx).callAttr("verifier", c.verif, dossier.absolutePath, ids.joinToString(",")).toString())
        val ra = j.getJSONArray("resultats")
        val liste = ArrayList<Verdict>()
        for (i in 0 until ra.length()) {
            val o = ra.getJSONObject(i)
            liste.add(Verdict(o.getString("id"), o.getString("statut"), o.getString("message")))
        }
        liste
    }

    // --- défis « cahier des charges » -------------------------------------------------------------------------

    suspend fun defis(ctx: Context): List<Defi> = withContext(dispatcher) {
        val j = JSONObject(api(ctx).callAttr("defis_manifeste", "").toString())
        val da = j.getJSONArray("defis")
        val liste = ArrayList<Defi>()
        for (i in 0 until da.length()) {
            val o = da.getJSONObject(i)
            val ind = ArrayList<String>()
            val ia = o.getJSONArray("indices")
            for (k in 0 until ia.length()) ind.add(ia.getString(k))
            liste.add(
                Defi(
                    coursId = o.getString("module"), id = o.getString("id"), titre = o.getString("titre"),
                    fichier = o.getString("fichier"), type = o.getString("type"), enonce = o.getString("enonce"),
                    indices = ind, corrige = o.getString("corrige"),
                ),
            )
        }
        liste
    }

    suspend fun defisInitialiser(ctx: Context, module: String, dossier: File) {
        withContext(dispatcher) { api(ctx).callAttr("defis_initialiser", module, dossier.absolutePath) }
    }

    suspend fun defiSquelette(ctx: Context, d: Defi): String = withContext(dispatcher) {
        api(ctx).callAttr("defis_squelette", d.coursId, d.id).toString()
    }

    suspend fun defiVerifier(ctx: Context, d: Defi, dossier: File): Verdict? = withContext(dispatcher) {
        val j = JSONObject(api(ctx).callAttr("defis_verifier", d.coursId, dossier.absolutePath, d.id).toString())
        val ra = j.getJSONArray("resultats")
        if (ra.length() == 0) {
            null
        } else {
            val o = ra.getJSONObject(0)
            Verdict(o.getString("id"), o.getString("statut"), o.getString("message"))
        }
    }

    private fun lireExecution(texte: String): Execution {
        val o = JSONObject(texte)
        return Execution(o.getInt("code"), o.getString("sortie"), o.getString("erreur"), o.getBoolean("delai"), o.getDouble("duree_s"))
    }

    suspend fun lancer(ctx: Context, chemin: File, delaiS: Int = 10, entree: String = ""): Execution = withContext(dispatcher) {
        lireExecution(api(ctx).callAttr("lancer", chemin.absolutePath, delaiS, entree).toString())
    }

    suspend fun lancerCode(ctx: Context, source: String, delaiS: Int = 10): Execution = withContext(dispatcher) {
        lireExecution(api(ctx).callAttr("lancer_code", source, delaiS).toString())
    }
}

// ------------------------------------------------------------------------------------------ progression

/** Ce que tu as validé, gardé sur le téléphone (SharedPreferences). Aucune donnée n'est envoyée nulle part. */
class Progression(ctx: Context) {
    private val prefs = ctx.getSharedPreferences("progression", Context.MODE_PRIVATE)

    /** Change à chaque enregistrement : lire cette valeur dans un écran le fait se rafraîchir. */
    val version = mutableIntStateOf(0)

    init {
        val maintenant = System.currentTimeMillis()
        val derniere = prefs.getLong("derniere_activite", 0L)
        if (maintenant - derniere > DEUX_HEURES) {
            // nouvelle séance : on mémorise ce qui était déjà validé, pour pouvoir dire ce que tu as acquis ensuite
            prefs.edit()
                .putLong("seance_debut", maintenant)
                .putStringSet("seance_base", validesMaintenant())
                .apply()
        }
        prefs.edit().putLong("derniere_activite", maintenant).apply()
    }

    private fun validesMaintenant(): Set<String> =
        prefs.all.filter { (k, v) -> !k.endsWith(".t") && v == "OK" && k.contains('.') }.keys.toSet()

    fun statut(cours: String, id: String): String = prefs.getString("$cours.$id", "NEUF") ?: "NEUF"

    fun enregistrer(cours: String, id: String, statut: String) {
        val maintenant = System.currentTimeMillis()
        prefs.edit()
            .putString("$cours.$id", statut)
            .putLong("$cours.$id.t", maintenant)
            .putLong("derniere_activite", maintenant)
            .apply()
        version.intValue = version.intValue + 1
    }

    fun nbValides(cours: String, exos: List<Exercice>, bonus: Boolean): Int =
        exos.count { it.bonus == bonus && statut(cours, it.id) == "OK" }

    fun nbDefisValides(defis: List<Defi>): Int = defis.count { statut(it.coursId, it.id) == "OK" }

    /** Bilan de la séance : acquis (devenus OK depuis le début), à revoir (échecs de la séance). */
    fun acquisSeance(): List<String> {
        val base = prefs.getStringSet("seance_base", emptySet()) ?: emptySet()
        return (validesMaintenant() - base).sorted()
    }

    fun aRevoirSeance(): List<String> {
        val debut = prefs.getLong("seance_debut", 0L)
        return prefs.all.keys
            .filter { !it.endsWith(".t") && it.contains('.') && prefs.getString(it, "") == "ECHEC" && prefs.getLong("$it.t", 0L) >= debut }
            .sorted()
    }

    companion object {
        private const val DEUX_HEURES = 2L * 60L * 60L * 1000L
    }
}

// ------------------------------------------------------------------------------------------ état de l'appli

class Etat(val ctx: Context) {
    val progression = Progression(ctx)
    var pret by mutableStateOf(false)
    var erreur by mutableStateOf<String?>(null)
    var cours by mutableStateOf<List<Cours>>(emptyList())
    var manifestes by mutableStateOf<Map<String, Manifeste>>(emptyMap())
    var cartes by mutableStateOf<Map<String, Map<String, Carte>>>(emptyMap())
    var defis by mutableStateOf<Map<String, List<Defi>>>(emptyMap())
    private val cacheLecons = HashMap<String, List<Lecon>>()

    suspend fun charger() {
        try {
            val liste = Contenu.cours(ctx)
            val mf = HashMap<String, Manifeste>()
            val ct = HashMap<String, Map<String, Carte>>()
            val tousDefis = Moteur.defis(ctx)
            for (c in liste) {
                mf[c.id] = Moteur.manifeste(ctx, c)
                ct[c.id] = Contenu.cartes(ctx, c.id)
                Moteur.initialiser(ctx, c, dossier(c))
                Moteur.defisInitialiser(ctx, c.id, dossierDefis(c))
            }
            cours = liste
            manifestes = mf
            cartes = ct
            defis = tousDefis.groupBy { it.coursId }
            pret = true
        } catch (e: Throwable) {
            erreur = e.message ?: e.toString()
        }
    }

    fun dossier(c: Cours): File = File(ctx.filesDir, "cours/${c.dossier}")

    fun fichier(c: Cours, e: Exercice): File = File(dossier(c), e.fichier)

    /** Les fichiers des défis vivent dans un dossier à part : ils ne se mélangent pas aux exercices guidés. */
    fun dossierDefis(c: Cours): File = File(ctx.filesDir, "cours/${c.id}_defis")

    fun fichierDefi(c: Cours, d: Defi): File = File(dossierDefis(c), d.fichier)

    fun lecons(coursId: String): List<Lecon> = cacheLecons.getOrPut(coursId) { Contenu.lecons(ctx, coursId) }

    fun cours(id: String): Cours? = cours.firstOrNull { it.id == id }

    /** Prochain exercice obligatoire pas encore validé, dans l'ordre des modules. */
    fun prochain(): Pair<Cours, Exercice>? {
        for (c in cours) {
            val m = manifestes[c.id] ?: continue
            val e = m.exercices.firstOrNull { !it.bonus && progression.statut(c.id, it.id) != "OK" }
            if (e != null) return Pair(c, e)
        }
        return null
    }
}
