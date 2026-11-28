package app.daywell.personal;

import android.app.Activity;
import android.os.Bundle;
import android.os.Build;
import android.content.Context;
import android.content.Intent;
import android.content.res.Configuration;
import android.view.View;
import android.view.WindowInsets;
import android.graphics.Insets;
import android.widget.Toast;
import com.chaquo.python.Python;
import com.chaquo.python.PyObject;
import java.io.InputStream;
import java.io.OutputStream;
import java.io.ByteArrayOutputStream;
import java.nio.charset.StandardCharsets;
import java.util.Locale;

/** Android lifecycle and document picker bridge. UI and behavior live in Python. */
public class MainActivity extends Activity {
    private PyObject ui;
    private String pendingBackup;

    @Override protected void attachBaseContext(Context base) {
        Locale locale = new Locale("ar", "EG");
        Locale.setDefault(locale);
        Configuration config = new Configuration(base.getResources().getConfiguration());
        config.setLocale(locale);
        config.setLayoutDirection(locale);
        super.attachBaseContext(base.createConfigurationContext(config));
    }

    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        getWindow().getDecorView().setLayoutDirection(View.LAYOUT_DIRECTION_RTL);
        if (Build.VERSION.SDK_INT >= 30) getWindow().setDecorFitsSystemWindows(false);
        ui = Python.getInstance().getModule("daywell").callAttr("create", this);
    }

    public void mount(View root) {
        root.setLayoutDirection(View.LAYOUT_DIRECTION_RTL);
        root.setTextDirection(View.TEXT_DIRECTION_FIRST_STRONG_RTL);
        setContentView(root);
        if (Build.VERSION.SDK_INT >= 30) {
            root.setOnApplyWindowInsetsListener((v, w) -> {
                Insets sys = w.getInsets(WindowInsets.Type.systemBars() | WindowInsets.Type.displayCutout());
                Insets ime = w.getInsets(WindowInsets.Type.ime());
                v.setPadding(sys.left, sys.top, sys.right, Math.max(sys.bottom, ime.bottom));
                return w;
            });
            root.requestApplyInsets();
        }
    }

    @Override protected void onResume() {
        super.onResume();
        if (ui != null) ui.callAttr("resume");
    }

    @Override protected void onDestroy() {
        if (ui != null) { ui.callAttr("close"); ui.close(); ui = null; }
        super.onDestroy();
    }

    @Override public void onBackPressed() {
        if (ui == null || !ui.callAttr("back").toBoolean()) super.onBackPressed();
    }

    public void exportBackup(String contents) {
        pendingBackup = contents;
        Intent intent = new Intent(Intent.ACTION_CREATE_DOCUMENT);
        intent.addCategory(Intent.CATEGORY_OPENABLE);
        intent.setType("application/json");
        intent.putExtra(Intent.EXTRA_TITLE, "yomak-backup-" + new java.text.SimpleDateFormat("yyyy-MM-dd", Locale.US).format(new java.util.Date()) + ".json");
        startActivityForResult(intent, 71);
    }

    public void importBackup() {
        Intent intent = new Intent(Intent.ACTION_OPEN_DOCUMENT);
        intent.addCategory(Intent.CATEGORY_OPENABLE);
        intent.setType("*/*");
        intent.putExtra(Intent.EXTRA_MIME_TYPES, new String[]{"application/json", "text/plain", "application/octet-stream"});
        startActivityForResult(intent, 72);
    }

    @Override protected void onActivityResult(int request, int result, Intent data) {
        super.onActivityResult(request, result, data);
        if (result != RESULT_OK || data == null || data.getData() == null) return;
        try {
            if (request == 71) {
                String payload = pendingBackup != null ? pendingBackup : ui.callAttr("backup_payload").toString();
                try (OutputStream out = getContentResolver().openOutputStream(data.getData(), "wt")) {
                    if (out == null) throw new java.io.IOException();
                    out.write(payload.getBytes(StandardCharsets.UTF_8));
                }
                pendingBackup = null;
                Toast.makeText(this, "النسخة الاحتياطية اتحفظت", Toast.LENGTH_LONG).show();
            } else if (request == 72) {
                try (InputStream in = getContentResolver().openInputStream(data.getData()); ByteArrayOutputStream buffer = new ByteArrayOutputStream()) {
                    if (in == null) throw new java.io.IOException();
                    byte[] bytes = new byte[8192];
                    int length;
                    while ((length = in.read(bytes)) != -1) {
                        buffer.write(bytes, 0, length);
                        if (buffer.size() > 5000000) throw new java.io.IOException("الملف أكبر من ٥ ميجا");
                    }
                    ui.callAttr("receive_backup", new String(buffer.toByteArray(), StandardCharsets.UTF_8));
                }
            }
        } catch (Exception e) {
            android.util.Log.e("Daywell", "Backup operation failed", e);
            Toast.makeText(this, "مقدرناش نفتح الملف. جرّب مكان تاني أو اتأكد من الملف.", Toast.LENGTH_LONG).show();
        }
    }
}
