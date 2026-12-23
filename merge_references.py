"""Merge explicit reference-only candidate TSVs into this copied expansion index.
No network access. Refuse malformed rows; skip exact normalized duplicate names.
Never use this script to merge private data or to alter the original index.
"""
import argparse, csv, unicodedata
from collections import Counter
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent
FIELDS = ["domain", "name_en", "name_zh", "region", "source_url", "scope"]
SCOPE = "reference_only_no_reuse_or_safety_clearance"

def normalize_name(s):
    s = unicodedata.normalize("NFKD", s.casefold())
    return " ".join("".join(c for c in s if not unicodedata.combining(c)).split())

def read_rows(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f, delimiter="\t")
        if reader.fieldnames != FIELDS:
            raise ValueError(f"Wrong TSV columns: {path.name}")
        rows=list(reader)
    for r in rows:
        if set(r)!=set(FIELDS) or any(v is None or "\n" in v or "\r" in v or "\t" in v for v in r.values()):
            raise ValueError(f"Bad row: {path.name}")
        if r["domain"] not in {"culinary","aroma_research"} or r["scope"]!=SCOPE:
            raise ValueError(f"Wrong domain or scope: {path.name}")
        if not r["name_en"].strip():
            raise ValueError(f"Missing name: {path.name}")
        u=urlsplit(r["source_url"])
        if u.scheme not in {"http","https"} or not u.hostname or u.username or u.password:
            raise ValueError(f"Unsafe source: {path.name}")
    return rows

def merge(candidate_paths):
    target=ROOT/"reference_index.tsv"
    rows=read_rows(target)
    seen={normalize_name(r["name_en"]) for r in rows}
    if len(seen)!=len(rows):
        raise ValueError("Existing input contains duplicate normalized names")
    summary=[]
    for path in candidate_paths:
        candidates=read_rows(path)
        added=0
        skipped=[]
        for record in candidates:
            if not record["region"].strip() or not record["name_zh"].strip():
                raise ValueError(f"No region on candidate: {record['name_en']}")
            key=normalize_name(record["name_en"])
            if key in seen:
                skipped.append(record["name_en"])
                continue
            rows.append(record)
            seen.add(key)
            added+=1
        summary.append((path.name, len(candidates), added, skipped))
    temporary=target.with_suffix(".tmp")
    with temporary.open("w", encoding="utf-8", newline="") as f:
        writer=csv.DictWriter(f, fieldnames=FIELDS, delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    temporary.replace(target)
    for name,count,added,skipped in summary:
        print(f"{name}: {count} candidates; {added} added; {len(skipped)} skipped: {skipped}")
    print(f"References total: {len(rows)}",dict(Counter(r['domain'] for r in rows)))

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("candidate_tsv", nargs="+", type=Path)
    merge(parser.parse_args().candidate_tsv)
