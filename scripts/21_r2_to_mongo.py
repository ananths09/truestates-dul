"""
21_r2_to_mongo.py - load the R2 DLD / government / in-house analytics data into a SEPARATE local Mongo DB
`truestates_r2` (D-025), so it can be queried next to truestates_staging / truestates_udl_mock. R2 is only read.

What is loaded (one collection per dataset; docs keep the source column names; null fields are omitted):
  dld_transactions, dld_units, dld_rent_contracts, dld_buildings, dld_projects, dld_developers
      <- dda/v1/<table>/ latest FULL snapshot (state.json pointer); _id = the table's natural key
  everything else useful (prod outputs only): forecasts, area metrics, validation, macro caches, ROI/yield,
  insights_api market data, Abu Dhabi / Ajman / RAK analytics, DLD classification and scorecards
      collection name derived from the key, e.g. dubai/data/processed/all_area_metrics.csv -> dubai__processed__all_area_metrics
Not loaded: dubai/data/raw/* except the .xlsx classification/scorecards, and dubai/Dubai/* (older manual exports of the same DLD tables - dda is fresher), model
binaries, PDFs/HTML, _archive, lab copies, older dda snapshots.
Bookkeeping: `_load_log` (one doc per collection: source key, snapshot, rows, R2 last-modified, loaded_at).

  .venv/bin/python scripts/21_r2_to_mongo.py              # all (reuses data/r2/full/ copies when they are the latest snapshot)
  .venv/bin/python scripts/21_r2_to_mongo.py --only dld   # just the six DLD tables
  .venv/bin/python scripts/21_r2_to_mongo.py --only other
Each collection is loaded into <name>__loading and renamed over the old one at the end, so readers never see half a load.
"""
import argparse
import importlib.util
import io
import json
import math
import os
import re
import sys
import time
from datetime import date, datetime, timezone
from decimal import Decimal

import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
from pymongo import ASCENDING, MongoClient

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_spec = importlib.util.spec_from_file_location("r2inv", os.path.join(ROOT, "scripts", "20_r2_inventory.py"))
r2 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(r2)

DB = os.environ.get("R2_MONGO_DB", "truestates_r2")
MONGO_URI = os.environ.get("MONGO_URI", "mongodb://localhost:27017")

DLD = {  # dda table -> (collection, natural key, indexes)
    "transactions": ("dld_transactions", "transaction_id",
                     ["instance_date", "area_id", "area_name_en", "project_number", "master_project_en", "building_name_en",
                      [("trans_group_en", 1), ("instance_date", 1)], [("area_id", 1), ("instance_date", 1)]]),
    "rent_contracts": ("dld_rent_contracts", "contract_id",
                       ["contract_start_date", "area_id", "area_name_en", "project_number", [("area_id", 1), ("contract_start_date", 1)]]),
    "units": ("dld_units", "property_id", ["area_id", "project_id", "building_number", "land_number", "parent_property_id", "master_project_en"]),
    "buildings": ("dld_buildings", "property_id", ["area_id", "project_id", "building_number", "land_number", "master_project_en"]),
    "projects": ("dld_projects", "project_id", ["project_number", "area_id", "developer_id", "developer_number", "master_project_en", "project_status"]),
    "developers": ("dld_developers", "developer_id", ["developer_number", "license_number"]),
    # agreed with the data team 2026-12-10, to be added to the dda feed: keys checked at load (D-027)
    "brokers": ("dld_brokers", "broker_number", ["broker_number", "real_estate_number", "license_end_date"]),
    "offices": ("dld_offices", "real_estate_number", ["real_estate_number", "license_number"]),
}
OTHER_SKIP = re.compile(r"^dubai/data/raw/(?!.*\.xlsx$)|^dubai/Dubai/|^dda/|(^|/)envs/dev/(abudhabi|dubai)/|_state\.json$|/validation/reports/", re.I)


def coll_name(key):
    k = re.sub(r"\.(parquet|csv|xlsx|json)(\.csv)*$", "", key, flags=re.I)
    parts = [p for p in k.split("/") if p not in ("data", "envs")]
    return re.sub(r"[^A-Za-z0-9_]+", "_", "__".join(parts)).strip("_").lower()[:110]


def clean(v):
    if v is None:
        return None
    if isinstance(v, float):
        return None if math.isnan(v) else v
    if isinstance(v, Decimal):
        return float(v)
    if isinstance(v, datetime):
        return v.astimezone(timezone.utc).replace(tzinfo=None) if v.tzinfo else v
    if isinstance(v, date):
        return datetime(v.year, v.month, v.day)
    if isinstance(v, pd.Timestamp):
        return None if pd.isna(v) else v.to_pydatetime()
    if isinstance(v, dict):
        return {str(k): clean(x) for k, x in v.items()}
    if isinstance(v, (list, tuple)):
        return [clean(x) for x in v]
    if hasattr(v, "item"):  # numpy scalars
        return clean(v.item())
    return v


DATE_RX = re.compile(r"^(\d{4})-(\d{2})-(\d{2})(?:[ T](\d{2}):(\d{2}):(\d{2}))?")


def to_date(v):
    """DLD dates arrive as text ('2016-09-25', '2026-08-07T18:27:56.000Z'); 'NaT' / 'None' / '' -> missing.
    Out-of-range years (1416, 2205) are kept as-is: they are DQ findings, handled at L1 (10_UDL_SCHEMA.md §6)."""
    if not isinstance(v, str):
        return v
    m = DATE_RX.match(v.strip())
    if not m:
        return None if v.strip() in ("", "NaT", "None", "nan") else v
    y, mo, d, hh, mi, ss = (int(x) if x else 0 for x in m.groups())
    try:
        return datetime(y, mo, d, hh, mi, ss)
    except ValueError:
        return v


def docs_from_batches(batches, id_col=None, date_cols=()):
    for b in batches:
        for row in b.to_pylist():
            d = {}
            for k, v in row.items():
                v = clean(to_date(v) if k in date_cols else v)
                if v is not None:
                    d[str(k).replace(".", "_").lstrip("$") or "_blank"] = v
            if id_col and d.get(id_col) is not None:
                d["_id"] = d[id_col]
            yield d


def load(db, name, docs, indexes=(), meta=None, batch=20000):
    tmp = f"{name}__loading"
    db.drop_collection(tmp)
    n, buf, t = 0, [], time.time()
    for d in docs:
        buf.append(d)
        if len(buf) >= batch:
            db[tmp].insert_many(buf, ordered=False)
            n += len(buf)
            buf = []
            if n % 500000 == 0:
                print(f"    {name}: {n:,} ({time.time() - t:.0f}s)", flush=True)
    if buf:
        db[tmp].insert_many(buf, ordered=False)
        n += len(buf)
    for ix in indexes:
        db[tmp].create_index([(ix, ASCENDING)] if isinstance(ix, str) else ix)
    if n:
        db[tmp].rename(name, dropTarget=True)
    else:
        db.drop_collection(tmp)
    db["_load_log"].replace_one({"_id": name}, {"_id": name, "rows": n, "loaded_at": datetime.now(timezone.utc).replace(tzinfo=None), **(meta or {})}, upsert=True)
    print(f"  {name:<58} {n:>10,} docs  {time.time() - t:6.1f}s", flush=True)
    return n


def load_dld(db, s3, inv, only=None):
    bucket = os.environ["R2_BUCKETS"].split(",")[0]
    found = {re.match(r"^dda/v1/([^/]+)/state\.json$", k).group(1) for k in inv.key if re.match(r"^dda/v1/[^/]+/state\.json$", k)}
    for t in set(DLD) - found:                       # known tables may be newer than the cached inventory
        try:
            s3.head_object(Bucket=bucket, Key=f"dda/v1/{t}/state.json"); found.add(t)
        except Exception:
            pass
    tables = {**DLD, **{t: (f"dld_{t}", None, []) for t in found - set(DLD)}}    # any new dda table loads too
    for table, (name, key, idx) in tables.items():
        if only and table not in only:
            continue
        if table not in found:
            print(f"  (dda/v1/{table} not on R2 yet - skipped)")
            continue
        state_key = f"dda/v1/{table}/state.json"
        st = json.loads(s3.get_object(Bucket=bucket, Key=state_key)["Body"].read())
        local = os.path.join(r2.OUT, "full", f"dda_{table}.parquet")
        marker = local + ".snapshot"
        if not (os.path.exists(local) and os.path.exists(marker) and open(marker).read().strip() == st["snapshot"]):
            os.makedirs(os.path.dirname(local), exist_ok=True)
            print(f"  downloading dda/{table} {st['snapshot']} ...", flush=True)
            s3.download_file(bucket, f"dda/v1/{table}/{st['snapshot']}", local)
            open(marker, "w").write(st["snapshot"])
        pf = pq.ParquetFile(local)
        dcols = {c for c in pf.schema_arrow.names if "date" in c or c == "load_timestamp"}
        if key and (key not in pf.schema_arrow.names or len(pq.read_table(local, columns=[key])[key].unique()) != pf.metadata.num_rows):
            print(f"  {table}: '{key}' missing or not unique - keeping Mongo ObjectIds")
            key = None
        idx = [i for i in idx if (i if isinstance(i, str) else i[0][0]) in pf.schema_arrow.names]
        load(db, name, docs_from_batches(pf.iter_batches(batch_size=50000), key, dcols), idx,
             {"source": f"r2://{bucket}/dda/v1/{table}/{st['snapshot']}", "kind": "dld", "natural_key": key, "state": st})


def read_any(s3, bucket, key, ext, size):
    body = s3.get_object(Bucket=bucket, Key=key)["Body"].read()
    if ext == ".parquet":
        return pq.read_table(io.BytesIO(body))
    if ext in (".xlsx", ".xls"):
        sheets = pd.read_excel(io.BytesIO(body), sheet_name=None)
        frames = [df.assign(_sheet=s) for s, df in sheets.items()]
        frames = [f.astype({c: "string" for c in f.columns if f[c].dtype == object}) for f in frames]   # mixed-type cells
        return pa.Table.from_pandas(pd.concat(frames, ignore_index=True), preserve_index=False)
    if ext.endswith(".json"):
        obj = json.loads(body)
        rows = obj if isinstance(obj, list) else [obj]
        return [r if isinstance(r, dict) else {"value": r} for r in rows]
    df = pd.read_csv(io.BytesIO(body), low_memory=False)
    return pa.Table.from_pandas(df, preserve_index=False)


def load_other(db, s3, inv):
    sel = inv[~inv.key.map(lambda k: bool(r2.SKIP.search(k)) or bool(OTHER_SKIP.search(k)))]
    sel = sel[sel.ext.isin([".parquet", ".csv", ".xlsx", ".json"])]
    names = {}
    for k in sel.key:  # dropping 'data' can collide (dubai/data/x.csv vs dubai/x.csv): keep the full path for those
        names.setdefault(coll_name(k), []).append(k)
    for r in sel.sort_values("key").itertuples():
        name = coll_name(r.key)
        if len(names[name]) > 1:
            name = re.sub(r"[^A-Za-z0-9_]+", "_", re.sub(r"\.(parquet|csv|xlsx|json)(\.csv)*$", "", r.key, flags=re.I).replace("/", "__")).strip("_").lower()[:110]
        try:
            data = read_any(s3, r.bucket, r.key, r.ext, r.size)
            docs = (clean(d) for d in data) if isinstance(data, list) else docs_from_batches(data.to_batches(50000))
            load(db, name, docs, (), {"source": f"r2://{r.bucket}/{r.key}", "kind": "other", "r2_last_modified": r.last_modified, "bytes": int(r.size)})
        except Exception as e:
            print(f"  !! {name}: {r2.scrub(str(e))[:200]}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", choices=["dld", "other"])
    ap.add_argument("--tables", help="comma list of dda tables to load, e.g. brokers,offices (default: all)")
    a = ap.parse_args()
    s3 = r2.client()
    inv_path = os.path.join(r2.OUT, "inventory.parquet")
    inv = pd.read_parquet(inv_path) if os.path.exists(inv_path) else r2.inventory(s3)
    db = MongoClient(MONGO_URI)[DB]
    if a.only in (None, "dld"):
        load_dld(db, s3, inv, set(a.tables.split(",")) if a.tables else None)
    if a.only in (None, "other"):
        load_other(db, s3, inv)
    st = db.command("dbstats")
    print(f"done: DB {DB}: {st['collections']} collections, {st['objects']:,} docs, {st['storageSize'] / 1e9:.2f} GB on disk")


if __name__ == "__main__":
    try:
        main()
    except SystemExit:
        raise
    except Exception as e:
        sys.exit("error: " + r2.scrub(f"{type(e).__name__}: {e}"))
