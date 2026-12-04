package app.sosmy.feed

import org.json.JSONObject
import kotlin.math.roundToInt

/** What the browser shown over the pages may do, apart from the WebView so that it can be tested. */
object Browsing {
    /** Where on the screen the browser is shown, in pixels from the top left corner of the pages. */
    data class Place(val left: Int, val top: Int, val width: Int, val height: Int)

    /** Whether the browser opens an address: web pages only, and never the app's own pages. */
    fun opensInside(scheme: String?, host: String?): Boolean =
        (scheme == "https" || scheme == "http") && !Pages.isOwn(scheme, host)

    /** Where the browser is shown, from the place the pages give in CSS pixels; null hides it, as
     * for a place that is none or not one. */
    fun place(box: JSONObject?, density: Float): Place? {
        if (box == null) return null
        fun length(name: String, least: Double): Double? =
            (box.opt(name) as? Number)?.toDouble()?.takeIf { it.isFinite() && it >= least }
        val x = length("x", 0.0) ?: return null
        val y = length("y", 0.0) ?: return null
        val width = length("width", 1.0) ?: return null
        val height = length("height", 1.0) ?: return null
        fun scaled(value: Double) = (value * density).roundToInt()
        return Place(scaled(x), scaled(y), scaled(width), scaled(height))
    }
}
