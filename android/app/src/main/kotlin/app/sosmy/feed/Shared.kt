package app.sosmy.feed

import java.net.URLEncoder

/** A text shared with the app from another, such as a browser's "Share": the page it links to is
 * kept in the library and opened, as the pages do for `/library?save=`. */
object Shared {
    private val ADDRESS = Regex("""\bhttps?://[^\s<>"]+""", RegexOption.IGNORE_CASE)

    /** The path of the pages that keeps the page at the first web address of a text; null when
     * the text holds none. */
    fun path(text: String?): String? {
        val address = ADDRESS.find(text ?: return null)?.value?.trimEnd('.', ',', ';', ':', '!', '?', ')', ']', '}', '\'', '"')
            ?: return null
        return "/library?save=${URLEncoder.encode(address, "UTF-8")}"
    }
}
