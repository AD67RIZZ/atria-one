from pathlib import Path
import json, re, subprocess
root=Path(__file__).resolve().parents[1]
js=list(root.rglob('*.js'))
for p in js:
    subprocess.run(['node','--check',str(p)],check=True)
html=(root/'index.html').read_text()
assert 'id="bundle"' not in html and 'Content-Security-Policy' in html
assert 'unsafe-eval' not in html and "script-src 'self'" in html
assert len(re.findall(r'class="app-card',html))>=13
for path in ['sentinel','neuro','replay','physix','orchestra','utility']:
    s=(root/'tools'/f'{path}.html').read_text()
    assert 'Content-Security-Policy' in s and not re.search(r'<script>',s)
    for src in re.findall(r'<script src="([^"]+)"',s):
        assert (root/'tools'/src).is_file()
assert json.loads((root/'release.json').read_text())['version']=='6.0.0'
assert json.loads((root/'manifest.webmanifest').read_text())['start_url']=='./'
print(f'Syntax checked {len(js)} JavaScript files and verified 13 searchable tool cards.')
