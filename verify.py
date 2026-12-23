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

const search=q=>selectRecords(rows,q,'','');
for(const [english,chinese,count] of [
 ['Yunnan','云南',16], ['China','中国',35], ['India','印度',45], ['Japan','日本',10],
 ['Mexico','墨西哥',6], ['Sri Lanka','斯里兰卡',4], ['Australia','澳大利亚',11]
]){
 const en=search(english), zh=search(chinese);
 assert.equal(en.length,count,english+' expected explicit regional count');
 assert.equal(zh.length,count,chinese+' expected same explicit regional count');
 assert.deepEqual(zh,en,chinese+' and '+english+' equal matches');
}
assert.deepEqual(search('雲南'),search('Yunnan'));
assert.deepEqual(search('中國'),search('China'));
assert.deepEqual(search('中国 云南'),search('Yunnan'));
assert.deepEqual(search('  YUNNAN  '),search('云南'));
assert.ok(search('云南 pepper').length>0);
assert.deepEqual(search('云南 pepper'),search('Yunnan pepper'));
assert.deepEqual(selectRecords(rows,'云南','reference','culinary'),selectRecords(rows,'Yunnan','reference','culinary'));
assert.equal(selectRecords(rows,'云南','candidate','').length,0);
const foreignFixture=[
 {kind:'reference',name:'India ink',zh:'中国制造',synonym:'Yunnan',region:'Indiana',id:'',url:'https://example.org',groups:['culinary']},
 {kind:'reference',name:'Indian pepper',zh:'印度胡椒',synonym:'China',region:'Indian Ocean',id:'',url:'https://example.org',groups:['culinary']},
 {kind:'reference',name:'Village spice',zh:'调味品',synonym:'',region:'China/Yunnan',id:'',url:'https://example.org',groups:['culinary']}
];
assert.equal(selectRecords(foreignFixture,'India','','').length,0);
assert.equal(selectRecords(foreignFixture,'印度','','').length,0);
assert.deepEqual(selectRecords(foreignFixture,'China','','').map(r=>r.name),['Village spice']);
assert.deepEqual(selectRecords(foreignFixture,'中国','','').map(r=>r.name),['Village spice']);
assert.deepEqual(selectRecords(foreignFixture,'云南','','').map(r=>r.name),['Village spice']);
console.log('PASS: bilingual region parity, mixed terms, filters and false-match regression checks');

"""
subprocess.run(["node"],input=js,text=True,check=True)
# Exercise the generated page's actual UI handlers in Node with a minimal
# DOM double; a full browser remains a separate visual/integration check.
ui_js = """
const assert=require('node:assert/strict');
class Element {
 constructor(){this.textContent='';this.value='';this.children=[];this.events={};}
 setAttribute(name,value){this[name]=value;}
 replaceChildren(){this.children=[];}
 append(...children){this.children.push(...children);}
 addEventListener(type,callback){this.events[type]=callback;}
 dispatch(type){this.events[type]();}
}
const ids=['data','q','kind','group','notice','results','previous','next','page','lang','eyebrow','title','intro','qLabel','kindLabel','groupLabel','counts','footer'];
const elements=Object.fromEntries(ids.map(id=>[id,new Element()]));
global.document={getElementById:id=>elements[id],createElement:()=>new Element(),documentElement:new Element()};
global.Option=class extends Element {constructor(text,value){super();this.textContent=text;this.value=value;}};
"""+"\nelements.data.textContent="+json.dumps(m.group(1))+";\n"+script+"\n"+"""
elements.q.value='Yunnan';elements.q.dispatch('input');
assert.equal(elements.notice.textContent,'16 matching records');
let titles=elements.results.children.map(card=>card.children[0].children[0].textContent);
elements.q.value='云南';elements.q.dispatch('input');
assert.equal(elements.notice.textContent,'16 matching records');
assert.deepEqual(elements.results.children.map(card=>card.children[0].children[0].textContent),titles);
elements.lang.dispatch('click');
assert.equal(elements.notice.textContent,'匹配 16 条');
assert.equal(elements.results.children.length,16);
elements.q.value='印度';elements.q.dispatch('input');
assert.equal(elements.notice.textContent,'匹配 45 条');
assert.equal(elements.results.children.length,30);
elements.kind.value='candidate';elements.kind.dispatch('change');
assert.equal(elements.notice.textContent,'匹配 0 条');
assert.equal(elements.results.children.length,1);
console.log('PASS: generated page entry point, input events, rendered results, language switch and filter (DOM simulation)');
"""
subprocess.run(["node"],input=ui_js,text=True,check=True)

print("PASS: file allowlist, source rows, counts, identity uniqueness, excluded conservation-sensitive record, embedding, no automatic external loading")
