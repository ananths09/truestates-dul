"""Local store for everything that must NOT live in the mock DB (D-022): data/mock_world/*.parquet (git-ignored).

  world/<name>.parquet      udl_* world model, ground truth (udl_truth_*), simulated external feeds (DLD, ads, clickstream)
  sidecar/<coll>.parquet    values of non-schema fields stripped from app docs at finalize (e.g. unitevents.dwellMs)
  manifest.parquet          (collection, _id, step) of every mock doc in the mock DB - the only way to tell mock from real

Readers: load(name), sidecar(coll), mock_ids(coll, step). ObjectId columns round-trip (recorded in parquet metadata).
"""
import json
import os

import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
from bson import ObjectId

from . import config as C

WORLD = os.path.join(C.WORLD_DIR, "world")
SIDECAR = os.path.join(C.WORLD_DIR, "sidecar")
MANIFEST = os.path.join(C.WORLD_DIR, "manifest.parquet")


def _plain(v):
    if isinstance(v, ObjectId):
        return str(v)
    if isinstance(v, dict):
        return {k: _plain(x) for k, x in v.items()}
    if isinstance(v, list):
        return [_plain(x) for x in v]
    return v


def write(docs, path):
    """docs: list of dicts (Mongo docs). Top-level ObjectIds restored on read; nested ones stay str;
    columns pyarrow cannot type consistently are stored as JSON strings (listed in metadata)."""
    docs = list(docs)
    if not docs:
        return 0
    cols = list(dict.fromkeys(k for d in docs for k in d))
    oid_cols = [c for c in cols if any(isinstance(d.get(c), ObjectId) for d in docs[:2000])]
    data, json_cols = {}, []
    for c in cols:
        vals = [_plain(d.get(c)) for d in docs]
        try:
            data[c] = pa.array(vals)
        except (pa.ArrowInvalid, pa.ArrowTypeError, pa.ArrowNotImplementedError):
            data[c] = pa.array([None if v is None else json.dumps(v, default=str) for v in vals])
            json_cols.append(c)
    t = pa.table(data).replace_schema_metadata({"oid_cols": json.dumps(oid_cols), "json_cols": json.dumps(json_cols)})
    os.makedirs(os.path.dirname(path), exist_ok=True)
    pq.write_table(t, path, compression="zstd")
    return len(docs)


def read(path, columns=None):
    t = pq.read_table(path, columns=columns)
    meta = {k.decode(): json.loads(v) for k, v in (t.schema.metadata or {}).items() if k in (b"oid_cols", b"json_cols")}
    df = t.to_pandas()
    for c in meta.get("oid_cols", []):
        if c in df:
            df[c] = df[c].map(lambda x: ObjectId(x) if isinstance(x, str) and len(x) == 24 else x)
    for c in meta.get("json_cols", []):
        if c in df:
            df[c] = df[c].map(lambda x: json.loads(x) if isinstance(x, str) else x)
    return df


def load(name, columns=None):
    """A world/truth/external table, e.g. load('udl_truth_leads')."""
    return read(os.path.join(WORLD, f"{name}.parquet"), columns)


def sidecar(coll):
    return read(os.path.join(SIDECAR, f"{coll}.parquet"))


def mock_ids(coll=None, step=None):
    """Set of _id of mock docs (optionally for one collection / generator step)."""
    m = read(MANIFEST)
    if coll:
        m = m[m.collection == coll]
    if step:
        m = m[m.step == step]
    return set(m["_id"])


def list_world():
    return sorted(f[:-8] for f in os.listdir(WORLD) if f.endswith(".parquet")) if os.path.isdir(WORLD) else []
