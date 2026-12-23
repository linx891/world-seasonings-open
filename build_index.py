"""Deterministically build an offline HTML view from the three supplied files."""
import csv, json
from pathlib import Path
from urllib.parse import urlparse
ROOT = Path(__file__).resolve().parent

def read(name, delimiter):
    with (ROOT/name).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f, delimiter=delimiter))

def safe_url(url):
    u=urlparse(url)
    if u.scheme not in {"https","http"} or not u.netloc or u.username or u.password:
        raise ValueError(f"Unexpected URL: {url}")
    return url

def records():
    out=[]
    for r in read("foodon_review_queue.csv", ","):
        out.append(dict(kind="candidate", name=r["source_label_en"], zh="", synonym=r["source_synonyms"], region="", groups=[g.strip() for g in r["candidate_groups"].split("|")], id=r["source_id"], url=safe_url(r["source_url"])))
    for r in read("reference_index.tsv", "\t"):
        out.append(dict(kind="reference", name=r["name_en"], zh=r["name_zh"], synonym="", region=r["region"], groups=[r["domain"]], id="", url=safe_url(r["source_url"])))
    for r in read("compound_reference_20261223_0630.tsv", "\t"):
        out.append(dict(kind="identity", name=r["name"], zh="", synonym=r["inchikey"], region="", groups=["chemical_identity"], id=r["chebi_id"], url=safe_url(r["source_url"])))
    return out

def main():
    payload=json.dumps(records(),ensure_ascii=False,separators=(",",":")).replace("<","\\u003c").replace(">","\\u003e").replace("&","\\u0026")
    html=(ROOT/"index.template.html").read_text(encoding="utf-8")
    assert html.count("__RECORDS__")==1
    (ROOT/"index.html").write_text(html.replace("__RECORDS__",payload), encoding="utf-8")

if __name__=="__main__":
    main()
