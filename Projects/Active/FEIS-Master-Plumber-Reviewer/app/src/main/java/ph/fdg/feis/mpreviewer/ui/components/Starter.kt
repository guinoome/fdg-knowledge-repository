package ph.fdg.feis.mpreviewer.ui.components

import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch

/**
 * For buttons that start an exam or a practice session and then move to it: a double tap starts
 * one, not two. The action says whether it started; if it did not, the button works again.
 */
@Composable
fun rememberStarter(): (suspend () -> Boolean) -> Unit {
    val scope = rememberCoroutineScope()
    var busy by remember { mutableStateOf(false) }
    return { action ->
        if (!busy) {
            busy = true
            scope.launch(Dispatchers.Main.immediate) { busy = action() }
        }
    }
}
