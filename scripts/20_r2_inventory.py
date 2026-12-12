"""
20_r2_inventory.py - READ-ONLY inventory, sampling and schema profiling of the Cloudflare R2 buckets that hold
DLD / government data (D-023). Uses only ListBuckets / ListObjectsV2 / HeadObject / GetObject (ranged where possible).

Credentials: .env in the repo root (git-ignored; template .env.example) or the same names as environment variables.
Secrets are never printed; exception messages are scrubbed.

  .venv/bin/python scripts/20_r2_inventory.py --check        # connectivity + bucket access only
  .venv/bin/python scripts/20_r2_inventory.py                # inventory + sample + profile (default)
  .venv/bin/python scripts/20_r2_inventory.py --files 3 --rows 25000

Outputs
  data/r2/inventory.parquet               every object: bucket, key, size, last_modified, dataset   (git-ignored)
  data/r2/samples/<dataset>__<n>.parquet  sampled rows per file                                    (git-ignored: may hold PII)
  data/r2/schema_r2.json                  per dataset: files, bytes, columns, types, null %, distinct, ranges
  docs/data_dictionary/R2_INVENTORY.md    datasets found (key patterns, counts, sizes, date ranges)
  docs/data_dictionary/R2_SCHEMA.md       column-level schema per dataset + candidate join keys to the UDL hubs
Sample values are shown only for low-cardinality, non-PII-looking columns.
"""
import argparse
import gzip
import io
import json
import os
import re
import sys
import zlib
from collections import defaultdict
from datetime import datetime

import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "data", "r2")
DOCS = os.path.join(ROOT, "docs", "data_dictionary")
PII = re.compile(r"name|phone|mobile|email|passport|emirates|eid|owner|buyer|seller|tenant|landlord|lessor|lessee|nationality|dob|birth|address|contact", re.I)
NAME_OK = re.compile(r"(area|project|building|master|community|developer|zone|district|procedure|group|usage|type|subtype|reg|nearest|landmark|metro|mall|rooms|unit|property|office|company|entity)_?name", re.I)
HUB_KEYS = {
    "location": r"area|community|district|zone|master_project|makani|latitude|longitude|land_number|parcel",
    "project": r"project",
    "developer": r"developer",
    "unit/property": r"property_id|unit|building|land_number|title|deed|makani|plot",
    "agency (ORN)": r"office|real_estate_number|orn|license|licence|company|establishment",
    "broker (BRN)": r"broker|brn|card",
    "time": r"date|year|month|quarter|period|time",
    "transaction": r"transaction|procedure|trans_group|contract|ejari|registration|reg_type",
    "price": r"price|amount|value|worth|rent|meter|sqm|sqft|area_size|size",
}
TEXT_EXT = (".csv", ".tsv", ".txt", ".json", ".jsonl", ".ndjson")
# not data, duplicates or experiments: listed in the inventory but not sampled
SKIP = re.compile(r"(^_archive/|^test_bucket|/folder\d|\.joblib$|\.pkl$|\.pdf$|\.html$|\.py$|\.keep$|/$|models\\|trained_columns|"
                  r"(^|/)envs/lab/|/preview\.json$|^dda/v\d+/[^/]+/\d{8}T|^dda/.*state\.json$|^[^/.]+$)", re.I)   # last: folder-marker objects at the root
DDA = re.compile(r"^dda/v\d+/([^/]+)/state\.json$")   # data.dubai snapshot pointer -> latest full snapshot


def load_env():
    p = os.path.join(ROOT, ".env")
    if os.path.exists(p):
        for line in open(p):
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))
    need = ["R2_ACCESS_KEY_ID", "R2_SECRET_ACCESS_KEY"] + ([] if os.environ.get("R2_ENDPOINT") else ["R2_ACCOUNT_ID"])
    miss = [k for k in need if not os.environ.get(k)]
    if miss:
        sys.exit(f"missing {miss}: fill .env (see .env.example)")
    endpoint = os.environ.get("R2_ENDPOINT") or f"https://{os.environ['R2_ACCOUNT_ID']}.r2.cloudflarestorage.com"
    m = re.match(r"(https?://[^/]+)/([^/]+)/?$", endpoint)   # endpoint copied with the bucket path appended
    if m:
        endpoint = m.group(1)
        os.environ.setdefault("R2_BUCKETS", m.group(2))
        if not os.environ.get("R2_BUCKETS"):
            os.environ["R2_BUCKETS"] = m.group(2)
    return endpoint, os.environ["R2_ACCESS_KEY_ID"], os.environ["R2_SECRET_ACCESS_KEY"]


def scrub(msg):
    for k in ("R2_ACCESS_KEY_ID", "R2_SECRET_ACCESS_KEY", "R2_ACCOUNT_ID"):
        if os.environ.get(k):
            msg = msg.replace(os.environ[k], f"<{k}>")
    return re.sub(r"[0-9a-f]{32}", "<account>", msg)


def client():
    import boto3
    from botocore.config import Config
    ep, ak, sk = load_env()
    return boto3.client("s3", endpoint_url=ep, aws_access_key_id=ak, aws_secret_access_key=sk, region_name="auto",
                        config=Config(retries={"max_attempts": 5, "mode": "standard"}, signature_version="s3v4"))


def buckets(s3):
    named = [b.strip() for b in os.environ.get("R2_BUCKETS", "").split(",") if b.strip()]
    if named:
        return named
    try:
        return [b["Name"] for b in s3.list_buckets()["Buckets"]]
    except Exception as e:  # bucket-scoped tokens cannot list buckets
        sys.exit("cannot list buckets with this token (" + scrub(str(e))[:200] + "); set R2_BUCKETS in .env")


def ext_of(key):
    k = key.lower()
    for e in (".csv.gz", ".tsv.gz", ".json.gz", ".jsonl.gz", ".ndjson.gz", ".parquet", ".csv", ".tsv", ".json", ".jsonl", ".ndjson",
              ".xlsx", ".xls", ".txt", ".gz", ".zip", ".pdf"):
        if k.endswith(e):
            return e
    return os.path.splitext(k)[1] or "(none)"


def dataset_of(bucket, key):
    """Group keys into datasets: partition values, dates and numbers in the path/filename become placeholders."""
    parts = key.split("/")
    d = []
    for seg in parts[:-1]:
        seg = re.sub(r"=([^/]+)$", "=*", seg)
        seg = re.sub(r"\d{4}-\d{2}(-\d{2})?", "<date>", seg)
        d.append(re.sub(r"\d+", "<n>", seg))
    e = ext_of(parts[-1])
    stem = parts[-1][: len(parts[-1]) - len(e)] if e != "(none)" else parts[-1]
    stem = re.sub(r"[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}", "<uuid>", stem)
    stem = re.sub(r"\d{4}[-_]?\d{2}([-_]?\d{2})?", "<date>", stem)
    stem = re.sub(r"\d+", "<n>", stem)
    return f"{bucket}/" + "/".join(d + [stem + e])


def inventory(s3):
    prefixes = [p.strip() for p in os.environ.get("R2_PREFIXES", "").split(",") if p.strip()] or [""]
    rows = []
    for b in buckets(s3):
        for pre in prefixes:
            try:
                for page in s3.get_paginator("list_objects_v2").paginate(Bucket=b, Prefix=pre):
                    for o in page.get("Contents", []):
                        rows.append({"bucket": b, "key": o["Key"], "size": o["Size"], "last_modified": o["LastModified"].replace(tzinfo=None)})
            except Exception as e:
                print(f"  !! list {b}/{pre}: {scrub(str(e))[:200]}")
        print(f"  {b}: {sum(1 for r in rows if r['bucket'] == b)} objects")
    inv = pd.DataFrame(rows)
    if inv.empty:
        sys.exit("no objects visible - check bucket names / token scope")
    inv["ext"] = inv.key.map(ext_of)
    inv["dataset"] = [dataset_of(b, k) for b, k in zip(inv.bucket, inv.key)]
    return inv


def get_bytes(s3, b, k, size, limit):
    rng = {} if size <= limit else {"Range": f"bytes=0-{limit - 1}"}
    return s3.get_object(Bucket=b, Key=k, **rng)["Body"].read(), size > limit


def text_head(raw, gz, truncated):
    if gz:
        d = zlib.decompressobj(16 + zlib.MAX_WBITS)
        raw = d.decompress(raw, 200 * 1024 * 1024)
        truncated = True if not d.eof else truncated
    txt = raw.decode("utf-8-sig", errors="replace")
    if truncated and "\n" in txt:
        txt = txt[: txt.rfind("\n")]  # drop the partial last line
    return txt


def read_sample(s3, b, k, size, e, rows, byte_limit):
    import pyarrow.parquet as pq
    if e == ".parquet":
        from pyarrow import fs
        ep, ak, sk = load_env()
        f = fs.S3FileSystem(endpoint_override=ep, access_key=ak, secret_key=sk, region="auto")
        pf = pq.ParquetFile(f.open_input_file(f"{b}/{k}"))
        n_total = pf.metadata.num_rows
        rgs = sorted({0, pf.num_row_groups // 2, pf.num_row_groups - 1}) if pf.num_row_groups else []
        per = max(1, rows // max(1, len(rgs)))
        parts = []
        for g in rgs:
            t = pf.read_row_group(g)
            parts.append(t.to_pandas().sample(n=min(per, t.num_rows), random_state=7) if t.num_rows else t.to_pandas())
        return pd.concat(parts, ignore_index=True) if parts else pd.DataFrame(), n_total
    if e in (".xlsx", ".xls"):
        raw, trunc = get_bytes(s3, b, k, size, 60 * 1024 * 1024)
        if trunc:
            raise ValueError("spreadsheet > 60 MB, skipped")
        return pd.read_excel(io.BytesIO(raw), nrows=rows), None
    gz = e.endswith(".gz")
    base = e[:-3] if gz else e
    if base not in TEXT_EXT:
        raise ValueError(f"unsupported format {e}")
    raw, trunc = get_bytes(s3, b, k, size, byte_limit)
    txt = text_head(raw, gz, trunc)
    if base in (".jsonl", ".ndjson") or (base == ".json" and txt.lstrip()[:1] == "{" and "\n{" in txt[:100000]):
        lines = [json.loads(x) for x in txt.splitlines()[:rows] if x.strip()]
        return pd.json_normalize(lines, max_level=1), None
    if base == ".json":
        if trunc:
            raise ValueError("JSON array larger than byte limit; raise --mb")
        obj = json.loads(txt)
        if not isinstance(obj, (dict, list)):
            obj = {"value": obj}
        if isinstance(obj, dict):  # common: {"data": [...]} / {"result": {"records": [...]}}
            for key in ("data", "records", "result", "items", "rows"):
                if isinstance(obj.get(key), (list, dict)):
                    obj = obj[key]
                    if isinstance(obj, dict):
                        obj = next((v for v in obj.values() if isinstance(v, list)), [obj])
                    break
        if isinstance(obj, list) and obj and not isinstance(obj[0], dict):
            obj = [{"value": x} for x in obj]
        return pd.json_normalize(obj if isinstance(obj, list) else [obj], max_level=1).head(rows), None
    sep = "\t" if base == ".tsv" else None
    return pd.read_csv(io.StringIO(txt), sep=sep, engine="python", nrows=rows, dtype=str, on_bad_lines="skip"), None


def dda_snapshot(s3, bucket, state_key, rows, inv):
    """data.dubai table: download the latest full snapshot (state.json pointer), exact column stats on the full table
    with pyarrow, random row sample for value profiling, schema drift vs the earliest snapshot (footer only)."""
    import pyarrow.compute as pc
    import pyarrow.parquet as pq
    from pyarrow import fs
    name = DDA.match(state_key).group(1)
    st = json.loads(s3.get_object(Bucket=bucket, Key=state_key)["Body"].read())
    folder = state_key.rsplit("/", 1)[0]
    local = os.path.join(OUT, "full", f"dda_{name}.parquet")
    os.makedirs(os.path.dirname(local), exist_ok=True)
    marker = local + ".snapshot"
    if not (os.path.exists(local) and os.path.exists(marker) and open(marker).read().strip() == st["snapshot"]):
        s3.download_file(bucket, f"{folder}/{st['snapshot']}", local)
        open(marker, "w").write(st["snapshot"])
    t = pq.read_table(local)
    full = {}
    for c in t.column_names:
        col = t[c]
        d = {"null_pct": round(100 * col.null_count / max(1, len(col)), 2)}
        try:
            d["distinct"] = int(pc.count_distinct(col).as_py())
        except Exception:
            pass
        try:
            mm = pc.min_max(col).as_py()
            d.update(min=str(mm["min"])[:40], max=str(mm["max"])[:40])
        except Exception:
            pass
        full[c] = d
    sample = t.take(pd.Series(range(t.num_rows)).sample(n=min(rows, t.num_rows), random_state=7).sort_values().values).to_pandas()
    snaps = inv[(inv.bucket == bucket) & inv.key.str.startswith(folder + "/") & inv.key.str.endswith(".parquet")].sort_values("key")
    ep, ak, sk = load_env()
    f = fs.S3FileSystem(endpoint_override=ep, access_key=ak, secret_key=sk, region="auto")
    first = pq.ParquetFile(f.open_input_file(f"{bucket}/{snaps.key.iloc[0]}")).schema_arrow
    drift = sorted(set(first.names) ^ set(t.column_names))
    info = {"state": st, "snapshots": int(len(snaps)), "snapshot_bytes_total": int(snaps["size"].sum()),
            "first_snapshot": snaps.key.iloc[0], "rows_full": int(t.num_rows), "full_stats": full, "drift_vs_first": drift,
            "local_copy": os.path.relpath(local, ROOT)}
    return name, sample, info


def coerce(df):
    """CSV samples arrive as text: infer numbers / dates per column for profiling."""
    out = df.copy()
    for c in out.columns:
        s = out[c]
        if not (s.dtype == object or pd.api.types.is_string_dtype(s)):
            continue
        nn = s.dropna().astype(str).str.strip()
        nn = nn[nn != ""]
        if nn.empty:
            continue
        num = pd.to_numeric(nn.str.replace(",", ""), errors="coerce")
        if num.notna().mean() > 0.98:
            out[c] = pd.to_numeric(s.astype(str).str.replace(",", ""), errors="coerce")
            continue
        if re.search(r"date|time|_at$|year|month", str(c), re.I) or nn.str.match(r"^\d{1,4}[-/]\d{1,2}[-/]\d{1,4}").mean() > 0.9:
            df_ = nn.str.match(r"^\d{1,2}[-/]").mean() > 0.5
            try:
                dt = pd.to_datetime(nn, errors="coerce", dayfirst=df_, format="mixed", utc=True)
                if dt.notna().mean() > 0.9:
                    out[c] = pd.to_datetime(s, errors="coerce", dayfirst=df_, format="mixed", utc=True).dt.tz_localize(None)
            except (ValueError, TypeError):
                pass
    return out


def profile(df):
    cols = []
    for c in df.columns:
        s = df[c]
        nn = s.dropna()
        try:
            nd = int(nn.astype(str).nunique())
        except Exception:
            nd = None
        p = {"column": str(c), "dtype": str(s.dtype), "null_pct": round(100 * (1 - len(nn) / max(1, len(s))), 1), "distinct_in_sample": nd}
        if pd.api.types.is_numeric_dtype(s) and len(nn):
            p.update(min=float(nn.min()), p50=float(nn.median()), max=float(nn.max()))
        elif pd.api.types.is_datetime64_any_dtype(s) and len(nn):
            p.update(min=str(nn.min())[:10], max=str(nn.max())[:10])
        pii = bool(PII.search(str(c))) and not NAME_OK.search(str(c))
        p["pii_suspect"] = pii
        if not pii and nd is not None and 0 < nd <= 30 and not pd.api.types.is_numeric_dtype(s):
            p["top_values"] = {str(k)[:60]: int(v) for k, v in nn.astype(str).value_counts().head(8).items()}
        p["hub_candidates"] = [h for h, rx in HUB_KEYS.items() if re.search(rx, str(c), re.I)]
        cols.append(p)
    return cols


def slug(s):
    return re.sub(r"[^A-Za-z0-9]+", "_", s).strip("_")[:120]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="connectivity and bucket listing only")
    ap.add_argument("--files", type=int, default=3, help="files sampled per dataset (earliest, middle, latest)")
    ap.add_argument("--rows", type=int, default=20000, help="rows read per sampled file")
    ap.add_argument("--mb", type=int, default=16, help="max MB fetched per text file (ranged GET)")
    a = ap.parse_args()
    s3 = client()
    if a.check:
        for b in buckets(s3):
            try:
                r = s3.list_objects_v2(Bucket=b, MaxKeys=5)
                print(f"  OK {b}: listable, first keys: {[o['Key'] for o in r.get('Contents', [])]}")
            except Exception as e:
                print(f"  !! {b}: {scrub(str(e))[:200]}")
        return

    os.makedirs(os.path.join(OUT, "samples"), exist_ok=True)
    inv = inventory(s3)
    inv.to_parquet(os.path.join(OUT, "inventory.parquet"), index=False)
    ds = (inv.groupby("dataset").agg(bucket=("bucket", "first"), files=("key", "count"), bytes=("size", "sum"), ext=("ext", lambda x: ",".join(sorted(set(x)))),
                                     first_modified=("last_modified", "min"), last_modified=("last_modified", "max"), example_key=("key", "first"))
          .sort_values("bytes", ascending=False))
    print(f"inventory: {len(inv)} objects, {inv['size'].sum() / 1e9:.2f} GB, {len(ds)} datasets")

    schema = {}
    for k in sorted(inv.key[inv.key.str.match(DDA.pattern)]):
        b = inv.bucket[inv.key == k].iloc[0]
        name, df, info = dda_snapshot(s3, b, k, max(a.rows, 50000), inv)
        df.astype({c: "string" for c in df.columns if df[c].dtype == object}).to_parquet(os.path.join(OUT, "samples", f"dda_{name}__sample.parquet"), index=False)
        info.update(files=info["snapshots"], bytes=info["snapshot_bytes_total"], ext=[".parquet"], errors=[], columns=profile(df), rows_sampled=int(len(df)),
                    sampled=[{"key": info["first_snapshot"].rsplit("/", 1)[0] + "/" + info["state"]["snapshot"], "size": 0, "rows_read": int(len(df)), "rows_total": info["rows_full"]}])
        for c in info["columns"]:
            c["full"] = info["full_stats"].get(c["column"], {})
        schema[f"{b}/dda/{name} (latest full snapshot)"] = info
        print(f"  dda/{name}: {info['rows_full']:,} rows (full snapshot downloaded), {len(info['columns'])} cols, drift vs first: {info['drift_vs_first']}")
    inv = inv[~inv.key.map(lambda k: bool(SKIP.search(k)))]
    for name, g in inv.groupby("dataset"):
        g = g.sort_values(["last_modified", "key"])
        picks = g.iloc[sorted({0, len(g) // 2, len(g) - 1})][: a.files] if len(g) > 1 else g
        info = {"files": int(len(g)), "bytes": int(g["size"].sum()), "ext": sorted(set(g.ext)), "sampled": [], "errors": []}
        frames = []
        for i, r in enumerate(picks.itertuples()):
            try:
                df, n_total = read_sample(s3, r.bucket, r.key, r.size, r.ext, a.rows, a.mb * 1024 * 1024)
                df = coerce(df)
                frames.append(df)
                df.astype({c: "string" for c in df.columns if df[c].dtype == object}).to_parquet(os.path.join(OUT, "samples", f"{slug(name)}__{i}.parquet"), index=False)
                info["sampled"].append({"key": r.key, "size": int(r.size), "rows_read": int(len(df)), "rows_total": n_total})
            except Exception as e:
                info["errors"].append({"key": r.key, "error": scrub(str(e))[:200]})
        if frames:
            allc = pd.concat(frames, ignore_index=True, sort=False)
            info["columns"] = profile(allc)
            info["rows_sampled"] = int(len(allc))
            sets = [set(map(str, f.columns)) for f in frames]
            info["schema_drift"] = sorted(set.union(*sets) - set.intersection(*sets))
        schema[name] = info
        print(f"  {name}: {info['files']} files, sampled {sum(s['rows_read'] for s in info['sampled'])} rows, {len(info.get('columns', []))} cols"
              + (f", {len(info['errors'])} errors" if info["errors"] else ""))
    json.dump(schema, open(os.path.join(OUT, "schema_r2.json"), "w"), indent=1, default=str)
    write_docs(ds, schema)


def write_docs(ds, schema):
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    L = [f"# R2 inventory (generated by scripts/20_r2_inventory.py, {now})", "",
         "Datasets = object keys grouped by path pattern (partition values, dates, numbers -> placeholders). Read-only listing.", "",
         "| dataset (key pattern) | files | size MB | formats | first modified | last modified |", "|---|---:|---:|---|---|---|"]
    for n, r in ds.iterrows():
        L.append(f"| `{n}` | {r.files} | {r.bytes / 1e6:,.1f} | {r.ext} | {str(r.first_modified)[:10]} | {str(r.last_modified)[:10]} |")
    open(os.path.join(DOCS, "R2_INVENTORY.md"), "w").write("\n".join(L) + "\n")

    S = [f"# R2 schema (sampled; generated by scripts/20_r2_inventory.py, {now})", "",
         "Profiled from samples (earliest / middle / latest file per dataset). `distinct` and ranges are **within the sample**.",
         "PII-looking columns show no values. `hubs` = candidate join keys to the UDL conformed hubs (docs/08_UNIFICATION_MAP.md) by column name.", ""]
    for n, info in schema.items():
        S += [f"## `{n}`", "", f"files {info['files']} | {info['bytes'] / 1e6:,.1f} MB | formats {', '.join(info['ext'])} | rows sampled {info.get('rows_sampled', 0)}"]
        for s in info["sampled"]:
            S.append(f"- sampled `{s['key']}` ({s['size'] / 1e6:,.1f} MB, read {s['rows_read']}" + (f" of {s['rows_total']:,}" if s.get("rows_total") else "") + ")")
        for e in info["errors"]:
            S.append(f"- !! `{e['key']}`: {e['error']}")
        if info.get("schema_drift"):
            S.append(f"- schema drift between sampled files: {', '.join(info['schema_drift'][:30])}")
        if info.get("columns"):
            full = "full_stats" in info
            if full:
                S.append(f"- **full table {info['rows_full']:,} rows**: null % and distinct are exact (full latest snapshot); {info['snapshots']} snapshots kept "
                         f"({info['snapshot_bytes_total'] / 1e9:,.1f} GB); state `{json.dumps(info['state'])}`" + (f"; columns changed since first snapshot: {info['drift_vs_first']}" if info["drift_vs_first"] else ""))
            S += ["", "| column | type | null % | distinct | range / top values | hubs |", "|---|---|---:|---:|---|---|"]
            for c in info["columns"]:
                if full and c.get("full"):
                    c = {**c, "null_pct": c["full"].get("null_pct", c["null_pct"]), "distinct_in_sample": c["full"].get("distinct", c["distinct_in_sample"])}
                    if "min" in c["full"] and "top_values" not in c:
                        c["min"], c["max"] = c["full"]["min"], c["full"]["max"]
                rng = f"{c.get('min')} … {c.get('max')}" if "min" in c else ""
                if c.get("top_values"):
                    rng = ", ".join(f"{k} ({v})" for k, v in list(c["top_values"].items())[:5])
                if c["pii_suspect"]:
                    rng = "*(PII-suspect: values hidden)*"
                S.append(f"| `{c['column']}` | {c['dtype']} | {c['null_pct']} | {c['distinct_in_sample']} | {rng.replace('|', '/')} | {', '.join(c['hub_candidates'])} |")
        S.append("")
    open(os.path.join(DOCS, "R2_SCHEMA.md"), "w").write("\n".join(S) + "\n")
    print("wrote docs/data_dictionary/R2_INVENTORY.md, R2_SCHEMA.md, data/r2/schema_r2.json")


if __name__ == "__main__":
    try:
        main()
    except SystemExit:
        raise
    except Exception as e:
        sys.exit("error: " + scrub(f"{type(e).__name__}: {e}"))
