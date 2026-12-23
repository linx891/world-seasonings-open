"""Deterministically build an offline HTML view from the three supplied files."""
import csv, json
from collections import Counter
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
    data=records()
    payload=json.dumps(data,ensure_ascii=False,separators=(",",":")).replace("<","\\u003c").replace(">","\\u003e").replace("&","\\u0026")
    html=(ROOT/"index.template.html").read_text(encoding="utf-8")
    assert html.count("__RECORDS__")==1
    (ROOT/"index.html").write_text(html.replace("__RECORDS__",payload), encoding="utf-8")
    # Keep the README table in sync with built records, not fixed counts.
    counts=Counter(r["kind"] for r in data)
    domains=Counter(r["groups"][0] for r in data if r["kind"]=="reference")
    leaves=sum(r["is_leaf_in_extracted_graph"]=="1" for r in read("foodon_review_queue.csv",","))
    table=("\n| Dataset | Rows | Meaning |\n|---|---:|---|\n"
      f"| FoodOn review queue | {counts['candidate']} | Imported ontology candidates, including {leaves} leaf terms; groups overlap. Not {counts['candidate']} unique spices. |\n"
      f"| Reference-only index | {counts['reference']} | {domains['culinary']} culinary and {domains['aroma_research']} aroma-research name/region/source references; no article text or product formulations. |\n"
      f"| ChEBI identity references | {counts['identity']} | Chemical identifiers and identity notes only; not ingredient approval or sensory measurements. |\n")
    start,end="<!-- BEGIN DATA COUNTS -->","<!-- END DATA COUNTS -->"
    readme=ROOT/"README.md"
    current=readme.read_text(encoding="utf-8")
    assert current.count(start)==current.count(end)==1
    before,rest=current.split(start)
    _,after=rest.split(end)
    readme.write_text(before+start+table+end+after, encoding="utf-8")

if __name__=="__main__":
    main()
