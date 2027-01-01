package local.fotozupdf;

import android.Manifest;
import android.app.Activity;
import android.content.ActivityNotFoundException;
import android.content.ClipData;
import android.content.ContentValues;
import android.content.Context;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.os.Environment;
import android.provider.MediaStore;
import android.util.Base64;
import android.view.View;
import android.view.WindowManager;
import android.view.inputmethod.EditorInfo;
import android.view.inputmethod.InputConnection;
import android.webkit.CookieManager;
import android.webkit.JavascriptInterface;
import android.webkit.PermissionRequest;
import android.webkit.RenderProcessGoneDetail;
import android.webkit.ValueCallback;
import android.webkit.WebChromeClient;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.Toast;

import java.io.ByteArrayInputStream;
import java.io.IOException;
import java.io.OutputStream;
import java.util.HashMap;

/** Zeigt die mitgelieferte index.html. Einzige Berechtigung ist die Kamera; Netzzugang hat die App nicht. */
public class MainActivity extends Activity {
    /** Wird nie aus dem Netz geladen: alles beantwortet Pages.shouldInterceptRequest. */
    static final String PAGE = "https://localhost/index.html";
    private static final int PICK = 1;
    private static final int CAMERA = 2;

    private WebView web;
    private ValueCallback<Uri[]> picked;
    private PermissionRequest cameraWish;

    @Override
    protected void onCreate(Bundle state) {
        super.onCreate(state);
        // Keine Screenshots, keine Vorschau in der App-Übersicht
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_SECURE);

        web = new PrivateWebView(this);
        WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(true);
        s.setAllowFileAccess(false);
        s.setAllowContentAccess(false);
        s.setCacheMode(WebSettings.LOAD_NO_CACHE);
        s.setGeolocationEnabled(false);
        s.setMediaPlaybackRequiresUserGesture(false);
        CookieManager.getInstance().setAcceptCookie(false);
        web.setImportantForAutofill(View.IMPORTANT_FOR_AUTOFILL_NO_EXCLUDE_DESCENDANTS);
        web.setBackgroundColor(getColor(R.color.page));
        web.setWebViewClient(new Pages());
        web.setWebChromeClient(new Chooser());
        web.addJavascriptInterface(new Bridge(), "FotoApp");
        setContentView(web);
        web.loadUrl(PAGE);
    }

    /** Eine versehentliche Zurück-Geste am Displayrand soll die Fotos nicht verwerfen. */
    @Override
    public void onBackPressed() {
        if (web == null) {
            moveTaskToBack(true);
            return;
        }
        // Offene Kamera oder offener Zuschnitt: erst nur das schließen
        web.evaluateJavascript("dispatchEvent(new Event('app-back',{cancelable:true}))", new ValueCallback<String>() {
            @Override
            public void onReceiveValue(String unhandled) {
                if (!"false".equals(unhandled)) moveTaskToBack(true);
            }
        });
    }

    /** Sobald die App nicht mehr sichtbar ist, geht die Kamera aus. */
    @Override
    protected void onStop() {
        if (web != null) web.evaluateJavascript("dispatchEvent(new Event('app-stop'))", null);
        super.onStop();
    }

    @Override
    public void onRequestPermissionsResult(int request, String[] names, int[] results) {
        if (request != CAMERA || cameraWish == null) return;
        answerCamera(cameraWish, checkSelfPermission(Manifest.permission.CAMERA) == PackageManager.PERMISSION_GRANTED);
        cameraWish = null;
    }

    private static void answerCamera(PermissionRequest r, boolean yes) {
        if (yes) r.grant(new String[] {PermissionRequest.RESOURCE_VIDEO_CAPTURE});
        else r.deny();
    }

    @Override
    protected void onDestroy() {
        if (web != null) {
            web.clearCache(true);
            web.destroy();
        }
        super.onDestroy();
    }

    @Override
    protected void onActivityResult(int request, int result, Intent data) {
        if (request != PICK || picked == null) return;
        Uri[] uris = null;
        if (result == RESULT_OK && data != null) {
            ClipData clip = data.getClipData();
            if (clip != null) {
                uris = new Uri[clip.getItemCount()];
                for (int i = 0; i < uris.length; i++) uris[i] = clip.getItemAt(i).getUri();
            } else if (data.getData() != null) {
                uris = new Uri[] {data.getData()};
            }
        }
        picked.onReceiveValue(uris);
        picked = null;
    }

    /** Sagt der Tastatur, dass sie Eingaben (etwa das Passwort) nicht lernen soll. */
    private static class PrivateWebView extends WebView {
        PrivateWebView(Context c) {
            super(c);
        }

        @Override
        public InputConnection onCreateInputConnection(EditorInfo info) {
            InputConnection c = super.onCreateInputConnection(info);
            info.imeOptions |= EditorInfo.IME_FLAG_NO_PERSONALIZED_LEARNING;
            return c;
        }
    }

    class Pages extends WebViewClient {
        @Override
        public WebResourceResponse shouldInterceptRequest(WebView v, WebResourceRequest r) {
            if ("GET".equals(r.getMethod()) && PAGE.equals(r.getUrl().toString())) {
                try {
                    return new WebResourceResponse("text/html", "utf-8", getAssets().open("index.html"));
                } catch (IOException e) {
                    // fällt durch zur leeren Antwort
                }
            }
            return new WebResourceResponse("text/plain", "utf-8", 403, "Forbidden",
                    new HashMap<String, String>(), new ByteArrayInputStream(new byte[0]));
        }

        @Override
        public boolean shouldOverrideUrlLoading(WebView v, WebResourceRequest r) {
            return true;
        }

        @Override
        public boolean onRenderProcessGone(WebView v, RenderProcessGoneDetail d) {
            Toast.makeText(MainActivity.this, "Zu wenig Speicher. Bitte mit weniger Fotos versuchen.", Toast.LENGTH_LONG).show();
            v.destroy();
            web = null;
            recreate();
            return true;
        }
    }

    class Chooser extends WebChromeClient {
        /** Nur die eigene Seite, nur das Kamerabild, nie das Mikrofon. */
        @Override
        public void onPermissionRequest(PermissionRequest r) {
            String[] wants = r.getResources();
            if (!"localhost".equals(r.getOrigin().getHost()) || wants.length != 1
                    || !PermissionRequest.RESOURCE_VIDEO_CAPTURE.equals(wants[0])) {
                r.deny();
            } else if (checkSelfPermission(Manifest.permission.CAMERA) == PackageManager.PERMISSION_GRANTED) {
                answerCamera(r, true);
            } else {
                if (cameraWish != null) cameraWish.deny();
                cameraWish = r;
                requestPermissions(new String[] {Manifest.permission.CAMERA}, CAMERA);
            }
        }

        @Override
        public void onPermissionRequestCanceled(PermissionRequest r) {
            if (r == cameraWish) cameraWish = null;
        }

        @Override
        public boolean onShowFileChooser(WebView v, ValueCallback<Uri[]> done, FileChooserParams p) {
            if (picked != null) picked.onReceiveValue(null);
            picked = done;
            Intent i;
            if (Build.VERSION.SDK_INT >= 33) {
                // Android-Fotoauswahl: die App sieht nur die angetippten Fotos
                i = new Intent(MediaStore.ACTION_PICK_IMAGES);
                i.putExtra(MediaStore.EXTRA_PICK_IMAGES_MAX, Math.min(100, MediaStore.getPickImagesMaxLimit()));
            } else {
                i = new Intent(Intent.ACTION_GET_CONTENT);
                i.addCategory(Intent.CATEGORY_OPENABLE);
                i.putExtra(Intent.EXTRA_ALLOW_MULTIPLE, true);
            }
            i.setType("image/*");
            try {
                startActivityForResult(i, PICK);
            } catch (ActivityNotFoundException e) {
                picked = null;
                done.onReceiveValue(null);
            }
            return true;
        }
    }

    /** Von der Seite aufrufbar: schreibt ein PDF nach „Downloads“ und gibt es auf Knopfdruck weiter. */
    class Bridge {
        private Uri current;
        private Uri last;
        private OutputStream out;

        @JavascriptInterface
        public synchronized boolean begin(String name) {
            cancel();
            last = null;
            ContentValues v = new ContentValues();
            v.put(MediaStore.MediaColumns.DISPLAY_NAME, name);
            v.put(MediaStore.MediaColumns.MIME_TYPE, "application/pdf");
            v.put(MediaStore.MediaColumns.RELATIVE_PATH, Environment.DIRECTORY_DOWNLOADS);
            v.put(MediaStore.MediaColumns.IS_PENDING, 1);
            try {
                current = getContentResolver().insert(MediaStore.Downloads.EXTERNAL_CONTENT_URI, v);
                if (current != null) out = getContentResolver().openOutputStream(current);
            } catch (IOException | RuntimeException e) {
                out = null;
            }
            if (out == null) cancel();
            return out != null;
        }

        @JavascriptInterface
        public synchronized boolean chunk(String base64) {
            if (out == null) return false;
            try {
                out.write(Base64.decode(base64, Base64.DEFAULT));
                return true;
            } catch (IOException | RuntimeException e) {
                return false;
            }
        }

        @JavascriptInterface
        public synchronized boolean finish() {
            if (out == null) return false;
            try {
                out.close();
                out = null;
                ContentValues v = new ContentValues();
                v.put(MediaStore.MediaColumns.IS_PENDING, 0);
                if (getContentResolver().update(current, v, null, null) != 1) return false;
                last = current;
                current = null;
                return true;
            } catch (IOException | RuntimeException e) {
                return false;
            }
        }

        /** Entfernt ein halb geschriebenes PDF. Fertige PDFs bleiben unberührt. */
        @JavascriptInterface
        public synchronized void cancel() {
            try {
                if (out != null) out.close();
            } catch (IOException e) {
                // wird ohnehin gelöscht
            }
            out = null;
            try {
                if (current != null) getContentResolver().delete(current, null, null);
            } catch (RuntimeException e) {
                // unfertige Einträge räumt Android selbst auf
            }
            current = null;
        }

        @JavascriptInterface
        public synchronized boolean share() {
            if (last == null) return false;
            Intent i = new Intent(Intent.ACTION_SEND).setType("application/pdf").putExtra(Intent.EXTRA_STREAM, last);
            i.setClipData(ClipData.newRawUri("", last));
            return start(i);
        }

        @JavascriptInterface
        public synchronized boolean open() {
            if (last == null) return false;
            return start(new Intent(Intent.ACTION_VIEW).setDataAndType(last, "application/pdf"));
        }

        private boolean start(Intent i) {
            i.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION);
            try {
                startActivity(Intent.createChooser(i, null).addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION));
                return true;
            } catch (ActivityNotFoundException e) {
                return false;
            }
        }
    }
}
