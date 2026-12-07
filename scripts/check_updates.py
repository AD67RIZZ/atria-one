import json
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit

def validate(doc):
    assert doc['format']=='atria-knowledge-update-v1'
    date.fromisoformat(doc['updated'])
    assert isinstance(doc['entries'],list) and len(doc['entries'])<=10000
    seen=set()
    for e in doc['entries']:
        for k,lim in [('title',160),('keywords',1000),('body',5000),('source',1000)]:
            assert isinstance(e[k],str) and 0<len(e[k].strip())<=lim, k
        u=urlsplit(e['source'])
        assert u.scheme=='https' and u.hostname and not u.username and not u.password
        date.fromisoformat(e['verified'])
        k=e['title'].strip().casefold()
        assert k not in seen, f'Duplicate title: {k}'
        seen.add(k)
    return len(seen)

if __name__=='__main__':
    p=Path(__file__).resolve().parents[1]/'data/knowledge.json'
    assert p.stat().st_size<=20_000_000
    print(f'Validated {validate(json.loads(p.read_text()))} update entries. Source URLs and dates checked for format only; accuracy requires research review.')
