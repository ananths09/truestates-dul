"""
13_build_hubs.py
----------------
Hub builders (D-031, M14): ONE master record per real-world thing, joining the app DB with the DLD registry.
The same code runs on the staging dump and on the mock; output goes to a separate DB per source, never into the app DBs.

  hub_agency     one per organisation: ORN from the CRM if it exists in the DLD office register, else inferred from where
                 its agents are registered (majority), else trade licence -> office licence number
  hub_agent      one per agency user: CRM licence number (BRN) checked against the DLD broker register, office, licence expiry
  hub_developer  one per app developer: the DLD legal companies behind the brand (X3) + their DLD activity
  hub_project    one per app project: DLD project (X2), place (X1), developer, and DLD facts (status, completion,
                 registered units, sales and median price/sqm since 2025, rent contracts since 2025)
  hub_customer   one per person: users, leads, contacts and person accounts joined by shared email / phone / user id /
                 anonymous visitor id / explicit links (deterministic, union-find). Stores ids only, never email or phone.

Usage:  .venv/bin/python scripts/13_build_hubs.py --app staging|mock     (mock also prints a scorecard against truth)
Output: DB truestates_udl__<app>: hub_* collections + _build_log
"""
import argparse
import hashlib
import os
import re
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone

import pandas as pd
from pymongo import MongoClient

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from udl.crosswalk import Locations  # noqa: E402

URI = os.environ.get("MONGO_URI", "mongodb://localhost:27017")
R2_DB = os.environ.get("R2_MONGO_DB", "truestates_r2")
APP_DB = {"staging": "truestates_staging", "mock": "truestates_udl_mock"}
AGENCY_ROLES = ["agency_agent", "agency_admin", "agency_owner", "agency"]
SINCE = datetime(2025, 1, 1)
NOW = datetime(2026, 12, 11)
LOC = Locations()


def num(x):
    try:
        v = int(float(str(x).strip()))
        return str(v) if v > 0 else None
    except (TypeError, ValueError):
        return None


def norm_email(e):
    e = str(e or "").strip().lower()
    return e if re.fullmatch(r"[^@\s]+@[^@\s]+\.[a-z]{2,}", e) else None


def norm_phone(p):
    d = re.sub(r"\D", "", str(p or ""))
    if d.startswith("00"):
        d = d[2:]
    if d.startswith("0") and len(d) == 10:          # local UAE mobile 05x xxx xxxx
        d = "971" + d[1:]
    return d if len(d) >= 9 and len(set(d)) > 2 else None


def write(db, name, docs):
    db[name].drop()
    if docs:
        db[name].insert_many(docs)
    return len(docs)


# ------------------------------------------------------------------ agency + agent
def build_agency_agent(app, r2):
    reg = {num(b["broker_number"]): b for b in r2.dld_brokers.find({}, {"broker_number": 1, "real_estate_number": 1, "license_end_date": 1})}
    offices = {}
    for o in r2.dld_offices.find({}, {"real_estate_number": 1, "license_number": 1, "license_expiry_date": 1, "is_branch": 1, "activity_type_en": 1}):
        k = num(o["real_estate_number"])
        if k not in offices or (o.get("license_expiry_date") or datetime.min) > (offices[k].get("license_expiry_date") or datetime.min):
            offices[k] = o
    by_licence = defaultdict(set)
    for k, o in offices.items():
        if num(o.get("license_number")):
            by_licence[num(o["license_number"])].add(k)
    brokers_at = Counter(num(b["real_estate_number"]) for b in reg.values())

    agents = []
    for u in app.users.find({"roles": {"$in": AGENCY_ROLES}}, {"organizationId": 1, "licenseNumber": 1, "deletedAt": 1, "status": 1, "roles": 1}):
        brn = num(u.get("licenseNumber"))
        b = reg.get(brn)
        agents.append({"_id": u["_id"], "agency_id": u.get("organizationId"), "active": u.get("deletedAt") is None and u.get("status") != "inactive",
                       "role": next((r for r in u.get("roles") or [] if r in AGENCY_ROLES), None),
                       "crm_brn": (u.get("licenseNumber") or "").strip() or None, "brn": brn if b else None,
                       "in_dld_register": b is not None, "registered_orn": num(b["real_estate_number"]) if b else None,
                       "licence_end_date": b.get("license_end_date") if b else None,
                       "licence_expired": bool(b and b.get("license_end_date") and b["license_end_date"] < NOW)})
    ag = pd.DataFrame(agents)
    agencies = []
    for o in app.organizations.find({}, {"name": 1, "rera": 1, "tradeLicense": 1}):
        crm_orn = num((o.get("rera") or {}).get("number"))
        tl = num((o.get("tradeLicense") or {}).get("number"))
        mine = ag[(ag.agency_id == o["_id"])] if len(ag) else ag
        regd = mine.dropna(subset=["registered_orn"]) if len(mine) else mine
        inferred, share = (None, 0.0)
        if len(regd):
            vc = regd.registered_orn.value_counts()
            inferred, share = vc.index[0], float(vc.iloc[0] / len(regd))
        if crm_orn in offices:
            orn, method, conf = crm_orn, "crm_orn_in_dld_register", 0.95
        elif inferred and len(regd) >= 2 and share >= 0.5:
            orn, method, conf = inferred, "inferred_from_agents", round(min(0.95, 0.6 + 0.35 * share * min(1, len(regd) / 5)), 2)
        elif tl and len(by_licence.get(tl, ())) == 1:
            orn, method, conf = next(iter(by_licence[tl])), "trade_licence_to_office_licence", 0.7
        else:
            orn, method, conf = None, "unresolved", 0.0
        off = offices.get(orn) or {}
        agencies.append({"_id": o["_id"], "name": o.get("name"), "orn": orn, "orn_method": method, "orn_confidence": conf,
                         "crm_orn": crm_orn, "crm_orn_in_dld_register": crm_orn in offices, "inferred_orn": inferred,
                         "inferred_share": round(share, 2), "agents": int(len(mine)), "agents_active": int(mine.active.sum()) if len(mine) else 0,
                         "agents_in_dld_register": int(len(regd)), "dld_brokers_at_office": brokers_at.get(orn, 0) if orn else 0,
                         "office_licence_number": off.get("license_number"), "office_licence_expiry": off.get("license_expiry_date"),
                         "office_is_branch": off.get("is_branch"), "office_activity": off.get("activity_type_en")})
    orn_of = {a["_id"]: a["orn"] for a in agencies}
    for a in agents:
        a["agency_orn"] = orn_of.get(a["agency_id"])
        a["at_agency_office"] = None if not (a["registered_orn"] and a["agency_orn"]) else a["registered_orn"] == a["agency_orn"]
        a["flag"] = ("no_brn" if not a["crm_brn"] else "brn_not_in_dld_register" if not a["in_dld_register"]
                     else "registered_at_other_office" if a["at_agency_office"] is False else "licence_expired" if a["licence_expired"] else "ok")
    return agencies, agents


# ------------------------------------------------------------------ developer + project
def build_dev_project(app, r2):
    x2 = pd.read_csv(os.path.join(ROOT, "reference", "project_crosswalk_v1.csv"), dtype={"app_project_id": str})
    x2 = x2[x2.method.isin(["matched", "reviewed", "reviewed_remap"])].set_index("app_project_id")
    x3 = pd.read_csv(os.path.join(ROOT, "reference", "developer_crosswalk_v1.csv"), dtype={"app_developer_id": str})
    x3 = x3[(x3.method != "unmatched") & ((x3.confidence >= 0.8) | x3.method.str.startswith("reviewed")) & (x3.method != "reviewed_reject")]
    dp = pd.read_parquet(os.path.join(ROOT, "data", "r2", "dld_projects_en.parquet")).set_index("project_number")

    sales = {d["_id"]: d for d in r2.dld_transactions.aggregate([
        {"$match": {"trans_group_en": "Sales", "instance_date": {"$gte": SINCE}, "project_number": {"$ne": None}}},
        {"$group": {"_id": "$project_number", "n": {"$sum": 1}, "last": {"$max": "$instance_date"},
                    "psm": {"$median": {"input": "$meter_sale_price", "method": "approximate"}}}}], allowDiskUse=True)}
    rents = {d["_id"]: d["n"] for d in r2.dld_rent_contracts.aggregate([
        {"$match": {"contract_start_date": {"$gte": SINCE}, "project_number": {"$ne": None}}}, {"$group": {"_id": "$project_number", "n": {"$sum": 1}}}], allowDiskUse=True)}
    reg_units = {d["_id"]: d["n"] for d in r2.dld_units.aggregate([{"$match": {"project_id": {"$ne": None}}}, {"$group": {"_id": "$project_id", "n": {"$sum": 1}}}], allowDiskUse=True)}
    sales = {int(k): v for k, v in sales.items()}
    rents = {int(k): v for k, v in rents.items()}
    reg_units = {int(k): v for k, v in reg_units.items()}

    devs = []
    dev_sales = Counter()
    for d in dp.reset_index().itertuples():
        if d.developer_number == d.developer_number:
            dev_sales[int(d.developer_number)] += (sales.get(int(d.project_number)) or {}).get("n", 0)
    dev_projects = Counter(int(x) for x in dp.developer_number.dropna())
    for d in app.developers.find({}, {"name": 1}):
        rows = x3[x3.app_developer_id == str(d["_id"])]
        nums = [int(x) for x in rows.dld_developer_number]
        devs.append({"_id": d["_id"], "name": d.get("name"), "dld_companies": nums,
                     "dld_primary_company": int(rows[rows.is_primary == True].dld_developer_number.iloc[0]) if (rows.is_primary == True).any() else (nums[0] if nums else None),
                     "dld_projects": sum(dev_projects[n] for n in nums), "dld_sales_2025p": sum(dev_sales[n] for n in nums),
                     "linked": bool(nums)})
    dev_companies = {d["_id"]: set(d["dld_companies"]) for d in devs}

    gpath = os.path.join(ROOT, "reference", "project_geo_check_v1.csv")
    geo = pd.read_csv(gpath, dtype={"app_project_id": str}).set_index("app_project_id") if os.path.exists(gpath) else pd.DataFrame()
    projects = []
    for p in app.projects.find({}, {"name": 1, "locationId": 1, "masterDeveloper": 1, "deletedAt": 1, "state": 1, "city": 1}):
        pid = str(p["_id"])
        place = LOC.place(p.get("locationId"))
        doc = {"_id": p["_id"], "name": p.get("name"), "live": p.get("deletedAt") is None, "emirate": p.get("state") or p.get("city"),
               "developer_id": p.get("masterDeveloper"), "place_node": place, "app_location_level": LOC.level(p.get("locationId")),
               "dld_project_number": None, "dld_match_confidence": None}
        if pid in x2.index:
            r = x2.loc[pid]
            no = int(r.dld_project_number)
            d = dp.loc[no] if no in dp.index else None
            s = sales.get(no) or {}
            dld_place = LOC.resolve(d.area_id, d.master_project_en)[0] if d is not None else None
            doc.update({"dld_project_number": no, "dld_match_confidence": float(r.confidence), "dld_name": d.name_en if d is not None else None,
                        "dld_status": d.project_status if d is not None else None,
                        "dld_end_date": d.end_date.to_pydatetime() if d is not None and pd.notna(d.end_date) else None,
                        "dld_units": int(d.units) if d is not None else None,
                        "dld_units_registered": reg_units.get(int(d.project_id), 0) if d is not None else 0,
                        "dld_area": d.area_name_en if d is not None else None, "dld_master_project": d.master_project_en if d is not None else None,
                        "dld_place_node": dld_place,
                        "place_agrees_with_dld": (dld_place == place) if (dld_place and place and doc["app_location_level"] in ("community", "subcommunity")) else None,
                        "app_location_too_coarse_dld_fills": bool(dld_place) and doc["app_location_level"] not in ("community", "subcommunity"),
                        "developer_agrees_with_dld": (int(d.developer_number) in dev_companies.get(p.get("masterDeveloper"), set()))
                        if d is not None and d.developer_number == d.developer_number and p.get("masterDeveloper") in dev_companies else None,
                        "dld_sales_2025p": s.get("n", 0), "dld_last_sale": s.get("last"),
                        "dld_median_price_per_sqm_2025p": round(s["psm"], 0) if s.get("psm") else None, "dld_rent_contracts_2025p": rents.get(no, 0)})
        if pid in geo.index:                                  # distance check from scripts/14 (M15)
            gr = geo.loc[pid]
            doc.update({"geo_check": gr.geo_check, "dist_to_dld_area_km": None if pd.isna(gr.dist_to_area_km) else float(gr.dist_to_area_km)})
        projects.append(doc)
    return devs, projects


# ------------------------------------------------------------------ customer (deterministic identity resolution)
def build_customers(app):
    parent = {}

    def find(x):
        parent.setdefault(x, x)
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a, b):
        if a and b:
            ra, rb = find(a), find(b)
            if ra != rb:
                parent[max(ra, rb)] = min(ra, rb)

    key_owner = {}
    links = Counter()
    strong = set()                       # records that carry their own email or phone
    anon_edges = []                      # (record, anonymous visitor id): applied after the strong keys, see below

    def by_key(node, kind, val):
        if not val:
            return
        k = f"{kind}:{val}"
        if kind in ("email", "phone"):
            strong.add(node)
        if k in key_owner:
            union(node, key_owner[k])
            links[kind] += 1
        else:
            key_owner[k] = node

    nodes = {}
    for u in app.users.find({"roles": {"$nin": AGENCY_ROLES + ["admin", "developer", "manage", "employee_self_service"]}}, {"email": 1, "phone": 1, "whatsapp": 1, "createdAt": 1}):
        n = f"user:{u['_id']}"
        nodes[n] = u.get("createdAt")
        find(n)
        by_key(n, "email", norm_email(u.get("email")))
        by_key(n, "phone", norm_phone(u.get("phone")))
        by_key(n, "phone", norm_phone(u.get("whatsapp")))
    for l in app.leads.find({}, {"email": 1, "phoneNumber": 1, "userId": 1, "anonId": 1, "convertedContact": 1, "convertedAccount": 1, "createdAt": 1, "contact": 1}):
        n = f"lead:{l['_id']}"
        nodes[n] = l.get("createdAt")
        find(n)
        c = l.get("contact") if isinstance(l.get("contact"), dict) else {}
        by_key(n, "email", norm_email(l.get("email") or c.get("email")))
        by_key(n, "phone", norm_phone(l.get("phoneNumber") or c.get("phone")))
        if l.get("userId"):
            union(n, f"user:{l['userId']}"); links["lead.userId"] += 1
        if l.get("anonId"):
            anon_edges.append((n, f"anon:{l['anonId']}"))
        if l.get("convertedContact"):
            union(n, f"contact:{l['convertedContact']}"); links["lead.convertedContact"] += 1
        if l.get("convertedAccount"):
            union(n, f"account:{l['convertedAccount']}"); links["lead.convertedAccount"] += 1
    for c in app.contacts.find({}, {"email": 1, "phone": 1, "mobilePhone": 1, "whatsapp": 1, "userId": 1, "accountId": 1, "createdAt": 1}):
        n = f"contact:{c['_id']}"
        nodes[n] = c.get("createdAt")
        find(n)
        by_key(n, "email", norm_email(c.get("email")))
        for f in ("phone", "mobilePhone", "whatsapp"):
            by_key(n, "phone", norm_phone(c.get(f)))
        if c.get("userId"):
            union(n, f"user:{c['userId']}"); links["contact.userId"] += 1
        if c.get("accountId"):
            union(n, f"account:{c['accountId']}"); links["contact.accountId"] += 1
    for a in app.accounts.find({"isPersonAccount": True}, {"email": 1, "phone": 1, "mobilePhone": 1, "personContactId": 1, "createdAt": 1}):
        n = f"account:{a['_id']}"
        nodes[n] = a.get("createdAt")
        find(n)
        by_key(n, "email", norm_email(a.get("email")))
        for f in ("phone", "mobilePhone"):
            by_key(n, "phone", norm_phone(a.get(f)))
        if a.get("personContactId"):
            union(n, f"contact:{a['personContactId']}"); links["account.personContactId"] += 1

    # anonymous visitor ids are weak (shared browsers / family devices): a visitor id may join records only if it does not
    # merge two people who each have their own email or phone
    by_anon = defaultdict(set)
    for n, an in anon_edges:
        by_anon[an].add(find(n))
    strong_root = Counter(find(x) for x in strong)
    for an, roots in by_anon.items():
        if sum(1 for r_ in roots if strong_root[r_]) <= 1:
            for r_ in roots:
                union(an, r_)
            links["lead.anonId"] += len(roots)
        else:
            links["anonId_conflict_not_merged"] += 1
    groups = defaultdict(list)
    for x in parent:
        groups[find(x)].append(x)
    hubs, member_of = [], {}
    for root, members in groups.items():
        kinds = Counter(m.split(":")[0] for m in members)
        if not (kinds["user"] or kinds["lead"] or kinds["contact"] or kinds["account"]):
            continue                                    # an anonymous visitor id on its own is not a customer record
        cid = hashlib.sha1(root.encode()).hexdigest()[:16]
        firsts = [nodes[m] for m in members if nodes.get(m)]
        hubs.append({"_id": cid, "users": kinds["user"], "leads": kinds["lead"], "contacts": kinds["contact"], "accounts": kinds["account"],
                     "anon_ids": kinds["anon"], "registered": kinds["user"] > 0, "first_seen": min(firsts) if firsts else None,
                     "members": sorted(members)})
        for m in members:
            member_of[m] = cid
    return hubs, member_of, dict(links)


# ------------------------------------------------------------------ mock scorecard (truth is used ONLY here, to grade)
def scorecard(agencies, agents, member_of):
    sys.path.insert(0, ROOT)
    from mockgen import store
    out = {}
    T = store.load("udl_truth_orgs").set_index("orgId")
    a = pd.DataFrame(agencies).set_index("_id")
    a = a.join(T[["orn"]].rename(columns={"orn": "true_orn"}))
    res = a[a.orn.notna()]
    out["agency"] = {"agencies": len(a), "orn_resolved": len(res), "orn_correct": int((res.orn == res.true_orn.astype(str)).sum()),
                     "methods": a.orn_method.value_counts().to_dict()}
    TA = store.load("udl_truth_agents").set_index("userId")
    g = pd.DataFrame(agents).set_index("_id").join(TA[["brnTrue", "real"]], how="inner")
    mock = g[g.real == False]
    linked = mock[mock.brn.notna()]
    out["agent"] = {"mock_agents": len(mock), "linked_to_dld_broker": len(linked), "linked_correct": int((linked.brn == linked.brnTrue.astype(str)).sum()),
                    "flags": mock.flag.value_counts().to_dict()}
    L = store.load("udl_truth_leads")[["leadId", "personKey"]]
    L["cid"] = L.leadId.map(lambda x: member_of.get(f"lead:{x}"))
    pairs_true = sum(n * (n - 1) // 2 for n in L.groupby("personKey").size())
    pairs_pred = sum(n * (n - 1) // 2 for n in L.groupby("cid").size())
    both = sum(n * (n - 1) // 2 for n in L.groupby(["personKey", "cid"]).size())
    out["customer_leads"] = {"leads": len(L), "true_people": int(L.personKey.nunique()), "hub_customers": int(L.cid.nunique()),
                             "pair_precision_pct": round(100 * both / max(1, pairs_pred), 1), "pair_recall_pct": round(100 * both / max(1, pairs_true), 1)}
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--app", choices=["staging", "mock"], default="staging")
    a = ap.parse_args()
    cli = MongoClient(URI)
    app, r2, out = cli[APP_DB[a.app]], cli[R2_DB], cli[f"truestates_udl__{a.app}"]
    LOC.attach_tree(app.locationnodes.find({}, {"level": 1, "ancestors": 1}))
    agencies, agents = build_agency_agent(app, r2)
    devs, projects = build_dev_project(app, r2)
    customers, member_of, links = build_customers(app)
    counts = {"hub_agency": write(out, "hub_agency", agencies), "hub_agent": write(out, "hub_agent", agents),
              "hub_developer": write(out, "hub_developer", devs), "hub_project": write(out, "hub_project", projects),
              "hub_customer": write(out, "hub_customer", customers)}
    for c, f in [("hub_agent", "agency_id"), ("hub_project", "dld_project_number"), ("hub_project", "developer_id"), ("hub_customer", "members")]:
        out[c].create_index(f)
    ag, pj, dv = pd.DataFrame(agencies), pd.DataFrame(projects), pd.DataFrame(devs)
    agt = pd.DataFrame(agents)
    summary = {
        "app": a.app, "built_at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "counts": counts,
        "agency": {"orn_resolved": int(ag.orn.notna().sum()), "methods": ag.orn_method.value_counts().to_dict()},
        "agent": {"in_dld_register": int(agt.in_dld_register.sum()), "flags": agt.flag.value_counts().to_dict()},
        "developer": {"linked": int(dv.linked.sum())},
        "project": {"live": int(pj.live.sum()), "with_dld_project": int(pj.dld_project_number.notna().sum()),
                    "place_agrees_with_dld": int((pj.get("place_agrees_with_dld") == True).sum()) if "place_agrees_with_dld" in pj else 0,
                    "place_disagrees_with_dld": int((pj.get("place_agrees_with_dld") == False).sum()) if "place_agrees_with_dld" in pj else 0,
                    "app_location_too_coarse_dld_fills": int(pj.get("app_location_too_coarse_dld_fills", pd.Series(dtype=bool)).fillna(False).sum()),
                    "geo_check": pj[pj.dld_project_number.notna()].get("geo_check", pd.Series(dtype=str)).value_counts().to_dict()},
        "customer": {"records": len(member_of), "customers": len(customers), "registered": int(sum(c["registered"] for c in customers)),
                     "multi_record": int(sum(1 for c in customers if len(c["members"]) > 1)), "links_used": links},
    }
    if a.app == "mock":
        summary["scorecard_vs_truth"] = scorecard(agencies, agents, member_of)
    out["_build_log"].insert_one(dict(summary))
    import json
    print(json.dumps(summary, indent=1, default=str))


if __name__ == "__main__":
    main()
