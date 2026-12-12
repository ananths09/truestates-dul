"""Step 'dld': DLD registry + activity in DLD open-data shapes (udl_ext_dld_*), government macro (udl_ext_govt_macro).

Re-anchored on the REAL registry in truestates_r2 (D-029, via mockgen/dld_real.py and the v1 crosswalks):
  projects  - app projects matched to DLD (X2) carry the real project number, English name, developer and dates;
              unmatched ones stay synthetic (numbers >= 900001, name variants per KNOBS);
              resale stock = real FINISHED DLD projects of the same place (X1), synthetic only if too few
  units     - sampled from real dld_units / dld_buildings (property ids, rooms, size, floor, real area id/name);
              synthetic unit mix only where DLD has no registered units yet (typical for new launches)
  offices   - real ORNs (one per org, from offices with >= 8 real brokers) + real competitor offices
Sales and Ejari activity stay simulated from the area model (udl_truth_areas), so ground truth is known.
"""
import math
from collections import defaultdict
from datetime import datetime, timedelta

import numpy as np
import pandas as pd

from . import config as C
from . import dld_real
from .common import MONTHS, clear, insert, mock, rand_time, rng
from .world import SQM_PER_SQFT, World

STEP = "dld"
APT_ROOMS = [("Studio", 0, 430, 0.15), ("1 B/R", 1, 780, 0.35), ("2 B/R", 2, 1250, 0.30), ("3 B/R", 3, 1750, 0.15), ("4 B/R", 4, 2700, 0.05)]
VILLA_ROOMS = [("3 B/R", 3, 2300, 0.35), ("4 B/R", 4, 3300, 0.40), ("5 B/R", 5, 4600, 0.25)]
SYNTH_PN = 900000


def dld_name_variant(name, dev, r):
    if r.random() >= C.KNOBS["dld_project_name_variant"]:
        return name
    v = name.upper()
    choice = r.integers(4)
    if choice == 0 and dev:
        v = f"{v} BY {dev.split()[0].upper()}"
    elif choice == 1:
        v = v.replace("RESIDENCES", "RESIDENCE").replace("TOWERS", "TOWER") + " - PHASE 1"
    elif choice == 2:
        v = v.replace("THE ", "").replace("&", "AND")
    else:
        v = v.replace(" ", "  ").strip() + " (BLDG A)"
    return v


def unit_mix(villa_share, r):
    villa = r.random() < villa_share
    table = VILLA_ROOMS if villa else APT_ROOMS
    i = r.choice(len(table), p=[t[3] for t in table])
    rooms, beds, base, _ = table[i]
    sqft = float(base * r.lognormal(0, 0.12))
    if villa:
        sub = "Villa" if r.random() < 0.6 else "Townhouse"
        ptype = "Villa"
    else:
        sub = "Penthouse" if beds >= 3 and r.random() < 0.08 else "Flat"
        ptype = "Unit"
    return rooms, beds, sqft, ptype, sub


TYPE_PSF = {"Flat": 1.0, "Penthouse": 1.35, "Villa": 0.85, "Townhouse": 0.8}


def _dt(x, default):
    return x.to_pydatetime() if isinstance(x, pd.Timestamp) and not pd.isna(x) and 1990 < x.year < 2100 else default


def run():
    r = rng(STEP)
    W = World()
    colls = ["udl_ext_dld_projects", "udl_ext_dld_units", "udl_ext_dld_transactions", "udl_ext_dld_rent_contracts",
             "udl_ext_dld_offices", "udl_ext_dld_brokers", "udl_ext_govt_macro", "udl_truth_units", "udl_truth_project_map", "udl_truth_orgs"]
    clear(STEP, colls)

    area_ids = set(W.ids)
    devs = {d["_id"]: d["name"] for d in mock.developers.find({}, {"name": 1})}
    dev_names = list(devs.values())
    DP = dld_real.projects()
    dp = DP.set_index("project_number")
    xmatch = dld_real.project_matches()
    LOC = dld_real.LOC

    # ---------------- projects ----------------
    projects, used, pn = [], set(), SYNTH_PN
    for p in mock.projects.find({"deletedAt": None}, {"name": 1, "locationId": 1, "locationPath": 1, "masterDeveloper": 1, "totalUnits": 1, "handover": 1}):
        path = {str(x) for x in (p.get("locationPath") or [])} | {str(p.get("locationId"))}
        hit = [a for a in area_ids if a in path]
        if not hit:
            continue
        prof = W.profiles[hit[0]]
        ho = p.get("handover") or {}
        hy, hq = ho.get("year") or 2027, ho.get("quarter") or 4
        end = datetime(int(hy), min(12, 3 * int(hq)), 28)
        dev = devs.get(p.get("masterDeveloper"), "")
        no = xmatch.get(str(p["_id"]))
        if no is not None and no in dp.index and no not in used:
            d = dp.loc[no]
            used.add(no)
            end = _dt(d.end_date, end)
            launch = _dt(d.project_start_date, end - timedelta(days=int(r.uniform(2.5, 4.0) * 365)))
            projects.append({"number": int(no), "pid": int(d.project_id), "app_id": p["_id"], "name": p["name"], "dld_name": d.name_en,
                             "developer": d.developer_name_en if isinstance(d.developer_name_en, str) else dev, "area": hit[0],
                             "launch": min(launch, end - timedelta(days=180)), "end": end, "units": int(d.units or p.get("totalUnits") or r.integers(120, 600)),
                             "dld_area_id": int(d.area_id), "dld_area_name": d.area_name_en, "master": d.master_project_en, "synthetic": False, "real": True})
        else:
            pn += 1
            launch = end - timedelta(days=int(r.uniform(2.5, 4.0) * 365))
            projects.append({"number": pn, "pid": None, "app_id": p["_id"], "name": p["name"], "dld_name": dld_name_variant(p["name"], dev, r),
                             "developer": dev, "area": hit[0], "launch": launch, "end": end, "units": int(p.get("totalUnits") or r.integers(120, 600)),
                             "dld_area_id": prof.get("dldAreaId"), "dld_area_name": prof["dldAreaName"], "master": (prof.get("dldMasterProjects") or [None])[0],
                             "synthetic": False, "real": False})
    # resale stock: real finished DLD projects of the same place, most traded first
    for a in W.ids:
        k_want = int(r.integers(6, 14))
        pool = DP[(DP.node == LOC.rep(a)) & (DP.project_status == "FINISHED") & DP.name_en.notna() & (DP.end_date < pd.Timestamp(C.START))
                  & ~DP.project_number.isin(used)].sort_values(["sales_2025p", "project_number"], ascending=[False, True]).head(k_want)
        for d in pool.itertuples():
            used.add(d.project_number)
            end = _dt(d.end_date, datetime(2015, 6, 1))
            projects.append({"number": int(d.project_number), "pid": int(d.project_id), "app_id": None, "name": d.name_en, "dld_name": d.name_en,
                             "developer": d.developer_name_en if isinstance(d.developer_name_en, str) else dev_names[r.integers(len(dev_names))],
                             "area": a, "launch": _dt(d.project_start_date, end - timedelta(days=900)), "end": end, "units": int(d.units or r.integers(80, 400)),
                             "dld_area_id": int(d.area_id), "dld_area_name": d.area_name_en, "master": d.master_project_en, "synthetic": True, "real": True})
        for k in range(k_want - len(pool)):                  # too few real finished projects: synthetic fill
            pn += 1
            end = datetime(int(r.integers(2006, 2024)), int(r.integers(1, 13)), 15)
            name = f"{W.profiles[a]['name']} {['Tower', 'Residences', 'Heights', 'Court', 'Gardens', 'Villas'][k % 6]} {k + 1}"
            projects.append({"number": pn, "pid": None, "app_id": None, "name": name, "dld_name": name.upper(), "developer": dev_names[r.integers(len(dev_names))],
                             "area": a, "launch": end - timedelta(days=900), "end": end, "units": int(r.integers(80, 400)),
                             "dld_area_id": W.profiles[a].get("dldAreaId"), "dld_area_name": W.profiles[a]["dldAreaName"],
                             "master": (W.profiles[a].get("dldMasterProjects") or [None])[0], "synthetic": True, "real": False})

    cap = max(20, int(C.VOL["dld_units_cap_per_project"] * C.SCALE))
    proj_docs, map_docs, unit_docs, unit_truth = [], [], [], []
    units_by_area = defaultdict(lambda: {"offplan": defaultdict(list), "ready": []})
    n_real_units = 0
    for p in projects:
        prof = W.profiles[p["area"]]
        pct = 100 if p["end"] <= C.END else max(0, min(99, int(100 * (C.END - p["launch"]).days / max(1, (p["end"] - p["launch"]).days))))
        proj_docs.append({"project_number": p["number"], "project_name_en": p["dld_name"], "developer_name_en": p["developer"],
                          "master_developer_name_en": p["developer"], "area_id": p["dld_area_id"], "area_name_en": p["dld_area_name"],
                          "master_project_en": p["master"], "project_status": "FINISHED" if pct == 100 else "ACTIVE", "percent_completed": pct,
                          "project_start_date": p["launch"], "project_end_date": p["end"], "no_of_units": p["units"],
                          "no_of_buildings": max(1, p["units"] // 150)})
        map_docs.append({"project_number": p["number"], "appProjectId": p["app_id"], "appName": p["name"], "dldName": p["dld_name"],
                         "synthetic": p["synthetic"], "realDld": p["real"]})
        n_units = min(p["units"], cap)
        real_units = dld_real.sample_units(p["pid"], n_units, r) if p["pid"] else []
        n_real_units += len(real_units)
        for s in range(n_units):
            ref = f"{p['number']}-{s + 1:04d}"
            if s < len(real_units):
                ru = real_units[s]
                beds, sub, ptype = ru["beds"], ru["sub"], ru["ptype"]
                sqm = float(ru["actual_area"])
                rooms = ru.get("rooms_en") or ("Studio" if beds == 0 else f"{beds} B/R")
                floor = ru.get("floor")
                extra = {"property_id": int(ru["property_id"]), "parent_property_id": ru.get("parent_property_id"), "unit_number": ru.get("unit_number"),
                         "area_id": int(ru["area_id"]) if ru.get("area_id") == ru.get("area_id") and ru.get("area_id") is not None else p["dld_area_id"],
                         "area_name_en": ru.get("area_name_en") or p["dld_area_name"], "master_project_en": ru.get("master_project_en") or p["master"]}
            else:
                rooms, beds, sqft, ptype, sub = unit_mix(prof["villaShare"], r)
                sqm = sqft * SQM_PER_SQFT
                floor = None if ptype == "Villa" else int(r.integers(1, 45))
                extra = {"area_id": p["dld_area_id"], "area_name_en": p["dld_area_name"], "master_project_en": p["master"]}
            prem = float(r.lognormal(0, 0.08))
            u = {"unit_ref": ref, "project_number": p["number"], "project_name_en": p["dld_name"], **extra,
                 "property_type_en": ptype, "property_sub_type_en": sub, "rooms_en": rooms, "actual_area": round(sqm, 2),
                 "floor": floor, "building_name_en": p["dld_name"], "registered_at": p["launch"]}
            unit_docs.append(u)
            unit_truth.append({"unit_ref": ref, "premium": prem, "areaId": p["area"], "beds": beds, "sqft": round(sqm / SQM_PER_SQFT, 1),
                               "subType": sub if sub in TYPE_PSF else "Flat", "appProjectId": p["app_id"], "projectEnd": p["end"], "projectLaunch": p["launch"],
                               "realDldUnit": s < len(real_units)})
            cell = units_by_area[p["area"]]
            if p["end"] <= C.START:
                cell["ready"].append(len(unit_truth) - 1)
            else:
                cell["offplan"][p["number"]].append(len(unit_truth) - 1)
    insert("udl_ext_dld_projects", proj_docs, STEP)
    insert("udl_truth_project_map", map_docs, STEP)
    insert("udl_ext_dld_units", unit_docs, STEP)
    insert("udl_truth_units", unit_truth, STEP)
    proj_by_no = {p["number"]: p for p in projects}

    def value(ut, t):
        return ut["sqft"] * W.psf(ut["areaId"], t) * ut["premium"] * TYPE_PSF[ut["subType"]]

    # ---------------- sales + rents ----------------
    tx, rents, seq, rseq = [], [], 0, 0
    sold_first = set()
    for a in W.ids:
        A, cell, prof = W.areas[a], units_by_area[a], W.profiles[a]
        for mi, m in enumerate(MONTHS):
            m_end = MONTHS[mi + 1] if mi + 1 < len(MONTHS) else C.END
            season = 1 + 0.08 * math.cos(2 * math.pi * (m.month - 1) / 12)
            n_sales = r.poisson(A["demandBase"] * season * A["heatByMonth"][mi])
            active = [pno for pno, ids in cell["offplan"].items() if proj_by_no[pno]["launch"] <= m < proj_by_no[pno]["end"]]
            # off-plan projects that completed become resale stock
            ready = cell["ready"] + [i for pno, ids in cell["offplan"].items() if proj_by_no[pno]["end"] <= m for i in ids]
            for _ in range(n_sales):
                t = rand_time(r, m, m_end)
                offplan = bool(active) and r.random() < 0.65
                if offplan:
                    pno = active[r.integers(len(active))]
                    pool = [i for i in cell["offplan"][pno] if i not in sold_first]
                    if not pool:
                        offplan = False
                if not offplan:
                    if not ready:
                        continue
                    i = ready[r.integers(len(ready))]
                else:
                    i = pool[r.integers(len(pool))]
                    sold_first.add(i)
                ut, ud = unit_truth[i], unit_docs[i]
                price = round(value(ut, t) * float(r.lognormal(0, 0.06)), -3)
                seq += 1
                tx.append({"transaction_id": f"1-11-{t.year}-M{seq:06d}", "instance_date": t, "trans_group_en": "Sales",
                           "procedure_name_en": "Sell - Pre registration" if offplan else "Sell",
                           "property_type_en": ud["property_type_en"], "property_sub_type_en": ud["property_sub_type_en"],
                           "reg_type_en": "Off-Plan Properties" if offplan else "Existing Properties", "area_id": ud["area_id"],
                           "area_name_en": ud["area_name_en"], "master_project_en": ud["master_project_en"],
                           "project_number": ud["project_number"], "project_name_en": ud["project_name_en"], "building_name_en": ud["building_name_en"],
                           "rooms_en": ud["rooms_en"], "procedure_area": ud["actual_area"], "actual_worth": price,
                           "meter_sale_price": round(price / ud["actual_area"], 2), "has_parking": bool(r.random() < 0.8), "unit_ref": ud["unit_ref"],
                           "source": "market"})
            n_rent = r.poisson(C.VOL["dld_rents_per_month"] * C.SCALE / C.VOL["dld_sales_per_month"] * A["demandBase"] * season)
            for _ in range(n_rent if ready else 0):
                i = ready[r.integers(len(ready))]
                ut, ud = unit_truth[i], unit_docs[i]
                t = rand_time(r, m, m_end)
                annual = round(value(ut, t) * A["rentalYield"] * float(r.lognormal(0, 0.08)), -2)
                rseq += 1
                rents.append({"contract_id": f"CNTM{t.year}{rseq:07d}", "contract_reg_type_en": "New" if r.random() < 0.45 else "Renew",
                              "contract_start_date": t, "contract_end_date": t + timedelta(days=365), "contract_amount": annual,
                              "annual_amount": annual, "area_id": ud["area_id"], "area_name_en": ud["area_name_en"],
                              "master_project_en": ud["master_project_en"], "project_number": ud["project_number"],
                              "project_name_en": ud["project_name_en"], "property_type_en": ud["property_type_en"],
                              "ejari_property_sub_type_en": ud["property_sub_type_en"], "rooms": ud["rooms_en"],
                              "actual_area": ud["actual_area"], "unit_ref": ud["unit_ref"], "source": "market"})
    insert("udl_ext_dld_transactions", tx, STEP)
    insert("udl_ext_dld_rent_contracts", rents, STEP)

    # ---------------- offices (ORN): real registry ----------------
    real_off = dld_real.offices()
    big = [o for o in real_off if o["n_brokers"] >= 8]
    orgs = list(mock.organizations.find({}, {"name": 1, "rera": 1, "tradeLicense": 1}))
    by_lic = {}
    for o_ in real_off:
        if o_.get("license_number"):
            by_lic.setdefault(str(o_["license_number"]).strip(), []).append(o_)
    pick = iter(r.choice(len(big), size=len(orgs), replace=False))
    offices, org_truth, taken = [], [], set()
    for o in orgs:
        lic = str((o.get("tradeLicense") or {}).get("number") or "").strip()
        same = by_lic.get(lic) if len(lic) >= 5 else None
        off = same[0] if same and len(same) == 1 else big[next(pick)]   # an org whose trade licence IS a real office keeps that office
        taken.add(off["real_estate_number"])
        crm_orn = str((o.get("rera") or {}).get("number") or "").strip()
        offices.append({k: v for k, v in off.items() if k != "n_brokers"})
        org_truth.append({"orgId": o["_id"], "name": o["name"], "orn": off["real_estate_number"], "ornBrokers": off["n_brokers"],
                          "crmOrn": crm_orn, "crmOrnMatches": crm_orn == off["real_estate_number"]})
    rest = [o for o in real_off if o["real_estate_number"] not in taken and o["n_brokers"] > 0]
    for i in r.choice(len(rest), size=min(len(rest), int(C.VOL["competitor_offices"] * C.SCALE)), replace=False):
        offices.append({k: v for k, v in rest[i].items() if k != "n_brokers"})
    insert("udl_ext_dld_offices", offices, STEP)
    insert("udl_truth_orgs", org_truth, STEP)

    # ---------------- government / macro ----------------
    macro = []
    base_path = [(datetime(2024, 1, 1), 5.40), (datetime(2024, 9, 1), 4.90), (datetime(2024, 11, 1), 4.65), (datetime(2024, 12, 1), 4.40),
                 (datetime(2025, 9, 1), 4.15), (datetime(2025, 12, 1), 3.90)]
    for i, m in enumerate(MONTHS):
        base = [v for d, v in base_path if d <= m][-1]
        eibor = round(base - 0.15 + float(r.normal(0, 0.05)), 3)
        rows = [("cbuae_base_rate_pct", base, "CBUAE (mock)"), ("eibor_3m_pct", eibor, "CBUAE (mock)"),
                ("mortgage_rate_est_pct", round(eibor + 1.6, 3), "derived (mock)"),
                ("dubai_population_m", round(3.65 + 0.3 * i / len(MONTHS) + float(r.normal(0, 0.005)), 3), "Dubai Statistics Center (mock)"),
                ("dubai_intl_visitors_m", round(1.55 + 0.3 * math.cos(2 * math.pi * (m.month - 1) / 12) + 0.004 * i + float(r.normal(0, 0.04)), 3), "DET (mock)")]
        for series, v, source in rows:
            macro.append({"series": series, "month": m, "value": v, "source": source})
    insert("udl_ext_govt_macro", macro, STEP)
    print(f"  projects: {len(projects)} (app-linked {sum(p['app_id'] is not None for p in projects)}, real DLD {sum(p['real'] for p in projects)}) | "
          f"units: {len(unit_docs)} (real DLD {n_real_units}) | sales: {len(tx)} | rents: {len(rents)} | offices: {len(offices)} real ORNs")
