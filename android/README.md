# Android-App

Hülle für «Linka Č»: eine WebView, die `assets/index.html` zeigt. Das ist die Website als eine einzige Datei, mit Schriften und allen Aufnahmen, also offline. Die App braucht kein Netzwerk und keine Berechtigungen.

    npm i @fontsource-variable/unbounded @fontsource-variable/archivo
    python3 mkasset.py                      # erzeugt assets/index.html
    KS=mein.keystore KSPASS=… ./build.sh    # erzeugt build/Linka-C-Tschechisch-1.0.apk

Werkzeuge unter Debian/Ubuntu: `apt install aapt apksigner zipalign dalvik-exchange android-sdk-platform-23 default-jdk-headless`

- Paket `io.github.timspilka.tschechisch`, minSdk 24, targetSdk 34
- Die Zurück-Taste fragt die Seite (`window.__back`): eine Ebene nach oben, auf der Startseite schliesst die App.
- Der Lernstand liegt im Speicher der WebView. Zwischen Website, Claude und App wandert er über «Lernstand übertragen».
- Ein Update lässt sich nur über die installierte App spielen, wenn es mit demselben Schlüssel signiert ist.
