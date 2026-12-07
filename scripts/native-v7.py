from pathlib import Path
for filename in ("android/AndroidManifest.xml","android/build.gradle.kts","android/src/com/atriaone/preview/WebUpdates.java"):
    p=Path(filename)
    s=p.read_text().replace("6.9.0","7.0.0").replace("60900","70000")
    if filename.endswith("AndroidManifest.xml"):
        s=s.replace("@drawable/atria_logo_new","@drawable/atria_icon").replace("Atria One Review","Atria One V7 Beta")
    p.write_text(s)
p=Path("android/src/com/atriaone/preview/ResearchHost.java")
p.write_text(p.read_text().replace("AtriaOne/6.9","AtriaOne/7.0"))
