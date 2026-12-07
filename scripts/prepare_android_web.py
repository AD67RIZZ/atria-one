"""Prepare Android web assets without changing original website."""
import argparse, shutil, json, re
from pathlib import Path
p=argparse.ArgumentParser()
p.add_argument("dest",type=Path)
args=p.parse_args()
dest=args.dest
root=Path(__file__).resolve().parents[1]
dest.mkdir(parents=True,exist_ok=True)
# Only public web files; never include repository credentials or backend source.
allowed={".html",".js",".css",".json",".webmanifest",".svg",".png",".jpg",".jpeg",".webp",".woff2",".txt",".webm",".mp4"}
for f in root.iterdir():
    if f.is_file() and f.suffix in allowed and f.name not in {"sw.js","export-bridge.js"} and f.name not in {"README.txt"}:
        shutil.copy2(f,dest/f.name)
for folder in ("tools","assets","data"):
    for f in (root/folder).rglob("*"):
        if f.is_file() and not f.is_symlink() and f.suffix in allowed and not any(x.startswith(".") for x in f.relative_to(root).parts):
            target=dest/f.relative_to(root)
            target.parent.mkdir(parents=True,exist_ok=True)
            shutil.copy2(f,target)
for f in dest.rglob("*.html"):
    s=f.read_text().replace("connect-src 'self'","connect-src 'self' blob:")
    prefix="../"*len(f.relative_to(dest).parts[:-1])
    s=s.replace("</head>",f'<script src="{prefix}export-bridge.js"></script></head>',1)
    if f.name=="index.html":
        s=s.replace("Updates &amp; installation","Automatic updates").replace("New knowledge loads automatically. Tools download when opened. Your personal notes stay on this device.","Approved updates download automatically. Save your work before applying a new app version. Your notes stay on this device.")
    f.write_text(s)
f=dest/"app.js"
s=f.read_text()
start=s.index("if('serviceWorker'in navigator&&isSecureContext)")
end=s.index("let installEvent=null;",start)
s=s[:start]+"""$('offlineState').textContent='Android: built-in tools work offline. Checking approved updates…';
window.atriaNativeStatus=(message,ready)=>{ $('offlineState').textContent=message; $('newRelease').hidden=!ready; if(ready)checkKnowledgeUpdates(); };
"""+s[end:]
s=s.replace("async function checkRelease(){","async function checkRelease(){if(window.AtriaAndroid){AtriaAndroid.checkUpdates();return;}",1)
s=s.replace("$('reloadRelease').onclick=()=>location.reload();","$('reloadRelease').onclick=()=>{if(confirm('Save your work before applying the downloaded update. Reload now?'))AtriaAndroid.applyUpdate();};",1)
f.write_text(s)
