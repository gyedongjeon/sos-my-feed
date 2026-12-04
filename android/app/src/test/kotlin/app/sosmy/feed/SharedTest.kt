package app.sosmy.feed

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Test

class SharedTest {
    @Test
    fun aSharedLinkOpensTheLibraryToKeepIt() {
        assertEquals(
            "/library?save=https%3A%2F%2Fexample.org%2Fa%3Fb%3D1%26c%3D2",
            Shared.path("https://example.org/a?b=1&c=2"),
        )
    }

    @Test
    fun theAddressIsTakenOutOfTheTextSharedWithIt() {
        assertEquals("/library?save=https%3A%2F%2Fexample.org%2Fstory", Shared.path("A story https://example.org/story via News"))
    }

    @Test
    fun aTextWithoutAWebAddressOpensNothing() {
        assertNull(Shared.path("just words"))
        assertNull(Shared.path("javascript:alert(1)"))
        assertNull(Shared.path(null))
    }
}
