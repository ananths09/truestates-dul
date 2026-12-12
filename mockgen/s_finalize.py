"""Step 'finalize' (D-022): leave the mock DB with nothing that staging does not have.

1. export the scratch world DB (udl_* world, truth, simulated external feeds) -> data/mock_world/world/*.parquet, drop it
2. write data/mock_world/manifest.parquet: (collection, _id, step) of every mock doc in the mock DB
3. per app collection, allowed top-level fields = fields seen in staging  U  roots of edges declared in relationships.csv;
   any other field on mock docs (incl. _mock/_mock_step tags) is saved to data/mock_world/sidecar/<coll>.parquet, then $unset
4. assert: mock DB collection set == staging collection set; no mock doc carries a non-allowed field
"""
import csv
import os
import shutil

from pymongo import UpdateMany

from . import config as C
from . import store
from .common import _client, mock, src

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OVERRIDES = {"Location": "locationnodes"}


def _pluralise(model):  # Mongoose default, as scripts/04_declared_vs_populated.py
    m = model.lower()
    if m.endswith("y") and m[-2] not in "aeiou":
        return m[:-1] + "ies"
    if m.endswith(("s", "x", "ch", "sh")):
        return m + "es"
    return m + "s"


def declared_roots():
    out = {}
    with open(os.path.join(ROOT, "relationships.csv")) as f:
        for r in csv.DictReader(f):
            coll = OVERRIDES.get(r["from"]) or _pluralise(r["from"])
            out.setdefault(coll, set()).add(r["field"].split(".")[0])
    return out


def staging_fields(coll):
    ks = set()
    for d in src[coll].aggregate([{"$project": {"kv": {"$objectToArray": "$$ROOT"}}}, {"$unwind": "$kv"}, {"$group": {"_id": "$kv.k"}}]):
        ks.add(d["_id"])
    return ks | {"_id"}


def run():
    world = _client[C.WORLD_DB]
    names = sorted(world.list_collection_names())
    if not names:
        raise SystemExit("finalize: scratch world DB is empty - run the generator steps first (finalize is not re-runnable; rebuild with clone + all)")
    if os.path.isdir(C.WORLD_DIR):
        shutil.rmtree(C.WORLD_DIR)
    for n in names:
        k = store.write(world[n].find({}), os.path.join(store.WORLD, f"{n}.parquet"))
        print(f"  exported {k:>7} docs  world/{n}.parquet")

    decl = declared_roots()
    app = mock.app
    manifest, stripped_total = [], {}
    for coll in sorted(app.list_collection_names()):
        if not app[coll].find_one({"_mock": {"$exists": True}}, {"_id": 1}):
            continue
        manifest += [{"collection": coll, "_id": d["_id"], "step": d["_mock_step"]} for d in app[coll].find({"_mock": {"$exists": True}}, {"_mock_step": 1})]
        allowed = staging_fields(coll) | decl.get(coll, set())
        seen = set()
        for d in app[coll].aggregate([{"$match": {"_mock": {"$exists": True}}}, {"$project": {"kv": {"$objectToArray": "$$ROOT"}}},
                                      {"$unwind": "$kv"}, {"$group": {"_id": "$kv.k"}}]):
            seen.add(d["_id"])
        extra = sorted(seen - allowed)
        payload = [x for x in extra if x not in ("_mock", "_mock_step")]
        if payload:
            proj = {x: 1 for x in payload}
            rows = list(app[coll].find({"_mock": {"$exists": True}, "$or": [{x: {"$exists": True}} for x in payload]}, proj))
            store.write(rows, os.path.join(store.SIDECAR, f"{coll}.parquet"))
        app[coll].bulk_write([UpdateMany({"_mock": {"$exists": True}}, {"$unset": {x: "" for x in extra}})])
        stripped_total[coll] = extra
        print(f"  {coll:<16} stripped {extra}" + (f" (values kept in sidecar/{coll}.parquet)" if payload else ""))
    store.write(manifest, store.MANIFEST)
    print(f"  manifest: {len(manifest)} mock docs across {len(stripped_total)} collections")
    _client.drop_database(C.WORLD_DB)
    print(f"  dropped scratch DB {C.WORLD_DB}")

    sc, mc = set(src.list_collection_names()), set(app.list_collection_names())
    assert mc == sc, f"collection sets differ: extra {sorted(mc - sc)} missing {sorted(sc - mc)}"
    for coll in stripped_total:
        allowed = staging_fields(coll) | decl.get(coll, set())
        ids = [m["_id"] for m in manifest if m["collection"] == coll][:5000]
        for d in app[coll].find({"_id": {"$in": ids}}):
            bad = set(d) - allowed
            assert not bad, f"{coll} still has {bad}"
    print(f"  OK mock DB has exactly staging's {len(sc)} collections and only staging/declared fields")
    from .s_validate import rerun_coverage
    rerun_coverage()
