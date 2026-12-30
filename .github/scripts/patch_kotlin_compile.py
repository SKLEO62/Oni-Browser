#!/usr/bin/env python3
"""Apply narrowly-scoped source compatibility fixes for the pinned GeckoView API."""
from pathlib import Path

path = Path("app/src/main/java/com/oni/browser/MainActivity.kt")
source = path.read_text(encoding="utf-8")

replacements = [
    ("singleLine = true", "setSingleLine(true)"),
    ("background = surface" + chr(10), "setBackgroundColor(surface)" + chr(10)),
    ("textIsSelectable = true", "setTextIsSelectable(true)"),
    ('${error.localizedMessage ?: "неизвестная ошибка"}', '${error?.localizedMessage ?: "неизвестная ошибка"}'),
    ('${error.localizedMessage ?: "ошибка"}', '${error?.localizedMessage ?: "ошибка"}'),
    ('${error.localizedMessage ?: "ошибка движка"}', '${error?.localizedMessage ?: "ошибка движка"}'),
    ('${error.localizedMessage ?: "ошибка GeckoView"}', '${error?.localizedMessage ?: "ошибка GeckoView"}'),
    ('${error.localizedMessage ?: ""}', '${error?.localizedMessage ?: ""}'),
    ("permissions.forEach { permission ->", "permissions.orEmpty().forEach { permission ->"),
    ("loadedPermissions = permissions.toList()", "loadedPermissions = permissions.orEmpty().toList()"),
    ("if (extensions.isEmpty())", "if (extensions.isNullOrEmpty())"),
    ("extensions.forEach { extension ->", "extensions.orEmpty().forEach { extension ->"),
    ("val cleaned = articleText.trim()", "val cleaned = articleText.orEmpty().trim()"),
    ('val sourceLanguage = metadata.language.trim().ifBlank { "" }', "val sourceLanguage = metadata?.language?.trim().orEmpty()"),
    ("confirmAndTranslate(tab, sourceLanguage, targetLanguage, bytes)", "confirmAndTranslate(tab, sourceLanguage, targetLanguage, bytes ?: -1L)"),
    ('        targetSdk = 36', '        targetSdk = 36' + chr(10) + '        ndk { abiFilters.add("arm64-v8a") }'),
]

for old, new in replacements:
    source = source.replace(old, new)

old = """                // The built-in blocker should protect private tabs too; GeckoView keeps
                // this opt-in explicit for each WebExtension.
                runtime.webExtensionController.setAllowedInPrivateBrowsing(extension, true).accept("""
new = """                // The built-in blocker should protect private tabs too; GeckoView keeps
                // this opt-in explicit for each WebExtension.
                if (extension == null) {
                    runOnUiThread { Toast.makeText(this, "ONI AdBlock не вернул объект расширения.", Toast.LENGTH_LONG).show() }
                    return@accept
                }
                runtime.webExtensionController.setAllowedInPrivateBrowsing(extension, true).accept("""
if old in source:
    source = source.replace(old, new, 1)

old = """            { extension -> runOnUiThread { Toast.makeText(this, "Установлено: ${extension.metaData.name ?: extension.id}", Toast.LENGTH_LONG).show(); showExtensions() } },"""
new = """            { extension -> runOnUiThread {
                val installedName = extension?.let { it.metaData.name ?: it.id } ?: "расширение"
                Toast.makeText(this, "Установлено: $installedName", Toast.LENGTH_LONG).show()
                showExtensions()
            } },"""
if old in source:
    source = source.replace(old, new, 1)

build_file = Path("app/build.gradle.kts")
build_source = build_file.read_text(encoding="utf-8")
release_old = '        release {' + chr(10) + '            isMinifyEnabled = false'
release_new = '        release {' + chr(10) + '            signingConfig = signingConfigs.getByName("debug")' + chr(10) + '            isMinifyEnabled = false'
if release_old in build_source:
    build_source = build_source.replace(release_old, release_new, 1)
build_file.write_text(build_source, encoding="utf-8")

path.write_text(source, encoding="utf-8")
print("Applied Kotlin/Android/GeckoView source compatibility edits.")
