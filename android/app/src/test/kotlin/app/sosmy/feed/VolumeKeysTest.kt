package app.sosmy.feed

import android.view.KeyEvent
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

class VolumeKeysTest {
    private val turns = mutableListOf<Boolean>()
    private val keys = VolumeKeys { forward -> turns.add(forward) }

    private fun down(code: Int, repeat: Int = 0) = keys.handle(KeyEvent.ACTION_DOWN, code, repeat)
    private fun up(code: Int) = keys.handle(KeyEvent.ACTION_UP, code, 0)

    @Test
    fun volumeDownTurnsForwardAndVolumeUpBack() {
        keys.taken = true
        assertTrue(down(KeyEvent.KEYCODE_VOLUME_DOWN))
        assertTrue(up(KeyEvent.KEYCODE_VOLUME_DOWN))
        assertTrue(down(KeyEvent.KEYCODE_VOLUME_UP))
        assertTrue(up(KeyEvent.KEYCODE_VOLUME_UP))
        assertEquals(listOf(true, false), turns)
    }

    @Test
    fun theVolumeIsChangedWhenNoArticleIsOpen() {
        assertFalse(down(KeyEvent.KEYCODE_VOLUME_DOWN))
        assertFalse(up(KeyEvent.KEYCODE_VOLUME_DOWN))
        assertTrue(turns.isEmpty())
    }

    @Test
    fun aHeldKeyTurnsOnePageAndLeavesTheVolume() {
        keys.taken = true
        down(KeyEvent.KEYCODE_VOLUME_DOWN)
        assertTrue(down(KeyEvent.KEYCODE_VOLUME_DOWN, repeat = 1))
        assertEquals(listOf(true), turns)
    }

    @Test
    fun aPressBelongsToWhatItBeganWith() {
        keys.taken = true
        down(KeyEvent.KEYCODE_VOLUME_DOWN)
        keys.taken = false
        assertTrue(down(KeyEvent.KEYCODE_VOLUME_DOWN, repeat = 1))
        assertTrue(up(KeyEvent.KEYCODE_VOLUME_DOWN))

        down(KeyEvent.KEYCODE_VOLUME_UP)
        keys.taken = true
        assertFalse(down(KeyEvent.KEYCODE_VOLUME_UP, repeat = 1))
        assertFalse(up(KeyEvent.KEYCODE_VOLUME_UP))
        assertEquals(listOf(true), turns)
    }

    @Test
    fun otherKeysAreLeftAlone() {
        keys.taken = true
        assertFalse(down(KeyEvent.KEYCODE_VOLUME_MUTE))
        assertFalse(down(KeyEvent.KEYCODE_PAGE_DOWN))
        assertTrue(turns.isEmpty())
    }
}
