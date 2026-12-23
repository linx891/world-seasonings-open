"""Local integrity and search tests. No external requests."""
import csv, json, re, subprocess
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlparse
from build_index import records
root=Path(__file__).resolve().parent
files={"README.md","LICENSE-Code.txt","LICENSE-FoodOn.txt","build_index.py","verify.py","index.template.html","index.html","foodon_review_queue.csv","compound_reference_20261223_0630.tsv","reference_index.tsv","import_manifest.json"}
assert {p.name for p in root.iterdir() if p.is_file()}==files
expected=records()
html=(root/"index.html").read_text(encoding="utf-8")
m=re.search(r'<script id="data" type="application/json">(.*?)</script>',html,re.S)
assert m and json.loads(m.group(1))==expected
assert len(expected)==1159
from collections import Counter
assert Counter(r['kind'] for r in expected)=={'candidate':890,'reference':247,'identity':22}
assert Counter(r['groups'][0] for r in expected if r['kind']=='reference')=={'culinary':210,'aroma_research':37}
assert len({r['id'] for r in expected if r['kind']=='candidate'})==890
assert len({r['id'] for r in expected if r['kind']=='identity'})==22
assert all(r['name']!='Ma gen' for r in expected)
for r in expected:
    assert r["name"] and urlparse(r["url"]).scheme in ("http","https")
class Check(HTMLParser):
    def handle_starttag(self,tag,attrs):
        attrs=dict(attrs)
        assert not(any(k in attrs for k in ("src","srcset","action"))), (tag,attrs)
        assert not(tag=="link" and "href" in attrs)
Check().feed(html)
assert "connect-src 'none'" in html
script=re.findall(r'<script>(.*?)</script>',html,re.S)[0]
assert not re.search(r'\b(fetch|XMLHttpRequest|WebSocket|EventSource)\s*\(',script)
js=script+"\nconst rows="+json.dumps(expected,ensure_ascii=False)+";\n"+"""
const assert=require('node:assert/strict');
assert.equal(selectRecords(rows,'','','').length,1159);
assert.equal(selectRecords(rows,'','reference','').length,247);
assert.equal(selectRecords(rows,'','identity','').length,22);
assert.equal(selectRecords(rows,'','candidate','').length,890);
assert.ok(selectRecords(rows,'醋','candidate','vinegars').some(r=>r.name.includes('vinegar')));
assert.ok(selectRecords(rows,'CHEBI:18346','identity','').some(r=>r.name==='vanillin'));
assert.ok(selectRecords(rows,'香兰素','identity','').some(r=>r.name==='vanillin'));
assert.ok(selectRecords(rows,'墨西哥土荆芥','reference','culinary').some(r=>r.name==='Epazote'));
assert.ok(selectRecords(rows,'epazote mexico','reference','culinary').some(r=>r.name==='Epazote'));
assert.equal(selectRecords(rows,'epazote','identity','').length,0);
assert.equal(selectRecords(rows,'zzzz_nonexistent_zzzz','','').length,0);
assert.equal(selectRecords(rows,'Ma gen','reference','').filter(r=>r.name==='Ma gen').length,0);
console.log('PASS: 12 JS search/filter checks');
"""
subprocess.run(["node"],input=js,text=True,check=True)
print("PASS: file allowlist, source rows, counts, identity uniqueness, excluded conservation-sensitive record, embedding, no automatic external loading")
