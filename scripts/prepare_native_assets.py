import sys
from pathlib import Path
p=Path(sys.argv[1])/'site';p.mkdir(parents=True,exist_ok=True)
(p/'index.html').write_text('<html><body>Native compilation only. Complete verified application assets must be packaged before distribution.</body></html>')
