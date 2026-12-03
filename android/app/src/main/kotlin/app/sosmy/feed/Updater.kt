package app.sosmy.feed

import android.content.Context
import android.content.Intent
import androidx.core.content.FileProvider
import java.io.File
import java.io.IOException
import java.io.OutputStream
import java.net.HttpURLConnection
import java.net.URL

/** Looks for a newer release, downloads it, and has Android ask the reader to install it. */
class Updater(private val context: Context) {
    val current: String = context.packageManager.getPackageInfo(context.packageName, 0).versionName ?: ""
    private val folder = context.cacheDir.resolve("update")

    @Volatile private var found: Update? = null

    // The download that is wanted; another one, or a cancel, takes its place.
    @Volatile private var wanted: Any? = null

    /** The update there is, if any. Fails when GitHub cannot be asked. */
    fun check(): Update? {
        val reply = open(Updates.LATEST) { connection -> connection.inputStream.bufferedReader().use { it.readText() } }
        found = Updates.find(reply, current)
        // A file that was installed, or that a later release replaced.
        folder.listFiles()?.filter { it.name != found?.let(::fileName) }?.forEach { it.delete() }
        return found
    }

    /** Downloads the update found and returns its file, checked. */
    fun download(progress: (Int) -> Unit): File {
        val mine = Any()
        wanted = mine
        val update = found ?: throw IOException("There is no update.")
        synchronized(this) {
            val cancelled = { wanted !== mine }
            val file = folder.resolve(fileName(update))
            if (!isWhole(file, update, cancelled)) {
                folder.mkdirs()
                val part = folder.resolve("part")
                try {
                    open(update.url) { connection ->
                        connection.inputStream.use { from ->
                            part.outputStream().use { Updates.copy(from, it, update, cancelled, progress) }
                        }
                    }
                    if (!part.renameTo(file)) throw IOException("The download could not be kept.")
                } finally {
                    part.delete()
                }
            }
            val info = context.packageManager.getPackageArchiveInfo(file.path, 0)
            if (info?.packageName != context.packageName || info.versionName != update.version) {
                file.delete()
                throw IOException("The download is not version ${update.version} of the app.")
            }
            if (cancelled()) throw Updates.Cancelled()
            return file
        }
    }

    fun cancel() {
        wanted = null
    }

    /** What opens Android's own screen to install a file; it also refuses one signed with another key. */
    fun installer(file: File): Intent =
        Intent(Intent.ACTION_VIEW)
            .setDataAndType(FileProvider.getUriForFile(context, "${context.packageName}.update", file), "application/vnd.android.package-archive")
            .addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION)

    private fun fileName(update: Update) = "SOS-My-Feed-${update.version}.apk"

    // Downloaded before, as when the reader first had to allow the app to install.
    private fun isWhole(file: File, update: Update, cancelled: () -> Boolean): Boolean {
        if (!file.isFile) return false
        try {
            val nowhere = object : OutputStream() {
                override fun write(b: Int) = Unit
                override fun write(b: ByteArray, off: Int, len: Int) = Unit
            }
            file.inputStream().use { Updates.copy(it, nowhere, update, cancelled) {} }
            return true
        } catch (e: Updates.Cancelled) {
            throw e
        } catch (_: IOException) {
            return false
        }
    }

    private fun <T> open(address: String, read: (HttpURLConnection) -> T): T {
        val connection = URL(address).openConnection() as HttpURLConnection
        connection.connectTimeout = TIMEOUT_MS
        connection.readTimeout = TIMEOUT_MS
        connection.setRequestProperty("User-Agent", "SOS-My-Feed")
        try {
            if (connection.responseCode != 200) throw IOException("HTTP ${connection.responseCode}")
            return read(connection)
        } finally {
            connection.disconnect()
        }
    }

    private companion object {
        const val TIMEOUT_MS = 20_000
    }
}
