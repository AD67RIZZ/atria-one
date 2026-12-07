#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
SDK="$ANDROID_HOME"
BT="$SDK/build-tools/35.0.0"
JAR="$SDK/platforms/android-35/android.jar"
test -f "$JAR" && test -x "$BT/aapt2"
OUT="$PWD/android-build"
mkdir -p "$OUT/assets/site" "$OUT/classes" "$OUT/dex"
python3 scripts/prepare_android_web.py "$OUT/assets/site"
cp android/export-bridge.js "$OUT/assets/site/"
mkdir -p "$OUT/updater-test"
javac -d "$OUT/updater-test" android/src/com/atriaone/preview/WebUpdates.java android/test/UpdateTest.java
java -cp "$OUT/updater-test" com.atriaone.syncpreview.UpdateTest
"$BT/aapt2" compile --dir android/res -o "$OUT/res.zip"
"$BT/aapt2" link -I "$JAR" --manifest android/AndroidManifest.xml -A "$OUT/assets" -o "$OUT/unsigned.apk" "$OUT/res.zip"
javac -source 8 -target 8 -classpath "$JAR" -d "$OUT/classes" android/src/com/atriaone/preview/MainActivity.java android/src/com/atriaone/preview/WebUpdates.java
"$BT/d8" --min-api 26 --lib "$JAR" --output "$OUT/dex" $(find "$OUT/classes" -name '*.class')
(cd "$OUT/dex" && zip -q -j "$OUT/unsigned.apk" classes.dex)
"$BT/zipalign" -f 4 "$OUT/unsigned.apk" "$OUT/aligned.apk"
keytool -genkeypair -keystore "$OUT/preview.jks" -storepass android -keypass android -alias atria-preview -keyalg RSA -keysize 2048 -validity 365 -dname "CN=Atria One Test Build" -noprompt
"$BT/apksigner" sign --ks "$OUT/preview.jks" --ks-pass pass:android --key-pass pass:android --ks-key-alias atria-preview --out "$OUT/Atria-One-6.2-Sync-Preview.apk" "$OUT/aligned.apk"
"$BT/apksigner" verify --verbose --print-certs "$OUT/Atria-One-6.2-Sync-Preview.apk"
"$BT/aapt2" dump badging "$OUT/Atria-One-6.2-Sync-Preview.apk"
unzip -t "$OUT/Atria-One-6.2-Sync-Preview.apk" >/dev/null
sha256sum "$OUT/Atria-One-6.2-Sync-Preview.apk"
ls -lh "$OUT/Atria-One-6.2-Sync-Preview.apk"
