#!/bin/bash
# Baut FotosZuPDF.apk ohne Gradle (Ubuntu: apt install aapt apksigner default-jdk nodejs npm; pip install zopfli).
# Der Signaturschlüssel gehört nie ins Repository. KEYSTORE=/pfad/zum/schluessel.jks KEYPASS=... ./build.sh
set -euo pipefail
cd "$(dirname "$0")"
: "${KEYSTORE:?Pfad zum Signaturschlüssel fehlt}" "${KEYPASS:?Passwort des Schlüssels fehlt}"
export KEYPASS
SDK=${ANDROID_JAR:-$HOME/.cache/android-all-14.jar}
[ -f "$SDK" ] || { mkdir -p "$(dirname "$SDK")"; curl -fL -o "$SDK" https://repo1.maven.org/maven2/org/robolectric/android-all/14-robolectric-10818077/android-all-14-robolectric-10818077.jar; }
R8=${R8_JAR:-$HOME/.cache/r8-8.13.25.jar}
[ -f "$R8" ] || curl -fL -o "$R8" https://dl.google.com/android/maven2/com/android/tools/r8/8.13.25/r8-8.13.25.jar
[ -d node_modules ] || npm ci
rm -rf build; mkdir -p build/assets build/gen build/classes
python3 minify.py build/assets/index.html
aapt2 compile --dir res -o build/res.zip
aapt2 link -o build/base.apk -I "$SDK" --manifest AndroidManifest.xml -A build/assets --java build/gen build/res.zip
javac -g:none --release 8 -Xlint:-options -encoding UTF-8 -cp "$SDK" -d build/classes $(find src build/gen -name '*.java')
(cd build/classes && jar cf ../classes.jar .)
java -cp "$R8" com.android.tools.r8.R8 --release --min-api 29 --lib "$SDK" --lib "$(dirname "$(dirname "$(readlink -f "$(command -v javac)")")")" --pg-conf r8.pro --output build build/classes.jar
aapt2 optimize --collapse-resource-names --shorten-resource-paths -o build/small.apk build/base.apk
python3 pack.py build/small.apk build/classes.dex build/aligned.apk
[ -f "$KEYSTORE" ] || keytool -genkeypair -keystore "$KEYSTORE" -storepass:env KEYPASS -alias app -keyalg EC -groupname secp256r1 -validity 10000 -dname "CN=Fotos zu PDF"
apksigner sign --v1-signing-enabled false --v2-signing-enabled false --v3-signing-enabled true --v4-signing-enabled false --ks "$KEYSTORE" --ks-pass env:KEYPASS --out build/FotosZuPDF.apk build/aligned.apk
apksigner verify --verbose build/FotosZuPDF.apk | grep -E '^Verif|v[23] scheme'
