package ph.fdg.feis.mpreviewer.ui

import org.junit.Assert.assertEquals
import org.junit.Test
import ph.fdg.feis.mpreviewer.ui.components.OptionMark
import ph.fdg.feis.mpreviewer.ui.components.optionMark
import ph.fdg.feis.mpreviewer.ui.components.pretty

class ComponentsTest {
    @Test fun marksRevealNothingUntilTheAnswerIsChecked() {
        val before = "ABCD".map { optionMark(it.toString(), "A", "C", checked = false) }
        assertEquals(listOf(OptionMark.SELECTED, OptionMark.NONE, OptionMark.NONE, OptionMark.NONE), before)
        val wrong = "ABCD".map { optionMark(it.toString(), "A", "C", checked = true) }
        assertEquals(listOf(OptionMark.INCORRECT, OptionMark.NONE, OptionMark.CORRECT_NOT_CHOSEN, OptionMark.NONE), wrong)
        val right = "ABCD".map { optionMark(it.toString(), "C", "C", checked = true) }
        assertEquals(listOf(OptionMark.NONE, OptionMark.NONE, OptionMark.CORRECT, OptionMark.NONE), right)
    }

    @Test fun powersAreShownRaisedAndOtherTextIsLeftAlone() {
        assertEquals("V = pi x r\u00b2 x h = 2.26 m\u00b3", pretty("V = pi x r^2 x h = 2.26 m^3"))
        assertEquals("10^25 and 1.06^5", pretty("10^25 and 1.06^5"))
    }
}
