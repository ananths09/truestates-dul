"""Real DLD anchors for the mock world (D-029). Read-only on DB truestates_r2; uses reference/*_crosswalk_v1.csv.

What is real vs mock after re-anchoring:
  real  - area price levels (median AED/sqm by place), DLD area ids/names, master projects, project numbers/names/dates,
          unit attributes (rooms, size, floor, property ids) sampled from dld_units / dld_buildings, office ORNs and
          broker BRNs (registry copy WITHOUT broker names; names stay only in truestates_r2)
  mock  - every transaction, rent contract, price path, listing, lead, deal and agent performance figure
"""
import csv
import os
import re
from collections import Counter, defaultdict
from datetime import datetime

import numpy as np
import pandas as pd
from pymongo import MongoClient

from udl.crosswalk import Locations

from . import config as C

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROJ = os.path.join(ROOT, "data", "r2", "dld_projects_en.parquet")
X2 = os.path.join(ROOT, "reference", "project_crosswalk_v1.csv")
R2 = MongoClient(C.MONGO_URI)[C.R2_DB]
LOC = Locations()
SQM_PER_SQFT = 0.092903


def projects():
    """DLD projects with English names (from scripts/11) and the canonical node each resolves to"""
    if not os.path.exists(PROJ):
        raise SystemExit(f"missing {PROJ}: run scripts/11_build_dld_crosswalks.py first")
    d = pd.read_parquet(PROJ)
    d["node"] = [LOC.resolve(a, m)[0] for a, m in zip(d.area_id, d.master_project_en)]
    return d


def project_matches():
    """app project id (str) -> DLD project_number, for accepted X2 matches"""
    out = {}
    for r in csv.DictReader(open(X2)):
        if r["method"] in ("matched", "reviewed", "reviewed_remap") and r["dld_project_number"]:
            out[r["app_project_id"]] = int(float(r["dld_project_number"]))
    return out


def node_market(start=datetime(2026, 3, 1), end=datetime(2026, 10, 1)):
    """per canonical node: sales since 2025, median AED/sqm in [start, end), dominant DLD area and master projects"""
    win = {"$and": [{"$gte": ["$instance_date", start]}, {"$lt": ["$instance_date", end]}]}
    acc = defaultdict(lambda: {"vol": 0, "meds": [], "areas": Counter(), "masters": Counter()})
    for g in R2.dld_transactions.aggregate([
            {"$match": {"trans_group_en": "Sales", "instance_date": {"$gte": datetime(2025, 1, 1)}, "meter_sale_price": {"$gt": 1000, "$lt": 150000}}},
            {"$group": {"_id": {"a": "$area_id", "n": "$area_name_en", "m": "$master_project_en"}, "vol": {"$sum": 1},
                        "w": {"$sum": {"$cond": [win, 1, 0]}},
                        "med": {"$median": {"input": {"$cond": [win, "$meter_sale_price", None]}, "method": "approximate"}}}}], allowDiskUse=True):
        k = g["_id"]
        node = LOC.resolve(k.get("a"), k.get("m"))[0]
        if not node:
            continue
        a = acc[node]
        a["vol"] += g["vol"]
        a["areas"][(int(k["a"]), k.get("n"))] += g["vol"]
        if k.get("m"):
            a["masters"][k["m"]] += g["vol"]
        if g["w"] and g.get("med"):
            a["meds"].append((g["med"], g["w"]))
    out = {}
    for node, a in acc.items():
        psm, n = None, sum(w for _, w in a["meds"])
        if a["meds"]:
            meds = sorted(a["meds"])
            cum, half = np.cumsum([w for _, w in meds]), n / 2
            psm = meds[int(np.searchsorted(cum, half))][0]
        (aid, aname), _ = a["areas"].most_common(1)[0]
        out[node] = {"vol": a["vol"], "n_window": n, "psm": psm, "psf": psm * SQM_PER_SQFT if psm else None,
                     "area_id": aid, "area_name": aname, "masters": [m for m, _ in a["masters"].most_common(3)]}
    return out


def beds_of(rooms):
    s = str(rooms or "").lower()
    if "studio" in s:
        return 0
    if "penthouse" in s:
        return 4
    m = re.search(r"(\d)", s)
    return int(m.group(1)) if m else None


def sample_units(project_id, n, r):
    """up to n real residential units of a DLD project (apartments from dld_units, villas from dld_buildings); seeded"""
    if project_id is None or n <= 0:
        return []
    rows = []
    for u in R2.dld_units.find({"project_id": project_id, "property_sub_type_en": {"$in": [None, "Flat"]}},
                               {"property_id": 1, "parent_property_id": 1, "rooms_en": 1, "actual_area": 1, "floor": 1, "area_id": 1,
                                "area_name_en": 1, "master_project_en": 1, "unit_number": 1}):
        b = beds_of(u.get("rooms_en"))
        if b is not None and 20 <= (u.get("actual_area") or 0) <= 1500:
            rows.append({**u, "beds": b, "ptype": "Unit", "sub": "Penthouse" if "penthouse" in str(u.get("rooms_en")).lower() else "Flat"})
    for v in R2.dld_buildings.find({"project_id": project_id, "property_sub_type_en": "Villa"},
                                   {"property_id": 1, "rooms_en": 1, "built_up_area": 1, "actual_area": 1, "area_id": 1, "area_name_en": 1, "master_project_en": 1}):
        b = beds_of(v.get("rooms_en"))
        sqm = v.get("built_up_area") or 0
        if 80 <= sqm <= 3000:
            rows.append({**v, "actual_area": sqm, "beds": b if b is not None else 4, "ptype": "Villa", "sub": "Villa", "floor": None})
    if not rows:
        return []
    rows.sort(key=lambda x: x["property_id"])
    idx = r.choice(len(rows), size=min(n, len(rows)), replace=False)
    return [rows[i] for i in sorted(idx)]


def offices():
    """real offices, one row per ORN (latest licence), with their real broker count"""
    bc = Counter(int(b["real_estate_number"]) for b in R2.dld_brokers.find({}, {"real_estate_number": 1}))
    best = {}
    for o in R2.dld_offices.find({}, {"_id": 0, "real_estate_number": 1, "license_number": 1, "license_source_en": 1, "license_issue_date": 1,
                                       "license_expiry_date": 1, "is_branch": 1, "activity_type_en": 1}):
        k = int(o["real_estate_number"])
        if k not in best or (o.get("license_expiry_date") or datetime.min) > (best[k].get("license_expiry_date") or datetime.min):
            best[k] = o
    return [{**o, "real_estate_number": str(k), "n_brokers": bc.get(k, 0)} for k, o in sorted(best.items())]


def brokers():
    """real broker registry rows WITHOUT names (BRN, ORN, licence dates, gender)"""
    return [{"broker_number": str(int(b["broker_number"])), "real_estate_number": str(int(b["real_estate_number"])),
             "license_start_date": b.get("license_start_date"), "license_end_date": b.get("license_end_date"), "gender": b.get("gender")}
            for b in R2.dld_brokers.find({}, {"broker_number": 1, "real_estate_number": 1, "license_start_date": 1, "license_end_date": 1, "gender": 1})
            .sort("broker_number", 1)]
