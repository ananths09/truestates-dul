"""
02_join_coverage.py
-------------------
Measures how well the entities the PRD needs can be linked inside the staging dump.
Every check is: numerator / denominator, with a short label. Output:
  - data/profile/join_coverage.json
  - printed table

These numbers feed docs/04_feasibility_assessment.md.

Usage:
  .venv/bin/python scripts/02_join_coverage.py
"""
import json
import os
import re
from collections import Counter

from pymongo import MongoClient

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
URI = os.environ.get("MONGO_URI", "mongodb://localhost:27017")
DB = os.environ.get("MONGO_DB", "truestates_staging")
SUFFIX = "" if DB == "truestates_staging" else f"__{DB}"          # never overwrite staging outputs
OUT = os.path.join(ROOT, "data", "profile", f"join_coverage{SUFFIX}.json")

db = MongoClient(URI, datetime_conversion="DATETIME_AUTO")[DB]
TEST_RE = re.compile(r"\b(test|qa|demo|dummy|sandbox|sample|asdf|xyz|abc)\b", re.I)
results = []


def check(group, label, num, den, note=""):
    pct = round(100 * num / den, 1) if den else None
    results.append({"group": group, "check": label, "num": num, "den": den, "pct": pct, "note": note})


def ids(coll, q=None, field="_id"):
    return {d[field] for d in db[coll].find(q or {}, {field: 1}) if d.get(field) is not None}


def norm(s):
    return re.sub(r"[^a-z0-9]", "", (s or "").lower())


live = {"deletedAt": None}

# ---------------- Data hygiene ----------------
for coll, name_field in [("leads", "fullName"), ("opportunities", "name"), ("units", "title"), ("organizations", "name"), ("salesorders", "name")]:
    docs = list(db[coll].find({}, {name_field: 1, "deletedAt": 1, "description": 1}))
    tst = sum(1 for d in docs if TEST_RE.search(str(d.get(name_field, ""))) or "Demo data" in str(d.get("description", "")))
    dele = sum(1 for d in docs if d.get("deletedAt"))
    check("hygiene", f"{coll}: soft-deleted", dele, len(docs))
    check("hygiene", f"{coll}: name/description looks like test/demo", tst, len(docs), "regex heuristic")

# ---------------- Identity: agent ----------------
agent_roles = {"agency_agent", "agency_admin", "agency_owner", "agency"}
agents = list(db.users.find({"roles": {"$in": list(agent_roles)}, "deletedAt": None}, {"licenseNumber": 1, "organizationId": 1, "publicProfile": 1}))
lic = [a.get("licenseNumber") for a in agents if (a.get("licenseNumber") or "").strip()]
lic_valid = [x for x in lic if re.fullmatch(r"\d{3,8}", x.strip())]
check("identity_agent", "live agency users with licenceNumber (BRN)", len(lic), len(agents))
check("identity_agent", "... of which numeric-looking BRN", len(lic_valid), len(agents))
dup = sum(c for c in Counter(lic).values() if c > 1)
check("identity_agent", "licence numbers shared by >1 user", dup, len(lic))
check("identity_agent", "live agency users with organizationId", sum(1 for a in agents if a.get("organizationId")), len(agents))
dir_brn = {(d.get("brn") or "").strip() for d in db.publicdirectoryentries.find({"kind": "agent"}, {"brn": 1})} - {""}
check("identity_agent", "user BRNs found in publicdirectoryentries.brn", len(set(lic) & dir_brn), len(set(lic)))
contact_lic = {(d.get("licenseNumber") or "").strip() for d in db.contacts.find({}, {"licenseNumber": 1})} - {""}
check("identity_agent", "contacts.licenseNumber that match a user BRN", len(contact_lic & set(lic)), len(contact_lic))

# ---------------- Identity: customer ----------------
leads = list(db.leads.find(live))
users_all = ids("users")
check("identity_customer", "live leads with userId (portal account)", sum(1 for l in leads if l.get("userId")), len(leads))
check("identity_customer", "live leads whose userId exists in users", sum(1 for l in leads if l.get("userId") in users_all), len(leads))
check("identity_customer", "live leads with phone", sum(1 for l in leads if (l.get("phoneNumber") or "").strip()), len(leads))
check("identity_customer", "live leads with email", sum(1 for l in leads if (l.get("email") or "").strip()), len(leads))
check("identity_customer", "live leads with dedupeKeys", sum(1 for l in leads if l.get("dedupeKeys")), len(leads))
ev_anon = {e.get("anonId") for e in db.unitevents.find({}, {"anonId": 1})} - {None}
check("identity_customer", "live leads with anonId", sum(1 for l in leads if l.get("anonId")), len(leads))
check("identity_customer", "lead anonIds seen in unitevents", sum(1 for l in leads if l.get("anonId") in ev_anon), max(1, sum(1 for l in leads if l.get("anonId"))))
ev = list(db.unitevents.find({}, {"user": 1, "anonId": 1, "unit": 1, "type": 1}))
check("identity_customer", "unitevents with logged-in user", sum(1 for e in ev if e.get("user")), len(ev))
ev_users = {e["user"] for e in ev if e.get("user")}
lead_users = {l["userId"] for l in leads if l.get("userId")}
check("identity_customer", "users with unitevents who also have a live lead", len(ev_users & lead_users), len(ev_users))
wl_users = {w["user"] for w in db.wishlists.find({}, {"user": 1}) if w.get("user")}
check("identity_customer", "wishlist users who also have a live lead", len(wl_users & lead_users), len(wl_users))

# ---------------- Identity: property unit ----------------
units = list(db.units.find(live))
check("identity_unit", "live units with locationId", sum(1 for u in units if u.get("locationId")), len(units))
check("identity_unit", "live units with project ref", sum(1 for u in units if u.get("project")), len(units))
check("identity_unit", "live units with developer ref", sum(1 for u in units if u.get("developer")), len(units))
check("identity_unit", "live units with customDeveloperName", sum(1 for u in units if (u.get("customDeveloperName") or "").strip()), len(units))
check("identity_unit", "live units with permit no. (creditCharge/rentalTerms)", sum(1 for u in units if ((u.get("creditCharge") or {}).get("permitNumber") or (u.get("rentalTerms") or {}).get("reraPermitNumber") or "").strip()), len(units))
check("identity_unit", "live units with title-deed / land reg no.", sum(1 for u in units if (u.get("titleDeedMeta") or {}).get("landRegistrationNumber") or (u.get("titleDeedMeta") or {}).get("titleDeedNumber")), len(units))
check("identity_unit", "live units with unitNumber", sum(1 for u in units if (u.get("unitNumber") or "").strip()), len(units))
check("identity_unit", "live units with sale price or annual rent", sum(1 for u in units if u.get("price") or (u.get("rentalPricing") or {}).get("rentAnnual")), len(units))
check("identity_unit", "live units with organizationId (agency)", sum(1 for u in units if u.get("organizationId")), len(units))
check("identity_unit", "live units flagged duplicateGroup", sum(1 for u in units if u.get("duplicateGroup")), len(units))

# ---------------- CRM funnel joins ----------------
lead_ids = ids("leads")
opps = list(db.opportunities.find(live))
unit_ids = ids("units")
opp_ids = ids("opportunities")
check("crm_funnel", "live leads with assignee (agent)", sum(1 for l in leads if l.get("assignee")), len(leads))
check("crm_funnel", "live leads with leadSource", sum(1 for l in leads if l.get("leadSource")), len(leads))
check("crm_funnel", "live opportunities linked to a lead", sum(1 for o in opps if o.get("convertedFromLead") in lead_ids or any(x in lead_ids for x in o.get("sourceLeads") or [])), len(opps))
check("crm_funnel", "live opportunities linked to a unit", sum(1 for o in opps if o.get("property") in unit_ids), len(opps))
check("crm_funnel", "live opportunities with leadSource", sum(1 for o in opps if o.get("leadSource")), len(opps))
check("crm_funnel", "closed-lost opps with lossReason", sum(1 for o in opps if o.get("isClosed") and not o.get("isWon") and (o.get("lossReason") or "").strip()), max(1, sum(1 for o in opps if o.get("isClosed") and not o.get("isWon"))))
so = list(db.salesorders.find({}))
check("crm_funnel", "salesorders linked to an opportunity", sum(1 for s in so if s.get("opportunityId") in opp_ids), len(so))
check("crm_funnel", "salesorders with sellingAgentId", sum(1 for s in so if s.get("sellingAgentId")), len(so))
check("crm_funnel", "salesorders with unitId", sum(1 for s in so if s.get("unitId")), len(so))
check("crm_funnel", "salesorders with commission amount", sum(1 for s in so if s.get("sourceCommissionAmount")), len(so))
acts = list(db.activities.find(live))
ent_ok = 0
for a in acts:
    tgt = {"Lead": lead_ids, "Opportunity": opp_ids, "Unit": unit_ids}.get(a.get("entity"))
    if tgt is not None and a.get("entityId") in tgt:
        ent_ok += 1
check("crm_funnel", "activities whose entity resolves", ent_ok, len(acts))
check("crm_funnel", "activities that are calls/emails/meetings (not note/task)", sum(1 for a in acts if a.get("type") in ("call", "email", "meeting", "whatsapp", "sms")), len(acts))
check("crm_funnel", "appointments that are viewings", db.appointments.count_documents({"type": "viewing"}), db.appointments.count_documents({}))
check("crm_funnel", "ad spend records (campaigns w/ spend, advertisements, marketing connectors)", db.advertisements.count_documents({}) + db.marketingconnectorconfigs.count_documents({}), max(1, db.campaigns.count_documents({})), "campaigns collection = email campaigns only")

# ---------------- Market / intelligence joins ----------------
loc = list(db.locationnodes.find({}, {"name": 1, "aliases": 1, "slug": 1, "level": 1}))
loc_keys = set()
for n in loc:
    loc_keys.add(norm(n.get("name")))
    loc_keys.add(norm(n.get("slug")))
    for a in n.get("aliases") or []:
        loc_keys.add(norm(a))
pf_areas = set(db.priceforecasts.distinct("location"))
at_areas = set(db.areatrends.distinct("area_name"))
check("market", "priceforecasts areas matched to locationnodes (name/alias)", sum(1 for a in pf_areas if norm(a) in loc_keys), len(pf_areas), "DLD names vs marketing names")
check("market", "areatrends areas matched to locationnodes", sum(1 for a in at_areas if norm(a) in loc_keys), len(at_areas))
tx_areas = set()
for s in db.marketinsightsnapshots.find({"domain": "truintel-transactions"}, {"payload.value.rows.area": 1}):
    for r in ((s.get("payload") or {}).get("value") or {}).get("rows") or []:
        if r.get("area"):
            tx_areas.add(r["area"])
check("market", "transaction-snapshot areas matched to locationnodes", sum(1 for a in tx_areas if norm(a) in loc_keys), len(tx_areas))
unit_comm = {norm(u.get("communityName")) for u in units if u.get("communityName")}
check("market", "unit communityNames that match a priceforecast area", len(unit_comm & {norm(a) for a in pf_areas}), len(unit_comm))
loc_ids = ids("locationnodes")
check("market", "live units whose locationId resolves to locationnodes", sum(1 for u in units if u.get("locationId") in loc_ids), len(units))
proj = list(db.projects.find({}, {"masterDeveloper": 1, "locationId": 1, "totalUnits": 1}))
dev_ids = ids("developers")
check("market", "projects with masterDeveloper resolving to developers", sum(1 for p in proj if p.get("masterDeveloper") in dev_ids), len(proj))
check("market", "projects with locationId resolving", sum(1 for p in proj if p.get("locationId") in loc_ids), len(proj))

# ---------------- Behaviour coverage ----------------
check("behaviour", "unitevents whose unit resolves", sum(1 for e in ev if e.get("unit") in unit_ids), len(ev))
check("behaviour", "unitevents from production referrer (truestates.ai)", db.unitevents.count_documents({"referrer": {"$regex": "^https://truestates.ai"}}), len(ev))
check("behaviour", "search logs (suggestlogs) / saved searches", db.suggestlogs.count_documents({}), db.suggestlogs.count_documents({}) + db.savedsearches.count_documents({}), "only typeahead queries; no filter-level search events")

with open(OUT, "w") as fh:
    json.dump(results, fh, indent=1, default=str)

w = max(len(r["check"]) for r in results)
cur = None
for r in results:
    if r["group"] != cur:
        cur = r["group"]
        print(f"\n[{cur}]")
    print(f"  {r['check']:<{w}}  {r['num']:>5}/{r['den']:<5} {str(r['pct'])+'%':>7}  {r['note']}")
print(f"\nWrote {OUT}")
