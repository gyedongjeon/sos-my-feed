package app.sosmy.feed

import org.json.JSONException
import org.json.JSONObject
import java.io.IOException
import java.io.InputStream
import java.io.OutputStream
import java.security.MessageDigest

/** A newer version of the app, and its file, checked by the SHA-256 that GitHub reports for it. */
class Update(val version: String, val notes: String, val url: String, val sha256: String, val size: Long)

/** Which release is an update, and whether a download is its file; as `desktop/src/update.ts` does for the Mac. */
object Updates {
    private const val REPOSITORY = "sosmyapp/sos-my-feed"
    const val LATEST = "https://api.github.com/repos/$REPOSITORY/releases/latest"

    // Downloads and links are accepted only from this project's releases.
    private const val PAGES = "https://github.com/$REPOSITORY/releases/"
    private const val DOWNLOADS = "${PAGES}download/"

    class Cancelled : IOException("The download was cancelled.")

    private fun parse(version: String): List<Int>? =
        if (Regex("\\d{1,6}(\\.\\d{1,6}){2}").matches(version)) version.split('.').map { it.toInt() } else null

    /** Whether `candidate` is a later x.y.z version than `current`. */
    fun isNewer(candidate: String, current: String): Boolean {
        val a = parse(candidate) ?: return false
        val b = parse(current) ?: return false
        val differs = a.indices.firstOrNull { a[it] != b[it] } ?: return false
        return a[differs] > b[differs]
    }

    /** The update that GitHub's reply about the latest release offers; null until the release has the app's file. */
    fun find(reply: String, current: String): Update? {
        val release = try {
            JSONObject(reply)
        } catch (e: JSONException) {
            throw IOException("GitHub's reply could not be read", e)
        }
        // Absent is refused as true is.
        if (release.optBoolean("draft", true) || release.optBoolean("prerelease", true)) return null
        val tag = release.optString("tag_name")
        val version = tag.removePrefix("v")
        if (!tag.startsWith("v") || !isNewer(version, current)) return null
        val notes = release.optString("html_url").takeIf { it.startsWith(PAGES) } ?: "${PAGES}latest"
        val assets = release.optJSONArray("assets") ?: return null
        for (i in 0 until assets.length()) {
            val asset = assets.optJSONObject(i) ?: continue
            if (!asset.optString("name").endsWith(".apk") || asset.optString("state") != "uploaded") continue
            val url = asset.optString("browser_download_url")
            val sha256 = Regex("sha256:([0-9a-f]{64})").matchEntire(asset.optString("digest"))?.groupValues?.get(1)
            val size = asset.optLong("size")
            if (!url.startsWith(DOWNLOADS) || sha256 == null || size <= 0) continue
            return Update(version, notes, url, sha256, size)
        }
        return null
    }

    /** Copies a download, telling its progress in percent; fails unless it is the file of the update. */
    fun copy(from: InputStream, to: OutputStream, update: Update, cancelled: () -> Boolean, progress: (Int) -> Unit) {
        val hash = MessageDigest.getInstance("SHA-256")
        val buffer = ByteArray(64 * 1024)
        var received = 0L
        var told = -1
        while (true) {
            if (cancelled()) throw Cancelled()
            val count = from.read(buffer)
            if (count < 0) break
            received += count
            if (received > update.size) throw IOException("The download is larger than the release's file.")
            hash.update(buffer, 0, count)
            to.write(buffer, 0, count)
            val percent = (received * 100 / update.size).toInt()
            if (percent != told) progress(percent)
            told = percent
        }
        val sha256 = hash.digest().joinToString("") { "%02x".format(it) }
        if (sha256 != update.sha256) throw IOException("The download does not match its checksum.")
    }
}
