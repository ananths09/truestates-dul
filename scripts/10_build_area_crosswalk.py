"""
10_build_area_crosswalk.py
--------------------------
Builds the REAL area crosswalk v0 (D-016): DLD area names and intelligence-api slugs -> locationnodes
(community/subcommunity). Read-only against staging.

Cascade: exact (normalised name/slug/alias) -> project_vote -> seed_knowledge -> unmatched.

Output: reference/area_crosswalk_v0.csv  (tracked in git; no PII)
Usage:  .venv/bin/python scripts/10_build_area_crosswalk.py
"""
import csv
import os
import re
from collections import Counter, defaultdict

from pymongo import MongoClient

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "reference", "area_crosswalk_v0.csv")
URI = os.environ.get("MONGO_URI", "mongodb://localhost:27017")
DB = os.environ.get("MONGO_DB", "truestates_staging")

# Widely known DLD official area -> marketing community equivalents. Confidence 0.7, needs_review.
# Only mappings with broad public consensus are listed; anything uncertain is left to evidence or review.
SEED = {
    "Marsa Dubai": "Dubai Marina",
    "Burj Khalifa": "Downtown Dubai",
    "Al Barsha South Fourth": "Jumeirah Village Circle",
    "Al Thanyah Fifth": "Jumeirah Lake Towers",
    "Al Thanyah First": "Barsha Heights (Tecom)",
    "Al Khairan First": "Dubai Creek Harbour (The Lagoons)",
    "Me'Aisem First": "Dubai Production City (IMPZ)",
    "Madinat Hind 4": "Damac Hills 2",
    "Al Barshaa South Third": "Arjan",
    "Al Merkadh": "Mohammed Bin Rashid City",
    "Nad Al Shiba First": "Meydan",
    "Dubai Investment Park First": "Dubai Investment Park (DIP)",
    "Dubai Investment Park Second": "Dubai Investment Park 2",
    "Palm Deira": "Dubai Islands",
    "Zaabeel Second": "Zabeel",
    "Al Jadaf": "Al Jaddaf",
}


def norm(s):
    return re.sub(r"[^a-z0-9]", "", s.lower()) if isinstance(s, str) else ""


def main():
    db = MongoClient(URI, datetime_conversion="DATETIME_AUTO")[DB]
    nodes = {n["_id"]: n for n in db.locationnodes.find({})}
    cand = {i: n for i, n in nodes.items() if n.get("level") in ("community", "subcommunity")}

    # index: normalised key -> list of candidate node ids (duplicates in tree are kept as alternatives)
    idx = defaultdict(list)
    for i, n in cand.items():
        for k in {norm(n.get("name")), norm(n.get("slug"))} | {norm(a) for a in n.get("aliases") or []}:
            if k:
                idx[k].append(i)
    unit_refs = Counter(u.get("locationId") for u in db.units.find({}, {"locationId": 1}))

    def best(ids):
        # prefer community over subcommunity, then the node most used by listings
        return sorted(set(ids), key=lambda i: (cand[i]["level"] != "community", -unit_refs.get(i, 0)))

    # ---- source universe ----
    src = {}  # (system, key) -> {"name":..., "rows": n}
    rows = []
    for s in db.marketinsightsnapshots.find({"domain": {"$in": ["truintel-transactions", "truintel-comparables"]}}, {"payload.value.rows": 1}):
        rows += ((s.get("payload") or {}).get("value") or {}).get("rows") or []
    seen = set()
    tx = []
    for r in rows:
        k = (r.get("date"), r.get("area"), r.get("project"), r.get("price"), r.get("areaSqm"))
        if k in seen or not r.get("area"):
            continue
        seen.add(k)
        tx.append(r)
    for r in tx:
        src.setdefault(("dld_area", r["area"]), {"name": r["area"], "rows": 0})["rows"] += 1
    for a in db.priceforecasts.distinct("location"):
        src.setdefault(("dld_area", a), {"name": a, "rows": 0})
    for a in db.areatrends.distinct("area_name"):
        src.setdefault(("dld_area", a), {"name": a, "rows": 0})
    for d in ("truintel-tiles", "truintel-trends", "truintel-forecast", "truintel-comparables"):
        for sid in db.marketinsightsnapshots.distinct("scopeId", {"domain": d, "scopeType": "area"}):
            src.setdefault(("intel_area_slug", sid), {"name": sid, "rows": 0})
    for sid in db.marketinsightsnapshots.distinct("scopeId", {"domain": "public-outlook", "scopeType": "area"}):
        src.setdefault(("outlook_slug", sid), {"name": sid, "rows": 0})

    # ---- project votes: DLD area -> project.locationId ----
    proj = {}
    for p in db.projects.find({}, {"name": 1, "locationId": 1}):
        if p.get("locationId") in cand:
            proj[norm(p["name"])] = p["locationId"]
    votes = defaultdict(Counter)
    for r in tx:
        lid = proj.get(norm(r.get("project")))
        if lid:
            votes[r["area"]][lid] += 1

    name2node = defaultdict(list)
    for i, n in cand.items():
        name2node[norm(n["name"])].append(i)

    out = []
    for (system, key), meta in sorted(src.items()):
        rec = {"source_system": system, "source_key": key, "dld_txn_rows": meta["rows"], "node_id": "", "node_name": "",
               "node_level": "", "emirate": "", "method": "unmatched", "confidence": 0.0, "evidence": "", "alternatives": "", "needs_review": True}
        k = norm(key)
        if k in idx:
            ids = best(idx[k])
            rec.update(node_id=str(ids[0]), method="exact", confidence=0.95, evidence="normalised name/slug/alias match",
                       alternatives=";".join(str(i) for i in ids[1:]), needs_review=len(ids) > 1)
        elif system == "dld_area" and votes.get(key):
            (lid, n), total = votes[key].most_common(1)[0], sum(votes[key].values())
            share = n / total
            if n >= 3 and share >= 0.5:
                conf = round(min(0.85, 0.5 + 0.35 * share * min(1, n / 20)), 2)
                rec.update(node_id=str(lid), method="project_vote", confidence=conf,
                           evidence=f"{n}/{total} matched-project txns", needs_review=conf < 0.75,
                           alternatives=";".join(f"{i}:{c}" for i, c in votes[key].most_common(4)[1:]))
        if rec["method"] == "unmatched" and system == "dld_area" and key in SEED:
            ids = name2node.get(norm(SEED[key]))
            if ids:
                ids = best(ids)
                rec.update(node_id=str(ids[0]), method="seed_knowledge", confidence=0.7,
                           evidence=f"known equivalent: {SEED[key]}", needs_review=True)
        if rec["node_id"]:
            n = nodes[[i for i in cand if str(i) == rec["node_id"]][0]]
            rec.update(node_name=n["name"], node_level=n["level"], emirate=n.get("emirateName", ""))
        out.append(rec)

    # ---- slugs that are DLD names in slug form inherit the DLD-area mapping ----
    dld_map = {norm(o["source_key"]): o for o in out if o["source_system"] == "dld_area" and o["node_id"]}
    for o in out:
        if o["source_system"] != "dld_area" and o["method"] == "unmatched" and norm(o["source_key"]) in dld_map:
            m = dld_map[norm(o["source_key"])]
            o.update(node_id=m["node_id"], node_name=m["node_name"], node_level=m["node_level"], emirate=m["emirate"],
                     method="via_dld_area", confidence=round(m["confidence"] * 0.95, 2),
                     evidence=f"slug = DLD area '{m['source_key']}' ({m['method']})", needs_review=m["needs_review"])

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(out[0].keys()))
        w.writeheader()
        w.writerows(out)

    # ---- coverage report ----
    by = defaultdict(Counter)
    for o in out:
        by[o["source_system"]][o["method"]] += 1
    tot_rows = sum(o["dld_txn_rows"] for o in out if o["source_system"] == "dld_area")
    map_rows = sum(o["dld_txn_rows"] for o in out if o["source_system"] == "dld_area" and o["node_id"])
    print("method counts by source system:")
    for s, c in by.items():
        print(f"  {s:16s} {dict(c)}  mapped={sum(v for m, v in c.items() if m != 'unmatched')}/{sum(c.values())}")
    print(f"DLD transaction rows covered: {map_rows}/{tot_rows} ({100*map_rows/max(1,tot_rows):.1f}%)")

    # listings reachable to ANY intelligence output through the crosswalk
    intel_nodes = {o["node_id"] for o in out if o["node_id"]}
    live = list(db.units.find({"deletedAt": None}, {"locationId": 1, "locationPath": 1}))
    reach = sum(1 for u in live if {str(x) for x in [u.get("locationId")] + list(u.get("locationPath") or [])} & intel_nodes)
    print(f"live listings reachable to an intelligence/DLD area: {reach}/{len(live)} ({100*reach/len(live):.1f}%)  [before crosswalk: 12%]")
    print("wrote", OUT)


if __name__ == "__main__":
    main()
