"""
build_notebook_01.py
--------------------
Generates notebooks/01_feasibility_replication.ipynb (source of truth for the notebook's cells).
Edit cells here, then regenerate + execute:

  .venv/bin/python scripts/build_notebook_01.py
  .venv/bin/jupyter nbconvert --to notebook --execute --inplace notebooks/01_feasibility_replication.ipynb
"""
import os

import nbformat as nbf

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "notebooks", "01_feasibility_replication.ipynb")

cells = []
md = lambda s: cells.append(nbf.v4.new_markdown_cell(s.strip()))
code = lambda s: cells.append(nbf.v4.new_code_cell(s.strip()))

md("""
# 01 - Feasibility replication: can the PRD's questions be answered from the staging dump?

Replays every number in `docs/04_FEASIBILITY.md`. Read-only against MongoDB (D-001).
Run top to bottom with the repo's `.venv` kernel. Set `RERUN_PROFILE = True` to re-profile all 263 collections (~1 min).

Sections: 0 setup · 1 schema profile · 2 join coverage · 3 declared vs populated relationships · 4 ad-hoc evidence · 5 illustrative-question probes · 6 regenerate data dictionary
""")

code("""
import os, sys, json, re, subprocess
from pathlib import Path
import pandas as pd
from pymongo import MongoClient

ROOT = Path.cwd().parent if Path.cwd().name == "notebooks" else Path.cwd()
PY = str(ROOT / ".venv" / "bin" / "python")
MONGO_URI = os.environ.get("MONGO_URI", "mongodb://localhost:27017")
MONGO_DB = os.environ.get("MONGO_DB", "truestates_staging")
RERUN_PROFILE = False

db = MongoClient(MONGO_URI, datetime_conversion="DATETIME_AUTO")[MONGO_DB]   # D-003
LIVE = {"deletedAt": None}                                                     # D-006
pd.set_option("display.max_rows", 200, "display.max_colwidth", 80)

def run(script):
    r = subprocess.run([PY, str(ROOT / "scripts" / script)], capture_output=True, text=True, cwd=ROOT)
    print(r.stdout[-3000:], r.stderr[-2000:])

def norm(s):
    return re.sub(r"[^a-z0-9]", "", (s or "").lower())

print(ROOT, "|", MONGO_DB, "|", len(db.list_collection_names()), "collections")
""")

md("## 1. Schema profile (M1)")
code("""
if RERUN_PROFILE or not (ROOT / "data/profile/schema_profile.json").exists():
    run("01_profile_schema.py")
summary = pd.read_csv(ROOT / "data/profile/collections_summary.csv")
print("collections:", len(summary), "| documents:", summary["count"].sum(), "| empty collections:", (summary["count"] == 0).sum())
summary.sort_values("count", ascending=False).head(25)[["collection", "count", "n_fields"]]
""")

md("## 2. Join coverage (M2)")
code("""
run("02_join_coverage.py")
jc = pd.DataFrame(json.load(open(ROOT / "data/profile/join_coverage.json")))
jc
""")

md("## 3. Declared vs populated relationships (M4, `relationships.csv`)")
code("""
run("04_declared_vs_populated.py")
rel = pd.read_csv(ROOT / "data/profile/declared_vs_populated.csv")
display(rel["status"].value_counts())
core = ["Lead", "Unit", "UnitEvent", "Opportunity", "SalesOrder", "Wishlist", "Project"]
rel[rel["from"].isin(core) & ~rel["field"].str.contains("createdBy|lastModifiedBy|capturedBy|declarations|creditCharge|importSource")][
    ["from", "field", "to", "docs_in_source", "fill_pct", "resolve_pct", "status"]]
""")

md("## 4. Ad-hoc evidence behind specific claims")
code("""
agg = lambda c, p: pd.DataFrame(list(db[c].aggregate(p)))
print("Activity types (live):")
display(agg("activities", [{"$match": LIVE}, {"$group": {"_id": "$type", "n": {"$sum": 1}}}, {"$sort": {"n": -1}}]))
print("Live leads by month:")
display(agg("leads", [{"$match": LIVE}, {"$group": {"_id": {"$dateToString": {"format": "%Y-%m", "date": "$createdAt"}}, "n": {"$sum": 1}}}, {"$sort": {"_id": 1}}]))
""")
code("""
# H8 - CRM activity concentrated in 2 organisations
orgs = {o["_id"]: o["name"] for o in db.organizations.find({}, {"name": 1})}
conc = []
for c in ["leads", "opportunities", "salesorders", "activities", "icmtransactions", "kpitargets"]:
    for r in db[c].aggregate([{"$group": {"_id": "$organizationId", "n": {"$sum": 1}}}]):
        conc.append({"collection": c, "org": orgs.get(r["_id"], str(r["_id"])), "n": r["n"]})
pd.DataFrame(conc).pivot_table(index="org", columns="collection", values="n", fill_value=0)
""")
code("""
# H8 - outliers
print("max opportunity amount:", db.opportunities.find_one(sort=[("amount", -1)])["amount"])
print("min opportunity closeDate:", db.opportunities.find_one(sort=[("closeDate", 1)])["closeDate"])
""")
code("""
# H3 - DLD transaction history embedded in snapshots
rows = []
for s in db.marketinsightsnapshots.find({"domain": {"$in": ["truintel-transactions", "truintel-comparables"]}}, {"payload.value.rows": 1}):
    rows += ((s.get("payload") or {}).get("value") or {}).get("rows") or []
tx = pd.DataFrame(rows).drop_duplicates(subset=["date", "area", "project", "price", "areaSqm"])
print("distinct DLD transaction rows:", len(tx), "| areas:", tx["area"].nunique(), "| projects:", tx["project"].nunique(), "|", tx["date"].min(), "->", tx["date"].max())
tx.groupby(["regType", "transactionType"]).size()
""")
code("""
# H3 - public-outlook slugs vs locationnodes, and share of live units reachable
po = set(db.marketinsightsnapshots.distinct("scopeId", {"domain": "public-outlook", "scopeType": "area"}))
slug2id = {n["slug"]: n["_id"] for n in db.locationnodes.find({}, {"slug": 1})}
hit_ids = {slug2id[s] for s in po if s in slug2id}
units = list(db.units.find(LIVE, {"locationId": 1, "locationPath": 1}))
reach = sum(1 for u in units if ({u.get("locationId")} | set(u.get("locationPath") or [])) & hit_ids)
print(f"outlook area scopes: {len(po)} | matched to locationnodes slug: {len(hit_ids)} | live units reachable: {reach}/{len(units)}")
""")
code("""
# D-010 - polymorphic SalesOrder.opportunityId
opp_ids, off_ids = set(db.opportunities.distinct("_id")), set(db.offers.distinct("_id"))
so = pd.DataFrame(list(db.salesorders.find({}, {"opportunityId": 1, "opportunitySource": 1})))
so["opportunitySource"] = so["opportunitySource"].fillna("none")
so["resolves_to"] = so["opportunityId"].map(lambda x: "opportunities" if x in opp_ids else ("offers" if x in off_ids else "dangling"))
pd.crosstab(so["opportunitySource"], so["resolves_to"])
""")
code("""
# H4 - ad spend presence
{c: db[c].count_documents({}) for c in ["advertisements", "marketingconnectorconfigs", "campaigns", "audiences"]}
""")

md("""
## 5. Illustrative-question probes

These are *feasibility probes* - they show what can be computed today and on how much data. They are not product answers (staging data, D-007).
""")
md("### Q1 - Agency: which agents should cover a community? (agent supply footprint by community)")
code("""
loc = {n["_id"]: n for n in db.locationnodes.find({}, {"name": 1, "level": 1, "parentId": 1})}
def community_of(lid):
    n = loc.get(lid)
    while n is not None and n.get("level") not in ("community", "emirate", "city", "country"):
        n = loc.get(n.get("parentId"))
    return n["name"] if n else None
agency_users = {u["_id"] for u in db.users.find({"roles": {"$in": ["agency_agent", "agency_admin", "agency_owner", "agency"]}}, {"_id": 1})}
fp = pd.DataFrame([{"agent": str(u["createdBy"])[-6:], "community": community_of(u.get("locationId"))}
                   for u in db.units.find(LIVE, {"createdBy": 1, "locationId": 1}) if u.get("createdBy") in agency_users])
print("live listings created by agency users:", len(fp), "| agents:", fp["agent"].nunique(), "| communities:", fp["community"].nunique())
fp.value_counts(["community", "agent"]).head(15)
""")
code("""
# Deal side: sales orders with selling agent AND a unit that has a community
so = list(db.salesorders.find({"status": {"$ne": "cancelled"}}, {"sellingAgentId": 1, "unitId": 1, "emirate": 1}))
uloc = {u["_id"]: u.get("locationId") for u in db.units.find({}, {"locationId": 1})}
ok = [s for s in so if s.get("sellingAgentId") and uloc.get(s.get("unitId"))]
print(f"non-cancelled sales orders: {len(so)} | with agent + community-resolvable unit: {len(ok)} | distinct agents: {len({s['sellingAgentId'] for s in ok})}")
""")

md("### Q2 - Agent: which new leads first? (behaviour available per live lead)")
code("""
ev = pd.DataFrame(list(db.unitevents.find({"user": {"$ne": None}}, {"user": 1, "type": 1})))
wl = {w["user"]: len(w.get("units") or []) + len(w.get("rentals") or []) + len(w.get("projects") or []) for w in db.wishlists.find({}, {"user": 1, "units": 1, "rentals": 1, "projects": 1})}
leads = pd.DataFrame(list(db.leads.find(LIVE, {"userId": 1, "status": 1, "intentLevel": 1, "leadSource": 1, "createdAt": 1, "convertedOpportunity": 1, "convertedDeal": 1})))
counts = ev.groupby(["user", "type"]).size().unstack(fill_value=0) if len(ev) else pd.DataFrame()
leads = leads.join(counts, on="userId")
leads["wishlist_items"] = leads["userId"].map(wl).fillna(0)
beh_cols = [c for c in ["view", "favorite", "share"] if c in leads]
leads["has_behaviour"] = (leads[beh_cols].fillna(0).sum(axis=1) + leads["wishlist_items"]) > 0
leads["label_converted"] = leads["convertedOpportunity"].notna() | leads["convertedDeal"].notna()
print("live leads:", len(leads), "| with any portal behaviour:", int(leads["has_behaviour"].sum()), "| converted (labels):", int(leads["label_converted"].sum()))
pd.crosstab(leads["has_behaviour"], leads["label_converted"])
""")

md("### Q3 - Developer: will a launch absorb? (supply pipeline vs DLD transaction velocity)")
code("""
pipe = pd.DataFrame(list(db.projects.aggregate([{"$group": {"_id": "$handover.year", "projects": {"$sum": 1}, "units": {"$sum": "$totalUnits"}}}, {"$sort": {"_id": 1}}]))).rename(columns={"_id": "handover_year"})
display(pipe[pipe["handover_year"] >= 2025])
proj_names = {norm(p["name"]) for p in db.projects.find({}, {"name": 1})}
tx_proj = tx["project"].dropna().unique()
print(f"DLD transaction projects: {len(tx_proj)} | exact-normalised match to projects.name: {sum(norm(p) in proj_names for p in tx_proj)}")
tx[tx["regType"] == "Off-Plan Properties"].groupby("area").size().sort_values(ascending=False).head(10).rename("off-plan sales May-Nov 2026")
""")

md("### Q4 - Buyer: is the asking price fair? (listing AED/sqft vs DLD median AED/sqft in the same area)")
code("""
SQM_PER_SQFT = 0.092903
tx_sales = tx[(tx["transactionType"] == "Sales") & tx["rateSqm"].notna()]
area_rate = tx_sales.groupby(tx_sales["area"].map(norm))["rateSqm"].median() * SQM_PER_SQFT   # AED per sqft
names = {}
for n in db.locationnodes.find({}, {"name": 1, "aliases": 1}):
    for k in [n.get("name")] + (n.get("aliases") or []):
        names.setdefault(n["_id"], set()).add(norm(k))
out = []
for u in db.units.find({**LIVE, "transactionType": "resale", "price": {"$gt": 0}}, {"price": 1, "areas": 1, "areaUnit": 1, "locationId": 1, "locationPath": 1}):
    size = (u.get("areas") or {}).get("totalArea") or 0
    if not size:
        continue
    sqft = size / SQM_PER_SQFT if u.get("areaUnit") == "sq_m" else size
    keys = set().union(*[names.get(l, set()) for l in [u.get("locationId")] + list(u.get("locationPath") or [])])
    match = next((k for k in keys if k in area_rate.index), None)
    out.append({"has_size": True, "dld_area_matched": match is not None,
                "price_psf": u["price"] / sqft if sqft else None, "dld_median_psf": area_rate.get(match)})
q4 = pd.DataFrame(out)
print("live resale listings with price + size:", len(q4), "| matched to a DLD area (no crosswalk):", int(q4["dld_area_matched"].sum()))
m = q4[q4["dld_area_matched"]].copy()
m["premium_vs_dld_median"] = m["price_psf"] / m["dld_median_psf"] - 1
m["premium_vs_dld_median"].describe()
""")

md("## 6. Regenerate the data dictionary (M3)")
code("""
run("03_build_data_dictionary.py")
""")

nb = nbf.v4.new_notebook()
nb["cells"] = cells
nb["metadata"]["kernelspec"] = {"name": "python3", "display_name": "Python 3 (.venv)", "language": "python"}
os.makedirs(os.path.dirname(OUT), exist_ok=True)
nbf.write(nb, OUT)
print("wrote", OUT)
