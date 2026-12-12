"""
01_profile_schema.py
--------------------
Profiles every collection in the local MongoDB staging dump and writes:
  - data/profile/schema_profile.json   (machine-readable, full field-level profile)
  - data/profile/collections_summary.csv (one row per collection)

For each collection: doc count, every field path (nested, arrays flattened with []),
BSON types seen, fill rate, distinct-ish sample values (PII masked), min/max for dates,
and candidate foreign keys (ObjectId fields).

Usage:
  .venv/bin/python scripts/01_profile_schema.py [--uri mongodb://localhost:27017] [--db truestates_staging] [--sample 500]
"""
import argparse
import csv
import datetime as dt
import json
import os
import re
from collections import defaultdict

from bson import ObjectId, Decimal128
from bson.datetime_ms import DatetimeMS
from pymongo import MongoClient

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(ROOT, "data", "profile")

PII_KEYS = re.compile(r"(phone|mobile|email|whatsapp|password|token|secret|passport|emirates.?id|iban|otp|hash|apikey|api_key|refresh)", re.I)
EMAIL_RE = re.compile(r"[^@\s]+@[^@\s]+\.[^@\s]+")
PHONE_RE = re.compile(r"^\+?\d[\d\s\-()]{7,}$")


def type_name(v):
    if v is None:
        return "null"
    if isinstance(v, bool):
        return "bool"
    if isinstance(v, int):
        return "int"
    if isinstance(v, float):
        return "double"
    if isinstance(v, Decimal128):
        return "decimal"
    if isinstance(v, str):
        return "string"
    if isinstance(v, ObjectId):
        return "objectId"
    if isinstance(v, dt.datetime):
        return "date"
    if isinstance(v, DatetimeMS):
        return "date_out_of_range"
    if isinstance(v, dict):
        return "object"
    if isinstance(v, list):
        return "array"
    if isinstance(v, bytes):
        return "binary"
    return type(v).__name__


def mask(path, v):
    s = str(v)
    if PII_KEYS.search(path):
        return "<masked>"
    if EMAIL_RE.search(s):
        return "<email>"
    if PHONE_RE.match(s):
        return "<phone>"
    return s[:80]


def walk(doc, prefix, acc, seen_in_doc):
    for k, v in doc.items():
        path = f"{prefix}.{k}" if prefix else k
        _record(path, v, acc, seen_in_doc)


def _record(path, v, acc, seen_in_doc):
    f = acc[path]
    t = type_name(v)
    f["types"][t] += 1
    if path not in seen_in_doc:
        seen_in_doc.add(path)
        f["docs_present"] += 1
        if v is not None and v != "" and v != [] and v != {}:
            f["docs_nonempty"] += 1
    if t == "object":
        walk(v, path, acc, seen_in_doc)
    elif t == "array":
        f["array_lengths"].append(len(v))
        for item in v[:20]:
            _record(path + "[]", item, acc, seen_in_doc)
    else:
        if t == "date":
            f["min"] = v if f["min"] is None or v < f["min"] else f["min"]
            f["max"] = v if f["max"] is None or v > f["max"] else f["max"]
        elif t in ("int", "double") and not isinstance(v, bool):
            f["min"] = v if f["min"] is None or v < f["min"] else f["min"]
            f["max"] = v if f["max"] is None or v > f["max"] else f["max"]
        if len(f["samples"]) < 200:
            f["samples"][mask(path, v)] += 1


def new_field():
    return {
        "types": defaultdict(int),
        "docs_present": 0,
        "docs_nonempty": 0,
        "samples": defaultdict(int),
        "array_lengths": [],
        "min": None,
        "max": None,
    }


def profile_collection(coll, sample):
    n = coll.estimated_document_count()
    acc = defaultdict(new_field)
    scanned = 0
    cursor = coll.find({}).limit(sample) if n > sample else coll.find({})
    for doc in cursor:
        scanned += 1
        walk(doc, "", acc, set())
    fields = {}
    for path, f in sorted(acc.items()):
        top = sorted(f["samples"].items(), key=lambda x: -x[1])
        fields[path] = {
            "types": dict(f["types"]),
            "fill_rate": round(f["docs_nonempty"] / scanned, 3) if scanned else 0,
            "distinct_in_sample": len(f["samples"]),
            "top_values": [s for s, _ in top[:8]],
            "min": str(f["min"]) if f["min"] is not None else None,
            "max": str(f["max"]) if f["max"] is not None else None,
            "avg_array_len": round(sum(f["array_lengths"]) / len(f["array_lengths"]), 2) if f["array_lengths"] else None,
        }
    return {"count": n, "scanned": scanned, "fields": fields}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--uri", default=os.environ.get("MONGO_URI", "mongodb://localhost:27017"))
    ap.add_argument("--db", default=os.environ.get("MONGO_DB", "truestates_staging"))
    ap.add_argument("--sample", type=int, default=2000)
    a = ap.parse_args()

    os.makedirs(OUT_DIR, exist_ok=True)
    db = MongoClient(a.uri, datetime_conversion="DATETIME_AUTO")[a.db]
    names = sorted(db.list_collection_names())
    profile = {"generated_at": dt.datetime.utcnow().isoformat() + "Z", "db": a.db, "collections": {}}
    rows = []
    for name in names:
        p = profile_collection(db[name], a.sample)
        profile["collections"][name] = p
        oid_fields = [k for k, v in p["fields"].items() if "objectId" in v["types"] and k != "_id"]
        date_fields = [k for k, v in p["fields"].items() if "date" in v["types"]]
        rows.append({
            "collection": name,
            "count": p["count"],
            "n_fields": len(p["fields"]),
            "ref_fields": ";".join(oid_fields),
            "date_fields": ";".join(date_fields),
        })
        print(f"{name:40s} {p['count']:>6} docs  {len(p['fields']):>4} fields")

    with open(os.path.join(OUT_DIR, "schema_profile.json"), "w") as fh:
        json.dump(profile, fh, indent=1, default=str)
    with open(os.path.join(OUT_DIR, "collections_summary.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print(f"\nWrote profile for {len(names)} collections to {OUT_DIR}")


if __name__ == "__main__":
    main()
