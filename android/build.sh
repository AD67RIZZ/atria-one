#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
SDK="$ANDROID_HOME"
BT="$SDK/build-tools/35.0.0"
JAR="$SDK/platforms/android-35/android.jar"
test -f "$JAR" && test -x "$BT/aapt2"
OUT="$PWD/android-build"
mkdir -p "$OUT/assets/site" "$OUT/classes" "$OUT/dex"
cp index.html app.js reasoning.js extra-reasoning.js knowledge.js polish.css icon.svg manifest.webmanifest release.json "$OUT/assets/site/"
cp -r tools data assets "$OUT/assets/site/"
cp android/export-bridge.js "$OUT/assets/site/"
python3 - <<'PY'
from pathlib import Path
p=Path('android-build/assets/site')
for f in p.rglob('*.html'):
    s=f.read_text().replace("connect-src 'self'","connect-src 'self' blob:")
    prefix='../' if f.parent.name=='tools' else ''
    s=s.replace('</head>',f'<script src="{prefix}export-bridge.js"></script></head>',1)
    if f.name=='index.html':
        s=s.replace('Check updates','Check bundled knowledge').replace('Updates &amp; installation','Preview build')
        s=s.replace('New knowledge loads automatically. Tools download when opened. Your personal notes stay on this device.','All tools are bundled for offline use. This preview does not download live code or knowledge updates. Your personal notes stay on this device.')
    f.write_text(s)
f=p/'app.js'
s=f.read_text()
a=s.index("if('serviceWorker'in navigator&&isSecureContext)")
b=s.index("let installEvent=null;",a)
s=s[:a]+"$('offlineState').textContent='Android preview: all tools bundled. Live updates are not enabled in this build.';\n"+s[b:]
s=s.replace("v.entries.length+' published entries","v.entries.length+' bundled entries")
f.write_text(s)
PY
"$BT/aapt2" compile --dir android/res -o "$OUT/res.zip"
"$BT/aapt2" link -I "$JAR" --manifest android/AndroidManifest.xml -A "$OUT/assets" -o "$OUT/unsigned.apk" "$OUT/res.zip"
javac -source 8 -target 8 -bootclasspath "$JAR" -d "$OUT/classes" android/src/com/atriaone/preview/MainActivity.java
"$BT/d8" --min-api 26 --lib "$JAR" --output "$OUT/dex" $(find "$OUT/classes" -name '*.class')
(cd "$OUT/dex" && zip -q -j "$OUT/unsigned.apk" classes.dex)
"$BT/zipalign" -f 4 "$OUT/unsigned.apk" "$OUT/aligned.apk"
keytool -genkeypair -keystore "$OUT/preview.jks" -storepass android -keypass android -alias atria-preview -keyalg RSA -keysize 2048 -validity 365 -dname "CN=Atria One Test Build" -noprompt
"$BT/apksigner" sign --ks "$OUT/preview.jks" --ks-pass pass:android --key-pass pass:android --ks-key-alias atria-preview --out "$OUT/Atria-One-6.2-Preview.apk" "$OUT/aligned.apk"
"$BT/apksigner" verify --verbose --print-certs "$OUT/Atria-One-6.2-Preview.apk"
"$BT/aapt2" dump badging "$OUT/Atria-One-6.2-Preview.apk"
unzip -t "$OUT/Atria-One-6.2-Preview.apk" >/dev/null
sha256sum "$OUT/Atria-One-6.2-Preview.apk"
ls -lh "$OUT/Atria-One-6.2-Preview.apk"
