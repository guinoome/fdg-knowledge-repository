package ph.fdg.feis.simulator;

import android.app.Activity;
import android.app.AlertDialog;
import android.content.Intent;
import android.content.res.Configuration;
import android.graphics.Insets;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.os.SystemClock;
import android.print.PrintAttributes;
import android.print.PrintManager;
import android.util.Log;
import android.view.WindowInsets;
import android.webkit.JavascriptInterface;
import android.webkit.RenderProcessGoneDetail;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.FrameLayout;
import android.widget.Toast;

import org.json.JSONException;

import java.io.ByteArrayInputStream;
import java.io.IOException;
import java.io.InputStream;
import java.util.HashMap;
import java.util.Map;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

/** Full-screen shell around the simulator. The screens live in {@link WebBundle}, which can be replaced without a new APK. */
public class MainActivity extends Activity {
    private static final String LOG = "FEISSIM";
    /** Google reserves this host for content packed in apps, so it never resolves to a real site. */
    private static final String HOST = "appassets.androidplatform.net";
    private static final String HOME = "https://" + HOST + "/index.html";
    private static final String CSP = "default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self'; connect-src 'self'; base-uri 'none'; form-action 'none'";
    private static final long CHECK_EVERY_MS = 60 * 60 * 1000;
    private static final long RETRY_MS = 5 * 60 * 1000;
    private static final long START_WITHIN_MS = 30 * 1000;

    private final Handler ui = new Handler(Looper.getMainLooper());
    private final ExecutorService worker = Executors.newSingleThreadExecutor();
    private final Runnable check = () -> checkForUpdate(false);
    private final Runnable giveUp = this::rollBack;
    private FrameLayout root;
    private WebView web;
    private WebBundle bundle;
    private AlertDialog offer;
    private boolean visible;
    private long nextCheck;
    private int postponed; // the build that was answered with "Later", until the app is opened again
    private volatile boolean flatOnly; // the phone stopped the 3D drawing once in this session

    @Override
    protected void onCreate(Bundle state) {
        super.onCreate(state);
        try {
            bundle = new WebBundle(this);
        } catch (IOException e) {
            throw new IllegalStateException("The APK was packed without its screens", e);
        }
        root = new FrameLayout(this);
        setContentView(root);
        keepClearOfSystemBars();
        openPage();
    }

    private void openPage() {
        if (web != null) {
            root.removeView(web);
            web.destroy();
        }
        web = new WebView(this);
        web.setBackgroundColor(getColor(R.color.page));
        WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setAllowFileAccess(false);
        s.setCacheMode(WebSettings.LOAD_NO_CACHE);
        s.setTextZoom(100); // the page follows the phone's text size itself, so its boxes grow with the words
        web.setWebViewClient(new Screens());
        web.addJavascriptInterface(new Bridge(), "FEISNative");
        root.addView(web, new FrameLayout.LayoutParams(-1, -1));
        web.loadUrl(HOME);
    }

    private void keepClearOfSystemBars() {
        if (Build.VERSION.SDK_INT < 30) return;
        getWindow().setDecorFitsSystemWindows(false);
        root.setOnApplyWindowInsetsListener((v, insets) -> {
            Insets i = insets.getInsets(WindowInsets.Type.systemBars() | WindowInsets.Type.displayCutout() | WindowInsets.Type.ime());
            v.setPadding(i.left, i.top, i.right, i.bottom);
            return WindowInsets.CONSUMED;
        });
    }

    @Override protected void onResume() {
        super.onResume();
        web.onResume();
        visible = true;
        ui.postDelayed(check, Math.max(0, nextCheck - SystemClock.elapsedRealtime()));
    }

    @Override protected void onPause() {
        visible = false;
        ui.removeCallbacks(check);
        web.onPause();
        super.onPause();
    }

    @Override protected void onDestroy() {
        if (offer != null) offer.dismiss();
        ui.removeCallbacksAndMessages(null);
        worker.shutdown();
        web.destroy();
        super.onDestroy();
    }

    @Override public void onConfigurationChanged(Configuration now) {
        super.onConfigurationChanged(now);
        web.evaluateJavascript("window.SIM && SIM.text(" + now.fontScale + ")", null);
    }

    @Override public void onBackPressed() {
        web.evaluateJavascript("!!(window.SIM && SIM.back())", closedPanel -> {
            if (!"true".equals(closedPanel)) finish();
        });
    }

    // ---- updates ---------------------------------------------------------

    private void checkForUpdate(boolean asked) {
        ui.removeCallbacks(check);
        if (worker.isShutdown()) return;
        if (asked) toast(getString(R.string.checking));
        worker.execute(() -> {
            WebBundle.Release found = bundle.newest();
            int problem = found == null ? R.string.no_connection : isReady(found) ? 0 : R.string.not_ready;
            ui.post(() -> answer(found, problem, asked));
        });
    }

    /** Has the whole update on the phone before anyone is asked, so "Update now" cannot fail halfway. */
    private boolean isReady(WebBundle.Release found) {
        if (found.build <= bundle.build()) return true;
        try {
            bundle.prepare(found);
            return true;
        } catch (IOException | JSONException e) {
            Log.w(LOG, "Build " + found.build + " is not ready: " + e.getMessage());
            return false;
        }
    }

    private void answer(WebBundle.Release found, int problem, boolean asked) {
        if (isFinishing() || isDestroyed()) return;
        if (!visible) { // ask when the app is opened again
            nextCheck = 0;
            return;
        }
        long wait = problem == 0 ? CHECK_EVERY_MS : RETRY_MS;
        nextCheck = SystemClock.elapsedRealtime() + wait;
        ui.postDelayed(check, wait);
        if (problem != 0) {
            if (asked) toast(getString(problem));
        } else if (found.build <= bundle.build()) {
            if (asked) toast(getString(R.string.up_to_date, bundle.version()));
        } else if ((asked || found.build != postponed) && (offer == null || !offer.isShowing())) {
            offer = new AlertDialog.Builder(this)
                    .setTitle(R.string.update_title)
                    .setMessage(getString(R.string.update_message, found.version, found.notes))
                    .setCancelable(false)
                    .setPositiveButton(R.string.update_now, (d, which) -> install(found))
                    .setNegativeButton(R.string.update_later, (d, which) -> postponed = found.build)
                    .show();
        }
    }

    private void install(WebBundle.Release release) {
        try {
            bundle.activate(release);
        } catch (IOException e) {
            toast(getString(R.string.update_failed, e.getMessage()));
            return;
        }
        ui.postDelayed(giveUp, START_WITHIN_MS);
        web.clearCache(true);
        web.reload();
    }

    /** The page says it is running. Only now may the old version go. */
    private void started() {
        ui.removeCallbacks(giveUp);
        if (bundle.confirm()) toast(getString(R.string.updated, bundle.version()));
    }

    private void rollBack() {
        postponed = bundle.build();
        if (!bundle.rollBack()) return;
        openPage();
        toast(getString(R.string.rolled_back));
    }

    private void toast(String text) { Toast.makeText(this, text, Toast.LENGTH_LONG).show(); }

    // ---- what the page may ask the phone to do ---------------------------

    private class Bridge {
        @JavascriptInterface public float fontScale() { return getResources().getConfiguration().fontScale; }

        @JavascriptInterface public boolean flatOnly() { return flatOnly; }

        @JavascriptInterface public void ready() { ui.post(MainActivity.this::started); }

        @JavascriptInterface public void checkForUpdate() { ui.post(() -> MainActivity.this.checkForUpdate(true)); }

        @JavascriptInterface public void share(String text) {
            ui.post(() -> {
                Intent send = new Intent(Intent.ACTION_SEND).setType("text/plain")
                        .putExtra(Intent.EXTRA_SUBJECT, getString(R.string.share_subject))
                        .putExtra(Intent.EXTRA_TEXT, text);
                startActivity(Intent.createChooser(send, getString(R.string.share_title)));
            });
        }

        /** Android's own print screen, which can also save a PDF. */
        @JavascriptInterface public void print(String title) {
            ui.post(() -> {
                PrintAttributes a4 = new PrintAttributes.Builder().setMediaSize(PrintAttributes.MediaSize.ISO_A4).build();
                try {
                    ((PrintManager) getSystemService(PRINT_SERVICE)).print(title, web.createPrintDocumentAdapter(title), a4);
                } catch (RuntimeException e) { // some phones come without the print service
                    Log.w(LOG, "Printing is not available", e);
                    toast(getString(R.string.no_printing));
                }
            });
        }
    }

    /** Serves the screens from the phone and refuses everything else, so the page itself never touches the network. */
    private class Screens extends WebViewClient {
        @Override public WebResourceResponse shouldInterceptRequest(WebView v, WebResourceRequest request) {
            Uri url = request.getUrl();
            String path = url.getPath() == null ? "" : url.getPath().replaceFirst("^/", "");
            InputStream body = HOST.equals(url.getHost()) ? bundle.open(path) : null;
            Map<String, String> headers = new HashMap<>();
            headers.put("Cache-Control", "no-store");
            headers.put("Content-Security-Policy", CSP);
            headers.put("X-Content-Type-Options", "nosniff");
            if (body == null) return new WebResourceResponse("text/plain", "utf-8", 404, "Not Found", headers, new ByteArrayInputStream(new byte[0]));
            return new WebResourceResponse(WebBundle.mimeOf(path), "utf-8", 200, "OK", headers, body);
        }

        @Override public boolean shouldOverrideUrlLoading(WebView v, WebResourceRequest request) {
            return !HOST.equals(request.getUrl().getHost());
        }

        /** The phone took the drawing's memory away. Come back at once; the numbers are saved. */
        @Override public boolean onRenderProcessGone(WebView v, RenderProcessGoneDetail detail) {
            Log.w(LOG, "The page was stopped, crash: " + detail.didCrash() + ", in use: " + visible);
            if (v != web) return true;
            if (visible || detail.didCrash()) flatOnly = true;
            openPage();
            if (!visible) web.onPause();
            return true;
        }
    }
}
