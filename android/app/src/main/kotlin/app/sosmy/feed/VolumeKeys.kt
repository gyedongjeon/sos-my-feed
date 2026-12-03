package app.sosmy.feed

import android.view.KeyEvent

/** Turns pages with the volume keys while the pages ask for them: down is forward, up is back. */
class VolumeKeys(private val turn: (forward: Boolean) -> Unit) {
    /** Whether the pages ask for the keys, as they do while an article is open. */
    var taken = false

    // The keys pressed for the pages, whose release is theirs too even if the article was closed meanwhile.
    private val held = mutableSetOf<Int>()

    /** Returns whether the key was for the pages; otherwise it changes the volume. */
    fun handle(action: Int, code: Int, repeat: Int): Boolean {
        if (code != KeyEvent.KEYCODE_VOLUME_DOWN && code != KeyEvent.KEYCODE_VOLUME_UP) return false
        if (action == KeyEvent.ACTION_UP) return held.remove(code)
        if (repeat > 0) return code in held
        // A release can be missed, as when another app came to the front.
        held.remove(code)
        if (!taken) return false
        held.add(code)
        turn(code == KeyEvent.KEYCODE_VOLUME_DOWN)
        return true
    }
}
