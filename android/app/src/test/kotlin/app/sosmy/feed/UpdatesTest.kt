package app.sosmy.feed

import org.json.JSONArray
import org.json.JSONObject
import org.junit.Assert.assertArrayEquals
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertThrows
import org.junit.Assert.assertTrue
import org.junit.Test
import java.io.ByteArrayInputStream
import java.io.ByteArrayOutputStream
import java.io.IOException

class UpdatesTest {
    private val data = ByteArray(100_000) { it.toByte() }
    private val sha = java.security.MessageDigest.getInstance("SHA-256").digest(data).joinToString("") { "%02x".format(it) }

    private fun asset(vararg changed: Pair<String, Any>) = JSONObject()
        .put("name", "SOS-My-Feed-0.9.0.apk")
        .put("state", "uploaded")
        .put("digest", "sha256:$sha")
        .put("size", data.size)
        .put("browser_download_url", "https://github.com/sosmyapp/sos-my-feed/releases/download/v0.9.0/SOS-My-Feed-0.9.0.apk")
        .apply { changed.forEach { (key, value) -> put(key, value) } }

    private fun release(asset: JSONObject = asset(), vararg changed: Pair<String, Any>) = JSONObject()
        .put("tag_name", "v0.9.0")
        .put("draft", false)
        .put("prerelease", false)
        .put("html_url", "https://github.com/sosmyapp/sos-my-feed/releases/tag/v0.9.0")
        .put("assets", JSONArray().put(JSONObject().put("name", "SOS.My.Feed-0.9.0-arm64.dmg")).put(asset))
        .apply { changed.forEach { (key, value) -> put(key, value) } }
        .toString()

    @Test
    fun aNewerReleaseIsOffered() {
        val update = Updates.find(release(), "0.8.1")!!
        assertEquals("0.9.0", update.version)
        assertEquals(sha, update.sha256)
        assertEquals(data.size.toLong(), update.size)
        assertEquals("https://github.com/sosmyapp/sos-my-feed/releases/tag/v0.9.0", update.notes)
    }

    @Test
    fun theSameOrAnOlderReleaseIsNot() {
        assertNull(Updates.find(release(), "0.9.0"))
        assertNull(Updates.find(release(), "0.10.0"))
    }

    @Test
    fun aDraftOrAPrereleaseIsNot() {
        assertNull(Updates.find(release(changed = arrayOf("draft" to true)), "0.8.1"))
        assertNull(Updates.find(release(changed = arrayOf("prerelease" to true)), "0.8.1"))
        assertNull(Updates.find(release(changed = arrayOf("tag_name" to "nightly")), "0.8.1"))
    }

    @Test
    fun aReleaseWhoseAppCannotBeCheckedIsNot() {
        for (wrong in listOf(
            asset("name" to "SOS-My-Feed-0.9.0.exe"),
            asset("state" to "starter"),
            asset("digest" to JSONObject.NULL),
            asset("digest" to "sha256:abc"),
            asset("size" to 0),
            asset("browser_download_url" to "https://example.org/SOS-My-Feed-0.9.0.apk"),
            asset("browser_download_url" to "https://github.com/someone/else/releases/download/v0.9.0/a.apk"),
        )) assertNull(wrong.toString(), Updates.find(release(wrong), "0.8.1"))
    }

    @Test
    fun aLinkElsewhereIsReplacedByTheReleases() {
        val update = Updates.find(release(changed = arrayOf("html_url" to "https://example.org/")), "0.8.1")!!
        assertEquals("https://github.com/sosmyapp/sos-my-feed/releases/latest", update.notes)
    }

    private fun copy(bytes: ByteArray, cancelled: () -> Boolean = { false }, progress: (Int) -> Unit = {}): ByteArray {
        val out = ByteArrayOutputStream()
        Updates.copy(ByteArrayInputStream(bytes), out, Updates.find(release(), "0.8.1")!!, cancelled, progress)
        return out.toByteArray()
    }

    @Test
    fun aDownloadIsCopiedAndItsProgressTold() {
        val told = mutableListOf<Int>()
        assertArrayEquals(data, copy(data) { told.add(it) })
        assertEquals(100, told.last())
        assertEquals(told.distinct().sorted(), told)
    }

    @Test
    fun aDownloadThatIsNotTheReleasedFileIsRefused() {
        val changed = data.clone().also { it[5] = 99 }
        assertThrows(IOException::class.java) { copy(changed) }
        assertThrows(IOException::class.java) { copy(data.copyOf(500)) }
        assertThrows(IOException::class.java) { copy(data + 1) }
    }

    @Test
    fun aDownloadCanBeCancelled() {
        assertThrows(Updates.Cancelled::class.java) { copy(data, cancelled = { true }) }
    }

    @Test
    fun laterVersionsAreNewer() {
        assertTrue(Updates.isNewer("0.10.0", "0.9.9"))
        assertTrue(Updates.isNewer("1.0.0", "0.9.9"))
        assertFalse(Updates.isNewer("0.9", "0.8.0"))
        assertFalse(Updates.isNewer("0.9.0-beta", "0.8.0"))
    }
}
