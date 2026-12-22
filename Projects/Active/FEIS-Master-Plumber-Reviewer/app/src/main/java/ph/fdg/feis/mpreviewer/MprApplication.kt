package ph.fdg.feis.mpreviewer

import android.app.Application

open class MprApplication : Application() {
    lateinit var container: AppContainer
        private set

    override fun onCreate() {
        super.onCreate()
        container = createContainer()
    }

    /** Tests override this to swap the network for a fake; the app itself never does. */
    protected open fun createContainer(): AppContainer = AppContainer(this)
}
