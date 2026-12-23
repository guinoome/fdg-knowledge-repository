package ph.fdg.feis.mpreviewer.data

import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import ph.fdg.feis.mpreviewer.data.pack.PackJson
import ph.fdg.feis.mpreviewer.data.pack.PackManifest
import ph.fdg.feis.mpreviewer.data.pack.PackValidator
import java.io.ByteArrayOutputStream
import java.io.IOException
import java.net.HttpURLConnection
import java.net.URL
import javax.net.ssl.HttpsURLConnection

/** Fetches bytes over HTTPS with a hard size cap. An interface so tests can fake the network. */
interface HttpFetcher {
    /** Returns null for HTTP 404. Throws IOException for any other failure. */
    suspend fun get(url: String, maxBytes: Long): ByteArray?
}

class HttpsFetcher : HttpFetcher {
    override suspend fun get(url: String, maxBytes: Long): ByteArray? = withContext(Dispatchers.IO) {
        require(url.startsWith("https://")) { "only https URLs are fetched" }
        val conn = URL(url).openConnection() as? HttpsURLConnection ?: throw IOException("not an HTTPS connection")
        try {
            conn.connectTimeout = 15_000
            conn.readTimeout = 20_000
            conn.instanceFollowRedirects = true
            conn.setRequestProperty("Accept", "application/json")
            conn.setRequestProperty("User-Agent", "MPReviewer-Android")
            val code = conn.responseCode
            if (code == HttpURLConnection.HTTP_NOT_FOUND) return@withContext null
            if (code != HttpURLConnection.HTTP_OK) throw IOException("HTTP $code")
            if (conn.url.protocol != "https") throw IOException("redirected away from HTTPS")
            val declared = conn.contentLengthLong
            if (declared > maxBytes) throw IOException("response larger than $maxBytes bytes")
            conn.inputStream.use { input ->
                val out = ByteArrayOutputStream()
                val buf = ByteArray(16 * 1024)
                var total = 0L
                val deadline = System.nanoTime() + 120_000_000_000L
                while (true) {
                    val n = input.read(buf)
                    if (n < 0) break
                    if (System.nanoTime() > deadline) throw IOException("download took longer than 2 minutes")
                    total += n
                    if (total > maxBytes) throw IOException("response larger than $maxBytes bytes")
                    out.write(buf, 0, n)
                }
                out.toByteArray()
            }
        } finally {
            conn.disconnect()
        }
    }
}

sealed interface UpdateResult {
    data class Updated(val packVersion: Int, val questionCount: Int) : UpdateResult
    data class UpToDate(val packVersion: Int) : UpdateResult
    data object NotPublished : UpdateResult
    data class Failed(val reason: String) : UpdateResult
}

fun UpdateResult.message(): String = when (this) {
    is UpdateResult.Updated -> "Questions updated to v$packVersion ($questionCount questions)."
    is UpdateResult.UpToDate -> "Questions are up to date (v$packVersion)."
    UpdateResult.NotPublished -> "No questions are published on this channel yet."
    is UpdateResult.Failed -> "Questions not updated: $reason."
}

/**
 * Looks for a newer pack at <base>/<channel>/manifest.json, downloads the pack it names,
 * checks size and SHA-256, validates it, and imports it in one transaction. Any failure
 * leaves the installed content untouched.
 */
class UpdateService(
    private val content: ContentRepository,
    private val fetcher: HttpFetcher,
    private val baseUrl: String,
    private val appVersionCode: Int,
) {
    suspend fun check(channel: String): UpdateResult {
        if (channel != "preview" && channel != "release") return UpdateResult.Failed("unknown channel")
        val manifestBytes = try {
            fetcher.get("$baseUrl/$channel/manifest.json", 64 * 1024) ?: return UpdateResult.NotPublished
        } catch (e: Exception) {
            return UpdateResult.Failed(e.message ?: "network error")
        }
        val manifest = try {
            PackJson.decodeFromString(PackManifest.serializer(), manifestBytes.toString(Charsets.UTF_8))
        } catch (e: Exception) {
            return UpdateResult.Failed("manifest unreadable")
        }
        val problems = PackValidator.validateManifest(manifest, appVersionCode)
        if (problems.isNotEmpty()) return UpdateResult.Failed(problems.first())
        if (manifest.channel != channel) return UpdateResult.Failed("manifest is for another channel")
        val current = try { content.currentRelease() } catch (e: Exception) { return UpdateResult.Failed("could not read installed content") }
        if (current != null && current.channel == channel && current.packVersion >= manifest.packVersion) {
            return UpdateResult.UpToDate(current.packVersion)
        }
        val packBytes = try {
            fetcher.get("$baseUrl/$channel/${manifest.packFile}", manifest.sizeBytes) ?: return UpdateResult.Failed("pack file missing")
        } catch (e: Exception) {
            return UpdateResult.Failed(e.message ?: "network error")
        }
        if (packBytes.size.toLong() != manifest.sizeBytes) return UpdateResult.Failed("pack size does not match the manifest")
        val result = try {
            content.importPack(packBytes, manifest.sha256, channel, origin = "update", allowChannelSwitch = true)
        } catch (e: Exception) {
            return UpdateResult.Failed("could not save the new questions: ${e.message ?: "storage error"}")
        }
        return when (val outcome = result) {
            is ImportOutcome.Imported -> UpdateResult.Updated(outcome.packVersion, outcome.questionCount)
            is ImportOutcome.AlreadyCurrent -> UpdateResult.UpToDate(outcome.packVersion)
            is ImportOutcome.Rejected -> UpdateResult.Failed(outcome.errors.first())
        }
    }
}
