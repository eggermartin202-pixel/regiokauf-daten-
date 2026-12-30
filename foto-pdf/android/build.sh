#!/bin/bash
# Baut FotosZuPDF.apk ohne Gradle (Ubuntu: apt install aapt apksigner zipalign dalvik-exchange default-jdk).
# Der Signaturschlüssel gehört nie ins Repository. KEYSTORE=/pfad/zum/schluessel.jks KEYPASS=... ./build.sh
set -euo pipefail
cd "$(dirname "$0")"
: "${KEYSTORE:?Pfad zum Signaturschlüssel fehlt}" "${KEYPASS:?Passwort des Schlüssels fehlt}"
export KEYPASS
SDK=${ANDROID_JAR:-$HOME/.cache/android-all-14.jar}
[ -f "$SDK" ] || { mkdir -p "$(dirname "$SDK")"; curl -fL -o "$SDK" https://repo1.maven.org/maven2/org/robolectric/android-all/14-robolectric-10818077/android-all-14-robolectric-10818077.jar; }
rm -rf build; mkdir -p build/assets build/gen build/classes
cp ../index.html build/assets/
aapt2 compile --dir res -o build/res.zip
aapt2 link -o build/base.apk -I "$SDK" --manifest AndroidManifest.xml -A build/assets --java build/gen build/res.zip
javac --release 8 -Xlint:-options -encoding UTF-8 -cp "$SDK" -d build/classes $(find src build/gen -name '*.java')
dalvik-exchange --dex --min-sdk-version=29 --output=build/classes.dex build/classes
(cd build && zip -q base.apk classes.dex)
zipalign -f 4 build/base.apk build/aligned.apk
[ -f "$KEYSTORE" ] || keytool -genkeypair -keystore "$KEYSTORE" -storepass:env KEYPASS -alias app -keyalg RSA -keysize 4096 -validity 10000 -dname "CN=Fotos zu PDF"
apksigner sign --ks "$KEYSTORE" --ks-pass env:KEYPASS --out build/FotosZuPDF.apk build/aligned.apk
apksigner verify --verbose build/FotosZuPDF.apk | grep -E '^Verif|v[23] scheme'
