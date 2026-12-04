package app.sosmy.feed

import android.annotation.SuppressLint
import android.content.ActivityNotFoundException
import android.content.Intent
import android.graphics.Bitmap
import android.net.Uri
import android.os.Bundle
import android.util.Log
import android.view.KeyEvent
import android.view.View
import android.view.ViewGroup.LayoutParams
import android.webkit.ValueCallback
import android.webkit.WebChromeClient
import android.webkit.WebResourceRequest
import android.webkit.WebResourceResponse
import android.webkit.WebView
import android.webkit.WebViewClient
import android.widget.FrameLayout
import androidx.activity.ComponentActivity
import androidx.activity.OnBackPressedCallback
import androidx.activity.result.contract.ActivityResultContracts
import androidx.core.view.ViewCompat
import androidx.core.view.isVisible
import androidx.core.view.WindowCompat
import androidx.core.view.WindowInsetsCompat
import androidx.webkit.JavaScriptReplyProxy
import androidx.webkit.WebViewCompat
import androidx.webkit.WebViewFeature
import org.json.JSONObject
import java.io.ByteArrayInputStream
import java.io.IOException
import java.util.concurrent.Executors

/** Shows the pages, answers their requests, and does for them what a browser would. */
class MainActivity : ComponentActivity() {
    private lateinit var web: WebView
    private lateinit var frame: FrameLayout
    // Web pages shown over the pages, where they say (BrowseView), made the first time it is needed.
    private var browser: WebView? = null
    private var browserLoading = false
    private val requests = Executors.newFixedThreadPool(8)
    // The text being saved, kept in a file: the phone may end the app while the reader chooses where.
    private val toSave by lazy { cacheDir.resolve("to-save") }
    private val volumeKeys = VolumeKeys { forward -> web.evaluateJavascript("window.sosTurn && window.sosTurn($forward)", null) }
    private val updater by lazy { Updater(applicationContext) }
    private var choosing: ValueCallback<Array<Uri>>? = null

    private val save = registerForActivityResult(ActivityResultContracts.StartActivityForResult()) { result ->
        val file = result.data?.data
        if (result.resultCode == RESULT_OK && file != null && toSave.exists()) {
            requests.execute {
                try {
                    contentResolver.openOutputStream(file, "wt")?.use { out -> toSave.inputStream().use { it.copyTo(out) } }
                } catch (e: Exception) {
                    // The folder's own app can fail in any way; the reader finds no file.
                    Log.w(TAG, "The file could not be saved", e)
                }
                toSave.delete()
            }
        } else {
            toSave.delete()
        }
    }

    private val choose = registerForActivityResult(ActivityResultContracts.GetContent()) { file ->
        choosing?.onReceiveValue(if (file == null) null else arrayOf(file))
        choosing = null
    }

    @SuppressLint("SetJavaScriptEnabled")
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        WindowCompat.setDecorFitsSystemWindows(window, false)
        WindowCompat.getInsetsController(window, window.decorView).apply {
            isAppearanceLightStatusBars = false
            isAppearanceLightNavigationBars = false
        }
        web = WebView(this)
        web.settings.javaScriptEnabled = true
        web.settings.domStorageEnabled = true
        web.settings.allowFileAccess = false
        web.settings.allowContentAccess = false
        web.webViewClient = Client()
        web.webChromeClient = Chrome()

        frame = FrameLayout(this)
        frame.addView(web, LayoutParams(LayoutParams.MATCH_PARENT, LayoutParams.MATCH_PARENT))
        // The pages stay clear of the phone's bars, its camera, and the keyboard.
        ViewCompat.setOnApplyWindowInsetsListener(frame) { view, insets ->
            val bars = insets.getInsets(
                WindowInsetsCompat.Type.systemBars() or
                    WindowInsetsCompat.Type.displayCutout() or
                    WindowInsetsCompat.Type.ime(),
            )
            view.setPadding(bars.left, bars.top, bars.right, bars.bottom)
            WindowInsetsCompat.CONSUMED
        }
        setContentView(frame)

        if (!WebViewFeature.isFeatureSupported(WebViewFeature.WEB_MESSAGE_LISTENER)) {
            web.loadData("Update Android System WebView to use SOS My Feed.", "text/plain", "utf-8")
            return
        }
        // Given to the pages only, never to a video embedded in an article.
        WebViewCompat.addWebMessageListener(web, "sosNative", setOf(Pages.ORIGIN)) { _, message, origin, isMainFrame, reply ->
            val text = message.data
            if (isMainFrame && Pages.isOwn(origin.scheme, origin.host) && text != null) receive(text, reply)
        }
        onBackPressedDispatcher.addCallback(this, object : OnBackPressedCallback(true) {
            override fun handleOnBackPressed() = goBack()
        })
        web.loadUrl(Pages.ORIGIN + (shared(intent) ?: "/"))
    }

    // A page shared while the app is open: its pages are loaded again, at the library.
    override fun onNewIntent(intent: Intent) {
        super.onNewIntent(intent)
        val path = shared(intent) ?: return
        if (::web.isInitialized) web.loadUrl(Pages.ORIGIN + path)
    }

    /** The path of the pages for a text shared with the app; null for any other launch. */
    private fun shared(intent: Intent?): String? =
        if (intent?.action == Intent.ACTION_SEND) Shared.path(intent.getStringExtra(Intent.EXTRA_TEXT)) else null

    override fun onDestroy() {
        requests.shutdown()
        browser?.destroy()
        web.destroy()
        super.onDestroy()
    }

    // Before the WebView sees the key. The method is Android's own; only androidx marks its override as restricted.
    @SuppressLint("RestrictedApi")
    override fun dispatchKeyEvent(event: KeyEvent): Boolean =
        volumeKeys.handle(event.action, event.keyCode, event.repeatCount) || super.dispatchKeyEvent(event)

    private fun receive(text: String, reply: JavaScriptReplyProxy) {
        val message = JSONObject(text)
        val id = message.getInt("id")
        val file = message.optJSONObject("save")
        if (file != null || message.has("volumeKeys")) {
            if (file != null) saveFile(file) else volumeKeys.taken = message.getBoolean("volumeKeys")
            answer(reply, id, 204)
            return
        }
        val browse = message.optJSONObject("browse")
        if (browse != null) {
            browse(browse)
            answer(reply, id, 204)
            return
        }
        if (message.has("update")) {
            update(message.getString("update")) { status, body -> answer(reply, id, status, body) }
            return
        }
        val body = if (message.isNull("body")) null else message.getString("body")
        requests.execute {
            val answer = Backend.handle(message.getString("method"), message.getString("path"), body)
            answer(reply, id, answer.status, String(answer.body))
        }
    }

    /** Does a step of an update. Which file is downloaded is never the pages' to say. */
    private fun update(step: String, answer: (Int, String) -> Unit) {
        if (step == "cancel") {
            updater.cancel()
            return answer(204, "")
        }
        requests.execute {
            try {
                if (step == "check") {
                    val found = updater.check()
                    val body = JSONObject().put("current", updater.current)
                    if (found != null) body.put("version", found.version).put("notes", found.notes)
                    answer(200, body.toString())
                } else {
                    val file = updater.download { percent ->
                        runOnUiThread { if (!isDestroyed) web.evaluateJavascript("window.sosProgress && window.sosProgress($percent)", null) }
                    }
                    runOnUiThread {
                        try {
                            if (!isDestroyed) startActivity(updater.installer(file))
                            answer(204, "")
                        } catch (e: ActivityNotFoundException) {
                            Log.w(TAG, "No app to install with", e)
                            answer(502, "")
                        }
                    }
                }
            } catch (e: IOException) {
                Log.w(TAG, "The update failed", e)
                answer(502, JSONObject().put("current", updater.current).toString())
            }
        }
    }

    /** Answers a message of the pages, from any thread. */
    private fun answer(reply: JavaScriptReplyProxy, id: Int, status: Int, body: String = "") {
        val sent = JSONObject().put("id", id).put("status", status).put("body", body)
        runOnUiThread { if (!isDestroyed) reply.postMessage(sent.toString()) }
    }

    private fun saveFile(file: JSONObject) {
        toSave.writeText(file.getString("text"))
        val ask = Intent(Intent.ACTION_CREATE_DOCUMENT)
            .addCategory(Intent.CATEGORY_OPENABLE)
            .setType(file.getString("type"))
            .putExtra(Intent.EXTRA_TITLE, file.getString("name"))
        try {
            save.launch(ask)
        } catch (e: ActivityNotFoundException) {
            toSave.delete()
            Log.w(TAG, "No app to save files with", e)
        }
    }

    private fun goBack() {
        web.evaluateJavascript("!!(window.sosBack && window.sosBack())") { handled ->
            if (handled == "true") return@evaluateJavascript
            val shown = browser?.takeIf { it.isVisible }
            when {
                shown != null && shown.canGoBack() -> shown.goBack()
                web.canGoBack() -> web.goBack()
                else -> moveTaskToBack(true)
            }
        }
    }

    // --- The browser shown over the pages -------------------------------------------------
    // It has no port to the app and opens web pages only, never the app's own.

    /** Does what the pages ask of the browser: open an address, be placed or hidden, go back,
     * forward, reload, or stop, or say what it shows. */
    private fun browse(message: JSONObject) {
        runOnUiThread {
            if (isDestroyed) return@runOnUiThread
            when {
                message.has("open") -> {
                    val url = Uri.parse(message.optString("open"))
                    if (Browsing.opensInside(url.scheme, url.host)) browserView().loadUrl(url.toString())
                }
                message.has("place") -> place(Browsing.place(message.optJSONObject("place"), resources.displayMetrics.density))
                message.has("go") -> browser?.let { shown ->
                    when (message.optString("go")) {
                        "back" -> if (shown.canGoBack()) shown.goBack()
                        "forward" -> if (shown.canGoForward()) shown.goForward()
                        "reload" -> shown.reload()
                        "stop" -> shown.stopLoading()
                    }
                }
                message.has("tell") -> tellBrowsed()
            }
        }
    }

    private fun place(at: Browsing.Place?) {
        if (at == null) {
            browser?.visibility = View.GONE
            return
        }
        val view = browserView()
        view.layoutParams = FrameLayout.LayoutParams(at.width, at.height).apply {
            leftMargin = at.left
            topMargin = at.top
        }
        view.visibility = View.VISIBLE
    }

    @SuppressLint("SetJavaScriptEnabled")
    private fun browserView(): WebView {
        browser?.let { return it }
        val view = WebView(this)
        view.settings.javaScriptEnabled = true
        view.settings.domStorageEnabled = true
        view.settings.allowFileAccess = false
        view.settings.allowContentAccess = false
        view.webViewClient = BrowserClient()
        view.webChromeClient = object : WebChromeClient() {
            override fun onReceivedTitle(view: WebView, title: String?) = tellBrowsed()
        }
        view.visibility = View.GONE
        frame.addView(view, FrameLayout.LayoutParams(0, 0))
        browser = view
        return view
    }

    /** Tells the pages what the browser shows. */
    private fun tellBrowsed() {
        val shown = browser
        val state = JSONObject()
            .put("url", shown?.url ?: "")
            .put("title", shown?.title ?: "")
            .put("back", shown?.canGoBack() ?: false)
            .put("forward", shown?.canGoForward() ?: false)
            .put("loading", shown != null && browserLoading)
        web.evaluateJavascript("window.sosBrowsed && window.sosBrowsed($state)", null)
    }

    private inner class BrowserClient : WebViewClient() {
        override fun onPageStarted(view: WebView, url: String?, favicon: Bitmap?) {
            browserLoading = true
            tellBrowsed()
        }

        override fun onPageFinished(view: WebView, url: String?) {
            browserLoading = false
            tellBrowsed()
        }

        override fun doUpdateVisitedHistory(view: WebView, url: String?, isReload: Boolean) = tellBrowsed()

        override fun shouldOverrideUrlLoading(view: WebView, request: WebResourceRequest): Boolean =
            !Browsing.opensInside(request.url.scheme, request.url.host)

        // Nothing of the app's own pages is answered here: they are answered in the app's WebView only.
        override fun shouldInterceptRequest(view: WebView, request: WebResourceRequest): WebResourceResponse? =
            if (Pages.isOwn(request.url.scheme, request.url.host)) {
                WebResourceResponse("text/plain", "utf-8", 403, "Forbidden", emptyMap(), ByteArrayInputStream(ByteArray(0)))
            } else {
                null
            }
    }

    private inner class Client : WebViewClient() {
        // Pages loaded anew have no article open.
        override fun onPageStarted(view: WebView, url: String?, favicon: Bitmap?) {
            volumeKeys.taken = false
            // Until the pages place it again.
            browser?.visibility = View.GONE
        }

        override fun shouldInterceptRequest(view: WebView, request: WebResourceRequest): WebResourceResponse? {
            val url = request.url
            if (!Pages.isOwn(url.scheme, url.host)) return null
            val path = url.path ?: "/"
            if (path.startsWith("/api/")) {
                if (request.method != "GET") return response(405, "text/plain", emptyMap(), ByteArray(0))
                val address = if (url.encodedQuery == null) path else "$path?${url.encodedQuery}"
                val answer = Backend.handle("GET", address)
                return response(answer.status, answer.headers["Content-Type"] ?: "application/json", answer.headers, answer.body)
            }
            val file = Pages.file(path) { exists(it) }
            return response(200, Pages.type(file), emptyMap(), assets.open("pages/$file").use { it.readBytes() })
        }

        private fun exists(file: String): Boolean = try {
            assets.open("pages/$file").close()
            true
        } catch (_: IOException) {
            false
        }

        private fun response(status: Int, type: String, headers: Map<String, String>, body: ByteArray) =
            WebResourceResponse(type, "utf-8", status, if (status < 400) "OK" else "Failed", headers, ByteArrayInputStream(body))

        override fun shouldOverrideUrlLoading(view: WebView, request: WebResourceRequest): Boolean {
            val url = request.url
            if (!request.isForMainFrame || Pages.isOwn(url.scheme, url.host)) return false
            if (Pages.opensOutside(url.scheme)) {
                try {
                    startActivity(Intent(Intent.ACTION_VIEW, url))
                } catch (e: ActivityNotFoundException) {
                    Log.w(TAG, "No browser to open a link with", e)
                }
            }
            return true
        }
    }

    private inner class Chrome : WebChromeClient() {
        override fun onShowFileChooser(
            view: WebView,
            callback: ValueCallback<Array<Uri>>,
            params: FileChooserParams,
        ): Boolean {
            choosing?.onReceiveValue(null)
            choosing = callback
            return try {
                // Any file: phones do not know the type of an OPML file.
                choose.launch("*/*")
                true
            } catch (_: ActivityNotFoundException) {
                choosing = null
                false
            }
        }
    }

    private companion object {
        const val TAG = "SosMyFeed"
    }
}
