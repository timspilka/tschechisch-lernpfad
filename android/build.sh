#!/bin/bash
# Builds and signs the APK with the plain Android tools, without Gradle:
#   aapt2 (resources, manifest, assets) -> javac -> dx -> zipalign -> apksigner
# On Debian/Ubuntu: apt install aapt apksigner zipalign dalvik-exchange android-sdk-platform-23 default-jdk-headless
# Needs assets/index.html (python3 mkasset.py) and a keystore:  KS=my.keystore KSPASS=... ./build.sh
set -euo pipefail
cd "$(dirname "$0")"
VC=${VC:-1}; VN=${VN:-1.0}; OUT=${OUT:-build/Linka-C-Tschechisch-$VN.apk}
JAR=${ANDROID_JAR:-/usr/lib/android-sdk/platforms/android-23/android.jar}
DX=${DX:-/usr/lib/android-sdk/build-tools/debian/dx}
KS=${KS:?path of the keystore}; KSPASS=${KSPASS:?keystore password}; ALIAS=${ALIAS:-linkac}
test -s assets/index.html || { echo "assets/index.html is missing: run mkasset.py first"; exit 1; }
rm -rf build/res build/classes build/dex build/base.apk build/unaligned.apk; mkdir -p build/res build/classes build/dex
aapt2 compile --dir res -o build/res/res.zip
aapt2 link -o build/base.apk -I "$JAR" --manifest AndroidManifest.xml -A assets \
  --min-sdk-version 24 --target-sdk-version 34 --version-code "$VC" --version-name "$VN" build/res/res.zip
javac -nowarn -Xlint:-options -source 8 -target 8 -bootclasspath "$JAR" -d build/classes $(find src -name '*.java')
"$DX" --dex --min-sdk-version=24 --output=build/dex/classes.dex build/classes
cp build/base.apk build/unaligned.apk
(cd build/dex && zip -q -X ../unaligned.apk classes.dex)
rm -f "$OUT"; zipalign -p 4 build/unaligned.apk "$OUT"
apksigner sign --ks "$KS" --ks-key-alias "$ALIAS" --ks-pass "pass:$KSPASS" --key-pass "pass:$KSPASS" \
  --v1-signing-enabled true --v2-signing-enabled true --v3-signing-enabled true "$OUT"
rm -f "$OUT.idsig"
echo "built $OUT ($(du -h "$OUT" | cut -f1))"
