"""
12_match_deals_to_dld.py
------------------------
X5: match closed deals in the app (`salesorders`) to their official registration in DLD
(secondary sale -> DLD sale of an existing property, primary -> off-plan sale, rental -> Ejari contract). D-030, M13.

DLD rows carry no unit id and no party names, so a deal is matched on what both sides know:
place (location crosswalk X1), DLD project (project crosswalk X2), date, price, size, bedrooms.
One registration can belong to one deal only (greedy one-to-one on score).

Modes
  --mode mock   evaluate on the mock (answer key: udl_truth_deals) in three scenarios:
                  as_generated   - the mock's own registrations only
                  real_density   - + every REAL DLD registration of the same kind, place and dates as distractors
                  real_messy     - + real field fill rates on registrations and CRM-style noise on deals
  --mode real   staging deals vs real DLD (truestates_r2); no answer key, reports what is found
Outputs: data/profile/x5_deal_matching__<mode>.json (+ matches CSV); no PII (ids, amounts, dates only)
"""
import argparse
import json
import os
import sys
from datetime import datetime, timedelta

import numpy as np
import pandas as pd
from pymongo import MongoClient

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from udl.crosswalk import Locations  # noqa: E402

URI = os.environ.get("MONGO_URI", "mongodb://localhost:27017")
R2_DB = os.environ.get("R2_MONGO_DB", "truestates_r2")
SQFT = 0.092903
WIN = (-10, 60)              # registration may come 10 days before to 60 days after the deal date
PRICE_TOL = 0.05             # candidates must be within 5% on price
ACCEPT, MARGIN = 0.75, 0.05
KIND = {"secondary": "sale_existing", "primary": "sale_offplan", "rental": "rent"}
LOC = Locations()


def beds_of(s):
    s = str(s or "").lower()
    if not s or s in ("nan", "none"):
        return np.nan
    if "studio" in s:
        return 0
    for ch in s:
        if ch.isdigit():
            return int(ch)
    return np.nan


def place_of(area_id, master):
    return LOC.resolve(area_id, master)[0]


# ------------------------------------------------------------------ deals (app side, observable fields only)
def load_deals(db, ids=None):
    q = {"_id": {"$in": list(ids)}} if ids is not None else {}
    so = pd.DataFrame(list(db.salesorders.find(q, {"market": 1, "salesOrderDate": 1, "leaseStartDate": 1, "price": 1, "totalPrice": 1,
                                                    "priceCadence": 1, "unitId": 1, "projectId": 1, "bedrooms": 1, "unitDetails": 1})))
    LOC.attach_tree(db.locationnodes.find({}, {"level": 1, "ancestors": 1}))
    units = {u["_id"]: u for u in db.units.find({"_id": {"$in": [x for x in so.unitId.dropna()]}},
                                                 {"locationId": 1, "areas": 1, "areaUnit": 1, "counts": 1, "project": 1})}
    projs = {p["_id"]: p for p in db.projects.find({}, {"locationId": 1})}
    x2 = pd.read_csv(os.path.join(ROOT, "reference", "project_crosswalk_v1.csv"))
    x2 = x2[x2.method.isin(["matched", "reviewed", "reviewed_remap"])]
    x2 = dict(zip(x2.app_project_id, x2.dld_project_number))
    rows = []
    for s in so.to_dict("records"):
        u = units.get(s.get("unitId")) or {}
        pid = s.get("projectId") if isinstance(s.get("projectId"), object) and s.get("projectId") == s.get("projectId") else None
        pid = pid or u.get("project")
        loc = u.get("locationId") or (projs.get(pid) or {}).get("locationId")
        area = (u.get("areas") or {}).get("totalArea")
        ud = s.get("unitDetails") if isinstance(s.get("unitDetails"), dict) else {}
        if not area and ud.get("size"):
            area, unit_sqft = ud["size"], ud.get("areaUnit") != "sq_m"
        else:
            unit_sqft = u.get("areaUnit") != "sq_m"
        size = (area * SQFT if unit_sqft else area) if area else np.nan
        beds = (u.get("counts") or {}).get("bedrooms")
        beds = beds if beds is not None else beds_of(s.get("bedrooms") or ud.get("bedrooms"))
        price = s.get("totalPrice") or s.get("price")
        if s.get("market") == "rental" and str(s.get("priceCadence") or "").lower().startswith("month"):
            price = price * 12
        date = s.get("leaseStartDate") if s.get("market") == "rental" and isinstance(s.get("leaseStartDate"), pd.Timestamp) else s.get("salesOrderDate")
        dproj = x2.get(str(pid)) if pid else None
        rows.append({"so_id": s["_id"], "kind": KIND.get(s.get("market")), "date": date, "price": price,
                     "place": LOC.place(loc), "dld_project": dproj, "size": size, "beds": beds})
    d = pd.DataFrame(rows)
    d["date"] = pd.to_datetime(d.date)
    return d


# ------------------------------------------------------------------ registrations (DLD side)
def regs_from_frames(tx, ej, src):
    out = []
    if len(tx):
        t = pd.DataFrame({"reg_id": tx.transaction_id, "kind": np.where(tx.reg_type_en == "Off-Plan Properties", "sale_offplan", "sale_existing"),
                          "date": pd.to_datetime(tx.instance_date), "price": tx.actual_worth, "area_id": tx.area_id,
                          "master": tx.get("master_project_en"), "project_number": tx.get("project_number"),
                          "size": tx.get("procedure_area"), "beds": tx.get("rooms_en").map(beds_of) if "rooms_en" in tx else np.nan})
        out.append(t)
    if len(ej):
        rooms = ej["rooms"] if "rooms" in ej else pd.Series([None] * len(ej), index=ej.index)
        sub = ej["ejari_property_sub_type_en"] if "ejari_property_sub_type_en" in ej else rooms
        e = pd.DataFrame({"reg_id": ej.contract_id, "kind": "rent", "date": pd.to_datetime(ej.contract_start_date), "price": ej.annual_amount,
                          "area_id": ej.area_id, "master": ej.get("master_project_en"), "project_number": ej.get("project_number"),
                          "size": ej.get("actual_area"), "beds": sub.map(beds_of).fillna(rooms.map(beds_of))})
        out.append(e)
    r = pd.concat(out, ignore_index=True)
    pairs = r[["area_id", "master"]].drop_duplicates()
    pm = {(a, m): place_of(a, m) for a, m in pairs.itertuples(index=False)}
    r["place"] = [pm[(a, m)] for a, m in zip(r.area_id, r.master)]
    r["src"] = src
    return r


def real_regs(places, d0, d1, kinds):
    """real DLD sales / Ejari rows of the given places and dates (distractors, or the real search space)"""
    r2 = MongoClient(URI)[R2_DB]
    area_ids = [a for a, (n, c) in LOC.area.items() if c >= LOC.min_conf and LOC.rep(n) in places]
    masters = [m for m, (n, c) in LOC.master.items() if c >= LOC.min_conf and LOC.rep(n) in places]
    geo = {"$or": [{"area_id": {"$in": area_ids}}, {"master_project_en": {"$in": masters}}]}
    tx = ej = pd.DataFrame()
    if kinds & {"sale_existing", "sale_offplan"}:
        tx = pd.DataFrame(list(r2.dld_transactions.find({"trans_group_en": "Sales", "instance_date": {"$gte": d0, "$lt": d1}, **geo},
                                                        {"transaction_id": 1, "reg_type_en": 1, "instance_date": 1, "actual_worth": 1, "area_id": 1,
                                                         "master_project_en": 1, "project_number": 1, "procedure_area": 1, "rooms_en": 1, "_id": 0})))
    if "rent" in kinds:
        ej = pd.DataFrame(list(r2.dld_rent_contracts.find({"contract_start_date": {"$gte": d0, "$lt": d1}, "property_usage_en": "Residential", **geo},
                                                          {"contract_id": 1, "contract_start_date": 1, "annual_amount": 1, "area_id": 1, "master_project_en": 1,
                                                           "project_number": 1, "actual_area": 1, "ejari_property_sub_type_en": 1, "_id": 0})))
    for df_, cols in ((tx, ["master_project_en", "project_number", "procedure_area", "rooms_en"]), (ej, ["master_project_en", "project_number", "actual_area", "ejari_property_sub_type_en"])):
        for c in cols:
            if len(df_) and c not in df_:
                df_[c] = np.nan
    return regs_from_frames(tx, ej, "real")


# ------------------------------------------------------------------ matching
def score(c):
    rel = np.abs(np.log(c.price_d / c.price_r))
    s_price = np.clip(1 - rel / PRICE_TOL, 0, 1)
    gap = (c.date_r - c.date_d).dt.total_seconds() / 86400
    s_date = np.where((gap >= 0) & (gap <= 14), 1.0, np.where(gap > 14, np.clip(1 - (gap - 14) / (WIN[1] - 14), 0, 1), np.clip(1 + gap / -WIN[0], 0, 1)))
    srel = np.abs(np.log(c.size_d / c.size_r))
    s_size = np.where(c.size_d.notna() & c.size_r.notna(), np.clip(1 - srel / 0.10, 0, 1), 0.5)
    s_beds = np.where(c.beds_d.notna() & c.beds_r.notna(), (c.beds_d == c.beds_r).astype(float), 0.5)
    s_loc = np.where(c.dld_project.notna() & (c.dld_project == c.project_number), 1.0, 0.6)
    return 0.40 * s_price + 0.20 * s_date + 0.20 * s_size + 0.10 * s_beds + 0.10 * s_loc


def _cands(d, r):
    """candidate pairs: same kind and (same place or same DLD project), inside the date window and price tolerance; built per group"""
    parts = []
    for key_d, key_r in (("place", "place"), ("dld_project", "project_number")):
        dd, rr = d.dropna(subset=[key_d]), r.dropna(subset=[key_r])
        rg = {k: g for k, g in rr.groupby(["kind", key_r])}
        for k, g in dd.groupby(["kind", key_d]):
            gr = rg.get(k)
            if gr is None:
                continue
            gr = gr[(gr.date >= g.date.min() + timedelta(days=WIN[0])) & (gr.date <= g.date.max() + timedelta(days=WIN[1]))]
            if gr.empty:
                continue
            c = g.merge(gr.drop(columns=["kind"]), how="cross", suffixes=("_d", "_r"))
            gap = (c.date_r - c.date_d).dt.days
            c = c[(gap >= WIN[0]) & (gap <= WIN[1]) & (np.abs(np.log(c.price_d / c.price_r)) <= PRICE_TOL)]
            if len(c):
                parts.append(c)
    if not parts:
        return pd.DataFrame()
    c = pd.concat(parts, ignore_index=True).drop_duplicates(["so_id", "reg_id"])
    return c


def match(deals, regs):
    """one row per deal: status unique | group (several registrations fit equally well) | weak | (absent = no candidate)"""
    d = deals.dropna(subset=["kind", "date", "price"]).copy()
    d = d[d.price > 0]
    r = regs.dropna(subset=["date", "price"]).copy()
    r = r[r.price > 0]
    r["project_number"] = pd.to_numeric(r.project_number, errors="coerce")
    cols = ["so_id", "reg_id", "score", "status", "n_cand", "group_size", "group_ids", "src"]
    c = _cands(d, r)
    if c.empty:
        return pd.DataFrame(columns=cols), int(len(d))
    c["score"] = score(c)
    c = c.sort_values(["so_id", "score"], ascending=[True, False])
    top = c.groupby("so_id").score.transform("max")
    c["in_group"] = c.score >= top - MARGIN
    rows = []
    for so, g in c.groupby("so_id", sort=False):
        grp = g[g.in_group]
        best = g.iloc[0]
        status = "weak" if best.score < ACCEPT else ("unique" if len(grp) == 1 else "group")
        rows.append({"so_id": so, "reg_id": best.reg_id, "score": round(float(best.score), 3), "status": status, "n_cand": len(g),
                     "group_size": len(grp), "group_ids": "|".join(grp.reg_id.astype(str).head(20)), "src": best.src})
    m = pd.DataFrame(rows).sort_values("score", ascending=False)
    # a registration can confirm one deal only: a 'unique' deal whose registration a stronger unique deal already took becomes 'group'
    taken = set()
    for i, row in m.iterrows():
        if row.status == "unique":
            if row.reg_id in taken:
                m.at[i, "status"] = "group"
            taken.add(row.reg_id)
    return m[cols], int(len(d))


def evaluate(m, deals, truth):
    t = truth.assign(true_reg=truth.dldTransactionId.fillna(truth.ejariContractId))[["salesOrderId", "true_reg", "market"]]
    e = deals[["so_id", "kind"]].merge(t, left_on="so_id", right_on="salesOrderId").merge(m, on="so_id", how="left")
    e["unique"] = e.status.eq("unique")
    e["correct"] = e.unique & (e.reg_id == e.true_reg)
    e["grp"] = e.status.eq("group")
    e["true_in_grp"] = e.grp & np.array([str(tr) in str(gi).split("|") for tr, gi in zip(e.true_reg, e.group_ids)], dtype=bool)
    res = {}
    for k, g in [("all", e)] + list(e.groupby("market")):
        res[k] = {"deals": len(g),
                  "unique_pct": round(100 * g.unique.mean(), 1),
                  "unique_precision_pct": round(100 * g.correct.sum() / max(1, g.unique.sum()), 1),
                  "unique_recall_pct": round(100 * g.correct.mean(), 1),
                  "group_pct": round(100 * g.grp.mean(), 1),
                  "true_in_group_pct": round(100 * g.true_in_grp.sum() / max(1, g.grp.sum()), 1),
                  "median_group_size": float(g[g.grp].group_size.median()) if g.grp.any() else 0,
                  "confirmed_pct": round(100 * (g.correct | g.true_in_grp).mean(), 1),
                  "median_candidates": float(g.n_cand.median()) if g.n_cand.notna().any() else 0}
    return res


def lookalikes(sample_per_kind=1500, d0=datetime(2026, 4, 1), d1=datetime(2026, 7, 1), seed=11):
    """REAL DLD only: treat sampled real registrations as perfect pseudo-deals (exact price, date, size, rooms, project)
    and ask whether the matcher can single out their own record among all real registrations. Measures how many
    registrations are indistinguishable twins (same project, rooms, size, price, dates) - the redundancy ceiling."""
    places = set(LOC.rep(n) for n, _ in list(LOC.area.values()) + list(LOC.master.values()))
    regs = real_regs(places, d0 + timedelta(days=WIN[0] - 5), d1 + timedelta(days=WIN[1] + 5), {"sale_existing", "sale_offplan", "rent"})
    regs["project_number"] = pd.to_numeric(regs.project_number, errors="coerce")
    inwin = regs[(regs.date >= d0) & (regs.date < d1)].dropna(subset=["place"])
    r = np.random.default_rng(seed)
    res = {}
    for kind, g in inwin.groupby("kind"):
        sm = g.iloc[r.choice(len(g), size=min(sample_per_kind, len(g)), replace=False)]
        pseudo = pd.DataFrame({"so_id": sm.reg_id.values, "kind": kind, "date": sm.date.values, "price": sm.price.values, "place": sm.place.values,
                               "dld_project": sm.project_number.values, "size": sm["size"].values, "beds": sm.beds.values})
        m, _ = match(pseudo, regs)
        own = [str(s) in str(gi).split("|") for s, gi in zip(m.so_id, m.group_ids)]
        res[kind] = {"pseudo_deals": len(pseudo),
                     "singled_out_pct": round(100 * ((m.status == "unique") & (m.reg_id == m.so_id)).sum() / len(pseudo), 1),
                     "twins_group_pct": round(100 * (m.status == "group").sum() / len(pseudo), 1),
                     "median_twins_in_group": float(m[m.status == "group"].group_size.median()) if (m.status == "group").any() else 0,
                     "own_record_in_group_pct": round(100 * np.mean(own), 1)}
        print(kind, res[kind], flush=True)
    return res


def messy(deals, regs, r):
    """CRM noise on deals + real fill rates on mock registrations (2025+ fill rates measured in truestates_r2)"""
    d = deals.copy()
    n = len(d)
    rnd = r.random(n) < 0.30                                          # 30%: price typed rounded / slightly off
    d.loc[rnd, "price"] = (d.loc[rnd, "price"] * r.normal(1, 0.01, rnd.sum())).round(-3)
    d["date"] = d.date + pd.to_timedelta(r.integers(-7, 8, n), unit="D")
    d.loc[r.random(n) < 0.40, "size"] = np.nan
    d.loc[r.random(n) < 0.20, "beds"] = np.nan
    g = regs.copy()
    mockr = g.src == "mock"
    rent, sale = mockr & (g.kind == "rent"), mockr & (g.kind != "rent")
    for mask, fills in ((rent, {"project_number": 0.24, "master": 0.37, "size": 0.80}), (sale, {"project_number": 0.92, "master": 0.84, "beds": 0.87})):
        for col, keep in fills.items():
            drop = mask & (r.random(len(g)) > keep)
            g.loc[drop, col] = np.nan
    pm = {(a, m): place_of(a, m) for a, m in g[mockr][["area_id", "master"]].drop_duplicates().itertuples(index=False)}
    g.loc[mockr, "place"] = [pm[(a, m)] for a, m in zip(g.loc[mockr, "area_id"], g.loc[mockr, "master"])]
    return d, g


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["mock", "real", "lookalike"], default="mock")
    a = ap.parse_args()
    out_dir = os.path.join(ROOT, "data", "profile")
    os.makedirs(out_dir, exist_ok=True)
    cli = MongoClient(URI)
    if a.mode == "mock":
        from mockgen import store
        db = cli["truestates_udl_mock"]
        truth = store.load("udl_truth_deals")
        deals = load_deals(db, store.mock_ids("salesorders", "crm"))
        tx = store.load("udl_ext_dld_transactions").drop(columns=["unit_ref"], errors="ignore")       # never use the truth link
        ej = store.load("udl_ext_dld_rent_contracts").drop(columns=["unit_ref"], errors="ignore")
        regs = regs_from_frames(tx, ej, "mock")
        d0, d1 = deals.date.min() - timedelta(days=15), deals.date.max() + timedelta(days=65)
        real = real_regs(set(deals.place.dropna()), d0.to_pydatetime(), d1.to_pydatetime(), set(KIND.values()))
        both = pd.concat([regs, real], ignore_index=True)
        res = {"deal_fields_filled_pct": {c: round(100 * deals[c].notna().mean(), 1) for c in ["place", "dld_project", "size", "beds"]},
               "real_distractor_rows": len(real)}
        r = np.random.default_rng(20261211)
        for name, (dd, rr) in {"as_generated": (deals, regs), "real_density": (deals, both), "real_messy": messy(deals, both, r)}.items():
            m, n = match(dd, rr)
            res[name] = evaluate(m, dd, truth)
            print(f"\n== {name}  (deals {n}, registrations {len(rr):,})")
            print(pd.DataFrame(res[name]).T.to_string())
        m.to_csv(os.path.join(out_dir, "x5_matches__mock_real_messy.csv"), index=False)
    elif a.mode == "lookalike":
        res = lookalikes()
    else:
        db = cli["truestates_staging"]
        deals = load_deals(db)
        usable = deals.dropna(subset=["kind", "date", "price"])
        usable = usable[(usable.price > 0) & (usable.place.notna() | usable.dld_project.notna())]
        res = {"deals": len(deals), "with_kind_date_price": int(deals.dropna(subset=["kind", "date", "price"]).shape[0]),
               "with_place_or_dld_project": len(usable)}
        if len(usable):
            real = real_regs(set(usable.place.dropna()), (usable.date.min() - timedelta(days=15)).to_pydatetime(),
                             (usable.date.max() + timedelta(days=65)).to_pydatetime(), set(usable.kind))
            m, n = match(usable, real)
            res.update({"real_registrations_searched": len(real), **{f"status_{k}": int(v) for k, v in m.status.value_counts().items()}})
            m.to_csv(os.path.join(out_dir, "x5_matches__real.csv"), index=False)
        print(json.dumps(res, indent=1))
    json.dump(res, open(os.path.join(out_dir, f"x5_deal_matching__{a.mode}.json"), "w"), indent=1, default=str)


if __name__ == "__main__":
    main()
