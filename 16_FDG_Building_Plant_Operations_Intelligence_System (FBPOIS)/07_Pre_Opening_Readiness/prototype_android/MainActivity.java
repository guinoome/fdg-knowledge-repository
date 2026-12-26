package ph.fdg.fbpois.preopen;

import android.app.Activity;
import android.app.AlertDialog;
import android.content.ClipData;
import android.content.DialogInterface;
import android.content.Intent;
import android.graphics.Insets;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.provider.MediaStore;
import android.view.View;
import android.view.WindowInsets;
import android.webkit.JavascriptInterface;
import android.webkit.JsPromptResult;
import android.webkit.JsResult;
import android.webkit.ValueCallback;
import android.webkit.WebChromeClient;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.EditText;
import android.widget.FrameLayout;
import android.widget.Toast;

import java.io.ByteArrayInputStream;
import java.io.File;
import java.io.IOException;
import java.io.InputStream;
import java.util.HashMap;
import java.util.Map;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

/** Full-screen shell around the prototype. The screens live in {@link WebBundle}, which can be replaced without a new APK. */
public class MainActivity extends Activity {
    /** Google reserves this host for app-packaged content, so it never resolves to a real site. */
    private static final String HOST = "appassets.androidplatform.net";
    private static final String HOME = "https://" + HOST + "/index.html";
    private static final String CSP = "default-src 'none'; script-src 'self'; style-src 'self' 'unsafe-inline'; "
            + "img-src 'self' data: blob:; font-src 'self'; connect-src 'self'; base-uri 'none'; form-action 'none'";
    private static final int PICK_PHOTO = 1;
    private static final long CHECK_EVERY_MS = 5 * 60 * 1000;
    private static final long RETRY_OFFLINE_MS = 30 * 1000;
    private static final long REMIND_AFTER_MS = 60 * 60 * 1000;

    private final Handler ui = new Handler(Looper.getMainLooper());
    private final ExecutorService worker = Executors.newSingleThreadExecutor();
    private WebView web;
    private WebBundle bundle;
    private AlertDialog updateDialog;
    private boolean updating;
    private boolean visible;
    private int postponedBuild;
    private long postponedAt;
    private ValueCallback<Uri[]> photoCallback;

    private final Runnable periodicCheck = new Runnable() {
        @Override public void run() {
            checkForUpdate(false);
            ui.postDelayed(this, CHECK_EVERY_MS);
        }
    };

    @Override
    protected void onCreate(Bundle state) {
        super.onCreate(state);
        try {
            bundle = new WebBundle(this);
        } catch (IOException e) {
            throw new IllegalStateException("The APK was packaged without its screens", e);
        }

        FrameLayout root = new FrameLayout(this);
        web = new WebView(this);
        web.setBackgroundColor(getColor(R.color.night));
        root.addView(web, new FrameLayout.LayoutParams(-1, -1));
        setContentView(root);
        keepClearOfSystemBars(root);

        WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setAllowFileAccess(false);
        s.setCacheMode(WebSettings.LOAD_NO_CACHE);
        web.setWebViewClient(new Screens());
        web.setWebChromeClient(new Dialogs());
        web.addJavascriptInterface(new Bridge(), "FBPOISNative");
        if (state == null || web.restoreState(state) == null) web.loadUrl(HOME);
    }

    private void keepClearOfSystemBars(View root) {
        if (Build.VERSION.SDK_INT < 30) return;
        getWindow().setDecorFitsSystemWindows(false);
        root.setOnApplyWindowInsetsListener(new View.OnApplyWindowInsetsListener() {
            @Override public WindowInsets onApplyWindowInsets(View v, WindowInsets insets) {
                Insets i = insets.getInsets(WindowInsets.Type.systemBars() | WindowInsets.Type.displayCutout() | WindowInsets.Type.ime());
                v.setPadding(i.left, i.top, i.right, i.bottom);
                return WindowInsets.CONSUMED;
            }
        });
    }

    @Override protected void onResume() {
        super.onResume();
        web.onResume();
        visible = true;
        ui.post(periodicCheck);
    }

    @Override protected void onPause() {
        visible = false;
        ui.removeCallbacks(periodicCheck);
        web.onPause();
        super.onPause();
    }

    @Override protected void onSaveInstanceState(Bundle out) {
        super.onSaveInstanceState(out);
        web.saveState(out);
    }

    @Override protected void onDestroy() {
        if (updateDialog != null) updateDialog.dismiss();
        worker.shutdown();
        web.destroy();
        super.onDestroy();
    }

    @Override public void onBackPressed() {
        web.evaluateJavascript("!!(window.COMMENTS && COMMENTS.back())", new ValueCallback<String>() {
            @Override public void onReceiveValue(String closedPanel) {
                if ("true".equals(closedPanel)) return;
                if (web.canGoBack()) web.goBack(); else finish();
            }
        });
    }

    // ---- updates ---------------------------------------------------------

    private void checkForUpdate(final boolean asked) {
        if (updating || worker.isShutdown()) return;
        worker.execute(new Runnable() {
            @Override public void run() {
                final WebBundle.Release found = bundle.newest();
                ui.post(new Runnable() {
                    @Override public void run() { showCheckResult(found, asked); }
                });
            }
        });
    }

    private void showCheckResult(WebBundle.Release found, boolean asked) {
        if (isFinishing() || isDestroyed() || updating) return;
        if (found == null) {
            if (asked) toast(getString(R.string.no_connection));
            if (visible) {
                ui.removeCallbacks(periodicCheck);
                ui.postDelayed(periodicCheck, RETRY_OFFLINE_MS);
            }
            return;
        }
        if (found.build <= bundle.build()) {
            if (asked) toast(getString(R.string.up_to_date, bundle.version()));
            return;
        }
        boolean postponed = found.build == postponedBuild && System.currentTimeMillis() - postponedAt < REMIND_AFTER_MS;
        if (!asked && postponed) return;
        if (updateDialog != null && updateDialog.isShowing()) return;
        offer(found);
    }

    private void offer(final WebBundle.Release release) {
        updateDialog = new AlertDialog.Builder(this)
                .setTitle(R.string.update_title)
                .setMessage(getString(R.string.update_message, release.version, release.notes))
                .setCancelable(false)
                .setPositiveButton(R.string.update_now, new DialogInterface.OnClickListener() {
                    @Override public void onClick(DialogInterface d, int which) { install(release); }
                })
                .setNegativeButton(R.string.update_later, new DialogInterface.OnClickListener() {
                    @Override public void onClick(DialogInterface d, int which) {
                        postponedBuild = release.build;
                        postponedAt = System.currentTimeMillis();
                    }
                })
                .show();
    }

    private void install(final WebBundle.Release release) {
        updating = true;
        toast(getString(R.string.updating));
        worker.execute(new Runnable() {
            @Override public void run() {
                String problem = null;
                try { bundle.install(release); } catch (Exception e) { problem = e.getMessage(); }
                final String failed = problem;
                ui.post(new Runnable() {
                    @Override public void run() {
                        updating = false;
                        if (isFinishing() || isDestroyed()) return;
                        if (failed != null) { toast(getString(R.string.update_failed, failed)); return; }
                        web.clearCache(true);
                        web.reload();
                        toast(getString(R.string.updated, release.version));
                    }
                });
            }
        });
    }

    private void toast(String text) { Toast.makeText(this, text, Toast.LENGTH_LONG).show(); }

    // ---- what the page may ask the phone to do ---------------------------

    private class Bridge {
        @JavascriptInterface public void share(final String text) {
            ui.post(new Runnable() {
                @Override public void run() {
                    Intent send = new Intent(Intent.ACTION_SEND).setType("text/plain")
                            .putExtra(Intent.EXTRA_SUBJECT, getString(R.string.share_subject))
                            .putExtra(Intent.EXTRA_TEXT, text);
                    startActivity(Intent.createChooser(send, getString(R.string.share_title)));
                }
            });
        }

        // Told to the page directly: on Android 11 its own fetch of app-bundle.json left the version blank.
        @JavascriptInterface public String version() { return bundle.version(); }
        @JavascriptInterface public int build() { return bundle.build(); }

        @JavascriptInterface public void checkForUpdate() {
            ui.post(new Runnable() {
                @Override public void run() { MainActivity.this.checkForUpdate(true); }
            });
        }
    }

    /** Serves the prototype from the phone and refuses everything else, so the page itself never touches the network. */
    private class Screens extends WebViewClient {
        @Override public WebResourceResponse shouldInterceptRequest(WebView v, WebResourceRequest request) {
            Uri url = request.getUrl();
            String path = url.getPath() == null ? "" : url.getPath().replaceFirst("^/", "");
            InputStream body = HOST.equals(url.getHost()) ? bundle.open(path.isEmpty() ? "index.html" : path) : null;
            Map<String, String> headers = new HashMap<>();
            headers.put("Cache-Control", "no-store");
            headers.put("Content-Security-Policy", CSP);
            headers.put("X-Content-Type-Options", "nosniff");
            if (body == null) {
                return new WebResourceResponse("text/plain", "utf-8", 404, "Not Found", headers, new ByteArrayInputStream(new byte[0]));
            }
            return new WebResourceResponse(WebBundle.mimeOf(path), "utf-8", 200, "OK", headers, body);
        }

        @Override public boolean shouldOverrideUrlLoading(WebView v, WebResourceRequest request) {
            return !HOST.equals(request.getUrl().getHost());
        }
    }

    // ---- prompts and photos ----------------------------------------------

    private class Dialogs extends WebChromeClient {
        @Override public boolean onJsPrompt(WebView v, String url, String message, String value, final JsPromptResult result) {
            final EditText input = new EditText(MainActivity.this);
            input.setText(value);
            input.setSingleLine(true);
            FrameLayout box = new FrameLayout(MainActivity.this);
            int pad = Math.round(20 * getResources().getDisplayMetrics().density);
            box.setPadding(pad, 0, pad, 0);
            box.addView(input);
            ask(message, box, result, new Runnable() {
                @Override public void run() { result.confirm(input.getText().toString()); }
            });
            return true;
        }

        @Override public boolean onJsConfirm(WebView v, String url, String message, final JsResult result) {
            ask(message, null, result, new Runnable() {
                @Override public void run() { result.confirm(); }
            });
            return true;
        }

        private void ask(String message, View body, final JsResult result, final Runnable onOk) {
            new AlertDialog.Builder(MainActivity.this)
                    .setMessage(message)
                    .setView(body)
                    .setPositiveButton(android.R.string.ok, new DialogInterface.OnClickListener() {
                        @Override public void onClick(DialogInterface d, int which) { onOk.run(); }
                    })
                    .setNegativeButton(android.R.string.cancel, new DialogInterface.OnClickListener() {
                        @Override public void onClick(DialogInterface d, int which) { result.cancel(); }
                    })
                    .setOnCancelListener(new DialogInterface.OnCancelListener() {
                        @Override public void onCancel(DialogInterface d) { result.cancel(); }
                    })
                    .show();
        }

        @Override public boolean onShowFileChooser(WebView v, ValueCallback<Uri[]> callback, FileChooserParams params) {
            if (photoCallback != null) photoCallback.onReceiveValue(null);
            photoCallback = callback;
            PhotoProvider.file(MainActivity.this).delete();
            Uri target = PhotoProvider.uri();
            Intent camera = new Intent(MediaStore.ACTION_IMAGE_CAPTURE).putExtra(MediaStore.EXTRA_OUTPUT, target);
            camera.setClipData(ClipData.newRawUri("photo", target));
            camera.addFlags(Intent.FLAG_GRANT_WRITE_URI_PERMISSION | Intent.FLAG_GRANT_READ_URI_PERMISSION);
            Intent gallery = new Intent(Intent.ACTION_GET_CONTENT).addCategory(Intent.CATEGORY_OPENABLE).setType("image/*");
            Intent chooser = Intent.createChooser(gallery, getString(R.string.photo_title))
                    .putExtra(Intent.EXTRA_INITIAL_INTENTS, new Intent[] { camera });
            startActivityForResult(chooser, PICK_PHOTO);
            return true;
        }
    }

    @Override protected void onActivityResult(int request, int result, Intent data) {
        super.onActivityResult(request, result, data);
        if (request != PICK_PHOTO || photoCallback == null) return;
        Uri picked = null;
        if (result == RESULT_OK) {
            File taken = PhotoProvider.file(this);
            if (data != null && data.getData() != null) picked = data.getData();
            else if (taken.length() > 0) picked = PhotoProvider.uri();
        }
        photoCallback.onReceiveValue(picked == null ? null : new Uri[] { picked });
        photoCallback = null;
    }
}
