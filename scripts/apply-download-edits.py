from pathlib import Path
import gzip,json
edits=json.loads(gzip.decompress(Path("v7-download-edits.gz").read_bytes()))
for filename,ops in edits.items():
    p=Path(filename)
    s=p.read_text() if p.exists() else ""
    for i,j,value in reversed(ops):
        s=s[:i]+value+s[j:]
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(s)
