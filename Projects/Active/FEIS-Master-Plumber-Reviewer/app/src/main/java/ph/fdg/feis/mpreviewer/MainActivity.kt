package ph.fdg.feis.mpreviewer

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.compose.runtime.getValue
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import ph.fdg.feis.mpreviewer.data.AppSettings
import ph.fdg.feis.mpreviewer.ui.AppRoot
import ph.fdg.feis.mpreviewer.ui.theme.MprTheme

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        enableEdgeToEdge()
        super.onCreate(savedInstanceState)
        val container = (application as MprApplication).container
        setContent {
            val settings by container.settings.settings.collectAsStateWithLifecycle(initialValue = AppSettings())
            MprTheme(themeMode = settings.theme, textScale = settings.textScale) {
                AppRoot()
            }
        }
    }
}
