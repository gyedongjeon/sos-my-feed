package app.sosmy.feed

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.json.JSONObject
import org.junit.Test

class BrowsingTest {
    @Test
    fun webPagesOpenInside() {
        assertTrue(Browsing.opensInside("https", "example.org"))
        assertTrue(Browsing.opensInside("http", "example.org"))
    }

    @Test
    fun theAppsOwnPagesAndOtherSchemesDoNot() {
        assertFalse(Browsing.opensInside("https", Pages.HOST))
        assertFalse(Browsing.opensInside("intent", "example.org"))
        assertFalse(Browsing.opensInside("file", null))
        assertFalse(Browsing.opensInside("javascript", null))
        assertFalse(Browsing.opensInside(null, null))
    }

    @Test
    fun thePlaceThePagesGiveIsInPixelsOfTheScreen() {
        val box = JSONObject().put("x", 0).put("y", 64.5).put("width", 412).put("height", 700.2)
        assertEquals(Browsing.Place(0, 172, 1098, 1867), Browsing.place(box, 2.666f))
    }

    @Test
    fun noPlaceOrOneThatIsNoneHidesTheBrowser() {
        assertNull(Browsing.place(null, 2f))
        assertNull(Browsing.place(JSONObject().put("x", 0).put("y", 0).put("width", 0).put("height", 10), 2f))
        assertNull(Browsing.place(JSONObject().put("x", -1).put("y", 0).put("width", 10).put("height", 10), 2f))
        assertNull(Browsing.place(JSONObject().put("x", 0).put("y", 0).put("width", "wide").put("height", 10), 2f))
        assertNull(Browsing.place(JSONObject().put("x", 0).put("y", 0).put("height", 10), 2f))
    }
}
