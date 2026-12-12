"""
04_declared_vs_populated.py
---------------------------
For every declared relationship in relationships.csv (from,field,to,cardinality - the model-level
FK map supplied by the user), measure in the staging dump:
  - docs_in_source : documents in the source collection
  - populated      : documents where the field holds at least one non-null value
  - resolved       : documents where at least one value exists as _id in the target collection
  - fill_pct / resolve_pct (resolve_pct is over populated docs)

Model -> collection mapping uses Mongoose's default pluralisation (lowercase + s / ies / es),
with explicit overrides below. Unmapped models are reported, not guessed.

Outputs:
  - data/profile/declared_vs_populated.csv
  - docs/data_dictionary/RELATIONSHIPS_COVERAGE.md   (safe for git: counts only)

Usage:
  .venv/bin/python scripts/04_declared_vs_populated.py
"""
import csv
import os

from bson import ObjectId
from pymongo import MongoClient

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REL = os.path.join(ROOT, "relationships.csv")
URI = os.environ.get("MONGO_URI", "mongodb://localhost:27017")
DB = os.environ.get("MONGO_DB", "truestates_staging")
SUFFIX = "" if DB == "truestates_staging" else f"__{DB}"          # never overwrite staging outputs
OUT_CSV = os.path.join(ROOT, "data", "profile", f"declared_vs_populated{SUFFIX}.csv")
OUT_MD = os.path.join(ROOT, "docs", "data_dictionary", f"RELATIONSHIPS_COVERAGE{SUFFIX}.md")

OVERRIDES = {
    "Location": "locationnodes",  # declared as 'Location' on Requirement/ExchangeListing; only locationnodes exists
}

PRD_CORE = {"Lead", "Unit", "Opportunity", "SalesOrder", "Activity", "Appointment", "UnitEvent", "Project",
            "Wishlist", "Offer", "Requirement", "DealMatch", "Contact", "Account", "Commission", "ExchangeListing",
            "Developer", "LocationNode", "ListingAppearanceEvent", "Task", "ICMTransaction", "KpiTarget", "User"}
NOISE = ("createdBy", "lastModifiedBy", "updatedBy", "deletedBy", "approvedBy", "capturedBy", "readBy", "history.by", "resolvedBy")


def pluralise(model):
    m = model.lower()
    if m.endswith("y") and m[-2] not in "aeiou":
        return m[:-1] + "ies"
    if m.endswith(("s", "x", "ch", "sh")):
        return m + "es"
    return m + "s"


def values_at(doc, path):
    cur = [doc]
    for part in path.split("."):
        nxt = []
        for c in cur:
            if isinstance(c, list):
                for x in c:
                    if isinstance(x, dict) and part in x:
                        nxt.append(x[part])
            elif isinstance(c, dict) and part in c:
                nxt.append(c[part])
        cur = nxt
    out = []
    for c in cur:
        if isinstance(c, list):
            out.extend(x for x in c if x is not None)
        elif c is not None:
            out.append(c)
    return out


def as_oid(v):
    if isinstance(v, ObjectId):
        return v
    if isinstance(v, str) and len(v) == 24:
        try:
            return ObjectId(v)
        except Exception:
            return None
    if isinstance(v, dict) and "_id" in v:
        return as_oid(v["_id"])
    return None


def main():
    db = MongoClient(URI, datetime_conversion="DATETIME_AUTO")[DB]
    existing = set(db.list_collection_names())

    def coll_for(model):
        c = OVERRIDES.get(model) or pluralise(model)
        return c if c in existing else None

    rows = list(csv.DictReader(open(REL)))
    id_cache, doc_cache, out = {}, {}, []
    for r in rows:
        src, tgt = coll_for(r["from"]), coll_for(r["to"])
        rec = {**r, "src_collection": src or "", "tgt_collection": tgt or "", "docs_in_source": 0,
               "populated": 0, "resolved": 0, "fill_pct": "", "resolve_pct": "", "status": ""}
        if not src:
            rec["status"] = "source model has no collection in dump"
            out.append(rec)
            continue
        if src not in doc_cache:
            doc_cache[src] = list(db[src].find({}))
        docs = doc_cache[src]
        rec["docs_in_source"] = len(docs)
        if tgt and tgt not in id_cache:
            id_cache[tgt] = {d["_id"] for d in db[tgt].find({}, {"_id": 1})}
        tids = id_cache.get(tgt, set())
        pop = res = 0
        for d in docs:
            vals = values_at(d, r["field"])
            if vals:
                pop += 1
                if tgt and any(as_oid(v) in tids for v in vals):
                    res += 1
        rec["populated"], rec["resolved"] = pop, res
        rec["fill_pct"] = round(100 * pop / len(docs), 1) if docs else ""
        rec["resolve_pct"] = round(100 * res / pop, 1) if pop and tgt else ""
        if not docs:
            rec["status"] = "source collection empty"
        elif not tgt:
            rec["status"] = "target model has no collection in dump"
        elif pop == 0:
            rec["status"] = "declared, never populated"
        elif res < pop:
            rec["status"] = "populated, some dangling"
        else:
            rec["status"] = "ok"
        out.append(rec)

    os.makedirs(os.path.dirname(OUT_CSV), exist_ok=True)
    with open(OUT_CSV, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(out[0].keys()))
        w.writeheader()
        w.writerows(out)

    # Markdown summary
    from collections import Counter
    st = Counter(o["status"] for o in out)
    L = [f"# Declared relationships vs. populated data (generated) - db `{DB}`", "",
         "Source: `relationships.csv` (model-level FK map, 906 edges). Generated by `scripts/04_declared_vs_populated.py`.",
         "Fill = share of source docs with a value; Resolve = share of populated docs whose value exists in the target collection.", "",
         "## Status of all edges", "", "| status | edges |", "|---|---|"]
    L += [f"| {k} | {v} |" for k, v in st.most_common()]
    L += ["", "## PRD-core edges (audit/creator fields omitted)", "",
          "| from | field | to | src docs | fill % | resolve % | status |", "|---|---|---|---|---|---|---|"]
    for o in out:
        if o["from"] in PRD_CORE and not any(n in o["field"] for n in NOISE):
            L.append(f"| {o['from']} | `{o['field']}` | {o['to']} | {o['docs_in_source']} | {o['fill_pct']} | {o['resolve_pct']} | {o['status']} |")
    L += ["", "## Unmapped models", ""]
    unm = sorted({o["from"] for o in out if not o["src_collection"]} | {o["to"] for o in out if not o["tgt_collection"]})
    L.append(", ".join(unm) if unm else "None.")
    open(OUT_MD, "w").write("\n".join(L) + "\n")
    print("status counts:", dict(st))
    print(f"Wrote {OUT_CSV}\nWrote {OUT_MD}")


if __name__ == "__main__":
    main()
