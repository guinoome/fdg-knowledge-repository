package ph.fdg.fbpois.preopen;

import android.content.Context;

import org.json.JSONArray;
import org.json.JSONException;
import org.json.JSONObject;

import java.io.ByteArrayOutputStream;
import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.util.regex.Pattern;

/**
 * The prototype's screens: the copy packed in the APK, or a newer one downloaded from GitHub.
 * A download is checked file by file against app-bundle.json and only then replaces the old copy in one rename,
 * so a dropped connection can never leave half an update behind.
 */
final class WebBundle {
    private static final String MANIFEST = "app-bundle.json";
    private static final Pattern SAFE_PATH = Pattern.compile("[A-Za-z0-9_-][A-Za-z0-9._-]*(/[A-Za-z0-9_-][A-Za-z0-9._-]*)*");
    private static final int MAX_FILES = 200;
    private static final int MAX_BYTES = 5 * 1024 * 1024;

    static final class Release {
        final int build;
        final String version, notes, source;
        final JSONArray files;

        Release(String json, String source) throws JSONException {
            JSONObject o = new JSONObject(json);
            this.build = o.getInt("build");
            this.version = o.getString("version");
            this.notes = o.optString("notes");
            this.files = o.getJSONArray("files");
            this.source = source;
        }
    }

    private final Context context;
    private volatile Release active;
    private volatile File folder; // null while the copy inside the APK is in use
    private Release prepared; // downloaded and checked, waiting for "Update now"; only the worker thread touches it

    WebBundle(Context context) throws IOException {
        this.context = context.getApplicationContext();
        try {
            active = new Release(text(context.getAssets().open("www/" + MANIFEST)), null);
        } catch (JSONException e) {
            throw new IOException(e);
        }
        File[] saved = this.context.getFilesDir().listFiles();
        if (saved == null) return;
        for (File dir : saved) {
            if (!dir.getName().startsWith("www-")) continue;
            Release r = readSaved(dir);
            if (r != null && r.build > active.build) {
                if (folder != null) delete(folder);
                active = r;
                folder = dir;
            } else {
                delete(dir);
            }
        }
    }

    private static Release readSaved(File dir) {
        if (dir.getName().endsWith(".part")) return null;
        try {
            return new Release(text(new FileInputStream(new File(dir, MANIFEST))), null);
        } catch (IOException | JSONException e) {
            return null;
        }
    }

    int build() { return active.build; }
    String version() { return active.version; }

    InputStream open(String path) {
        if (!SAFE_PATH.matcher(path).matches()) return null;
        try {
            File dir = folder;
            return dir == null ? context.getAssets().open("www/" + path) : new FileInputStream(new File(dir, path));
        } catch (IOException e) {
            return null;
        }
    }

    /** The highest build any source offers, or null when none could be reached. */
    Release newest() {
        Release best = null;
        for (String source : context.getResources().getStringArray(R.array.update_sources)) {
            try {
                Release r = new Release(new String(download(source + MANIFEST), "UTF-8"), source);
                if (best == null || r.build > best.build) best = r;
            } catch (IOException | JSONException e) {
                // One source missing is normal: a branch disappears once it is merged.
            }
        }
        return best;
    }

    /** Downloads a release beside the running one and checks every file. Nothing on screen changes until {@link #activate}. */
    void prepare(Release r) throws IOException, JSONException {
        if (prepared != null && prepared.build == r.build && prepared.files.toString().equals(r.files.toString())) return;
        if (r.files.length() > MAX_FILES) throw new IOException("too many files");
        prepared = null;
        File part = partOf(r);
        delete(part);
        JSONArray files = r.files;
        for (int i = 0; i < files.length(); i++) {
            JSONObject f = files.getJSONObject(i);
            String path = f.getString("path"), sha = f.getString("sha256");
            if (!SAFE_PATH.matcher(path).matches()) throw new IOException("bad file name");
            byte[] body = download(r.source + path);
            // GitHub can serve a file up to 5 minutes old, whatever the address says, so this is normal right after a push.
            if (!sha.equals(sha256(body))) throw new IOException(path + " does not match its checksum");
            write(new File(part, path), body);
        }
        JSONObject manifest = new JSONObject().put("build", r.build).put("version", r.version).put("notes", r.notes).put("files", files);
        write(new File(part, MANIFEST), manifest.toString().getBytes("UTF-8"));
        prepared = r;
    }

    private File partOf(Release r) { return new File(context.getFilesDir(), "www-" + r.build + ".part"); }

    /** Switches to a prepared release. */
    void activate(Release r) throws IOException {
        File ready = new File(context.getFilesDir(), "www-" + r.build);
        delete(ready);
        if (!partOf(r).renameTo(ready)) throw new IOException("could not save the update");
        File old = folder;
        folder = ready;
        active = r;
        if (old != null) delete(old);
    }

    static String mimeOf(String path) {
        if (path.endsWith(".js")) return "text/javascript";
        if (path.endsWith(".css")) return "text/css";
        if (path.endsWith(".svg")) return "image/svg+xml";
        if (path.endsWith(".json")) return "application/json";
        if (path.endsWith(".png")) return "image/png";
        if (path.endsWith(".jpg")) return "image/jpeg";
        if (path.endsWith(".woff2")) return "font/woff2";
        return "text/html";
    }

    private static byte[] download(String url) throws IOException {
        HttpURLConnection c = (HttpURLConnection) new URL(url).openConnection();
        c.setConnectTimeout(10000);
        c.setReadTimeout(20000);
        c.setUseCaches(false);
        try {
            if (c.getResponseCode() != 200) throw new IOException("server answered " + c.getResponseCode());
            return bytes(c.getInputStream());
        } finally {
            c.disconnect();
        }
    }

    private static byte[] bytes(InputStream in) throws IOException {
        try {
            ByteArrayOutputStream out = new ByteArrayOutputStream();
            byte[] buf = new byte[16384];
            for (int n; (n = in.read(buf)) > 0; ) {
                out.write(buf, 0, n);
                if (out.size() > MAX_BYTES) throw new IOException("file is too large");
            }
            return out.toByteArray();
        } finally {
            in.close();
        }
    }

    private static String text(InputStream in) throws IOException { return new String(bytes(in), "UTF-8"); }

    private static void write(File f, byte[] body) throws IOException {
        File dir = f.getParentFile();
        if (!dir.isDirectory() && !dir.mkdirs()) throw new IOException("no space on the phone");
        try (FileOutputStream out = new FileOutputStream(f)) {
            out.write(body);
            out.getFD().sync();
        }
    }

    private static String sha256(byte[] body) throws IOException {
        try {
            StringBuilder s = new StringBuilder();
            for (byte b : MessageDigest.getInstance("SHA-256").digest(body)) s.append(String.format("%02x", b));
            return s.toString();
        } catch (NoSuchAlgorithmException e) {
            throw new IOException(e);
        }
    }

    private static void delete(File f) {
        File[] inside = f.listFiles();
        if (inside != null) for (File child : inside) delete(child);
        f.delete();
    }
}
