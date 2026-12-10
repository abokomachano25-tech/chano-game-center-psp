#!/usr/bin/env python3
from pathlib import Path
import sys

project = Path(sys.argv[1])
settings_file = project / "app/src/main/kotlin/com/chano/gamecenter/settings/ChanoSettings.kt"
main_file = project / "app/src/main/kotlin/com/chano/gamecenter/MainActivity.kt"
for f in (settings_file, main_file):
    if not f.is_file():
        raise SystemExit(f"Missing expected Android source: {f}")

s = settings_file.read_text(encoding="utf-8")
if "fun hasSharedStorageAccess(ctx: Context)" not in s:
    s = s.replace(
        "import android.content.SharedPreferences\n",
        "import android.content.SharedPreferences\nimport android.content.pm.PackageManager\nimport android.os.Build\nimport android.os.Environment\n", 1
    )
    old = '''    /** Dossier « memory stick » du moteur : Android/data/com.chano.gamecenter/files (PSP/SAVEDATA, PSP/PPSSPP_STATE...). */
    fun memstickDir(ctx: Context): File = ctx.getExternalFilesDir(null) ?: ctx.filesDir
'''
    new = '''    /** Utilise le dossier partagé ISO pour que les sauvegardes restent après désinstallation. */
    fun hasSharedStorageAccess(ctx: Context): Boolean =
        if (Build.VERSION.SDK_INT >= 30) Environment.isExternalStorageManager()
        else ctx.checkCallingOrSelfPermission(android.Manifest.permission.WRITE_EXTERNAL_STORAGE) ==
            PackageManager.PERMISSION_GRANTED

    fun memstickDir(ctx: Context): File =
        if (hasSharedStorageAccess(ctx)) File(Environment.getExternalStorageDirectory(), "ISO")
        else (ctx.getExternalFilesDir(null) ?: ctx.filesDir)

    private fun mergeMissing(source: File, destination: File) {
        if (!source.exists()) return
        if (source.isDirectory) {
            destination.mkdirs()
            source.listFiles()?.forEach { mergeMissing(it, File(destination, it.name)) }
        } else if (!destination.exists()) {
            destination.parentFile?.mkdirs()
            source.inputStream().use { input ->
                destination.outputStream().use { output -> input.copyTo(output) }
            }
        }
    }

    private fun migrateOldSaves(ctx: Context, newMemstick: File) {
        val oldMemstick = ctx.getExternalFilesDir(null) ?: ctx.filesDir
        if (oldMemstick.canonicalFile == newMemstick.canonicalFile) return
        val oldPsp = File(oldMemstick, "PSP")
        if (oldPsp.exists()) mergeMissing(oldPsp, File(newMemstick, "PSP"))
    }
'''
    if old not in s:
        raise SystemExit("Original PPSSPP storage path not found; refusing unsafe patch.")
    s = s.replace(old, new, 1)
    old2 = '''        val mem = memstickDir(ctx)
        File(ctx.filesDir, "memstick_dir.txt").writeText(mem.absolutePath)
        for (d in listOf("PSP/SYSTEM", "PSP/SAVEDATA", "PSP/PPSSPP_STATE", "PSP/GAME", "ISO")) File(mem, d).mkdirs()
'''
    new2 = '''        val mem = memstickDir(ctx)
        if (hasSharedStorageAccess(ctx)) migrateOldSaves(ctx, mem)
        File(ctx.filesDir, "memstick_dir.txt").writeText(mem.absolutePath)
        for (d in listOf(
            "PSP/SYSTEM", "PSP/SAVEDATA", "PSP/PPSSPP_STATE", "PSP/GAME",
            "PSP/CHEATS", "PSP/PLUGINS", "PSP/TEXTURES", "ISO"
        )) File(mem, d).mkdirs()
'''
    if old2 not in s:
        raise SystemExit("Original PPSSPP directory initialization not found.")
    s = s.replace(old2, new2, 1)
    settings_file.write_text(s, encoding="utf-8")
    print("Persistent PSP storage enabled at shared ISO/PSP; old saves are merged without overwriting.")

m = main_file.read_text(encoding="utf-8")
oldrow = '''        row("Ajouter un dossier de jeux (sélecteur Android)", "") { pickFolder() }
        row("Autoriser l'accès aux fichiers (ISO sur stockage / USB)",
            if (GameScanner.hasAllFilesAccess(this)) "Accordé" else "Non accordé") { requestAllFiles() }
'''
newrow = '''        row("Sauvegardes dans ISO/PSP (conservées après désinstallation)",
            if (ChanoSettings.hasSharedStorageAccess(this)) "Activé" else "Autorisation requise") { requestAllFiles() }
        row("Ajouter un dossier de jeux (sélecteur Android)", "") { pickFolder() }
        row("Autoriser l'accès aux fichiers (ISO sur stockage / USB)",
            if (GameScanner.hasAllFilesAccess(this)) "Accordé" else "Non accordé") { requestAllFiles() }
'''
if newrow not in m:
    if oldrow not in m:
        raise SystemExit("Original storage settings rows not found.")
    m = m.replace(oldrow, newrow, 1)
    main_file.write_text(m, encoding="utf-8")
    print("Added storage permission status to settings.")
else:
    print("Storage settings already patched.")
