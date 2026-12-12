"""Step 'reference' + world-model accessors used by all later steps (D-017).

Area model (latent truth in udl_truth_areas):
  psf(area, month)  = real anchor price/sqft * index(month) / index(2026-06)
                      anchor = median real DLD AED/sqm (truestates_r2, Mar-Sep 2026) of the place, resolved with the
                      location crosswalk v1 (D-029); falls back to real listing median, then synthetic
  index             = exp(cumsum(monthly log growth)), growth switches at REGIME_SHIFT_AT for ~30% of areas
  dld demand/month  = demand_base * seasonality * heat(month), heat rises with current growth
"""
import csv
import math
import os
from collections import Counter, defaultdict
from datetime import datetime

import numpy as np

from . import config as C
from .common import MONTHS, clear, insert, mock, month_index, norm, rng, src

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
XWALK = os.path.join(ROOT, "reference", "location_crosswalk_v1.csv")
SQM_PER_SQFT = 0.092903
VILLA_HINTS = ("ranches", "hills", "meadows", "springs", "emirates hills", "mudon", "tilal", "villanova", "valley", "barari",
               "jumeirah park", "jumeirah islands", "lagoons", "arabian", "victory", "the oasis", "al furjan", "town square")
STEP = "reference"


def build_reference():
    r = rng(STEP)
    clear(STEP, ["udl_area_crosswalk", "udl_area_profile", "udl_truth_areas"])
    xw = list(csv.DictReader(open(XWALK)))
    insert("udl_area_crosswalk", [{k: (float(v) if k == "confidence" else (v == "True") if k == "needs_review" else v)
                                   for k, v in row.items()} for row in xw], STEP)

    from . import dld_real                                     # real DLD (truestates_r2) via crosswalk v1
    nodes = {str(n["_id"]): n for n in mock.locationnodes.find({})}
    market = dld_real.node_market()
    LOC = dld_real.LOC
    mk = lambda nid: market.get(LOC.rep(nid))

    # candidate scoring: places with real DLD sales by volume, then listing-heavy communities; one node per place
    real_units = Counter(str(u.get("locationId")) for u in src.units.find({"deletedAt": None}, {"locationId": 1}))
    score = Counter()
    for nid, m in market.items():
        score[nid] += 1000 + m["vol"] / 50
    for nid, c in real_units.items():
        n = nodes.get(nid)
        if n and n.get("level") == "community" and n.get("emirateName") == "Dubai":
            score[nid] += 10 * c
    chosen, places = [], set()
    for nid, _ in score.most_common():
        if nid in nodes and nodes[nid].get("emirateName") == "Dubai" and nodes[nid].get("level") in ("community", "subcommunity") \
                and LOC.rep(nid) not in places:
            chosen.append(nid)
            places.add(LOC.rep(nid))
        if len(chosen) == C.N_AREAS:
            break

    # listing-based psf fallback
    unit_psf = defaultdict(list)
    for u in src.units.find({"deletedAt": None, "transactionType": "resale", "price": {"$gt": 0}}, {"price": 1, "areas": 1, "areaUnit": 1, "locationId": 1}):
        a = (u.get("areas") or {}).get("totalArea") or 0
        if a and a > 200:
            sqft = a / SQM_PER_SQFT if u.get("areaUnit") == "sq_m" else a
            unit_psf[str(u.get("locationId"))].append(u["price"] / sqft)

    ref_m = month_index(datetime(2026, 6, 1))
    shift_m = month_index(C.REGIME_SHIFT_AT)
    shifted = set(r.choice(chosen, size=int(round(C.KNOBS["regime_shift_share"] * len(chosen))), replace=False))
    raw_demand = {nid: math.log1p((mk(nid) or {}).get("vol", 0) / 10) + r.uniform(1.5, 3.0) for nid in chosen}
    tot = sum(raw_demand.values())

    profiles, truths = [], []
    for nid in chosen:
        n = nodes[nid]
        m = mk(nid)
        dld = m["area_name"] if m else None
        if m and m["psf"] and m["n_window"] >= 30:
            anchor, anchor_src = float(m["psf"]), "real_dld_r2_median"
        elif len(unit_psf[nid]) >= 3:
            anchor, anchor_src = float(np.median(unit_psf[nid])), "real_listing_median"
        else:
            anchor, anchor_src = float(r.lognormal(math.log(1400), 0.3)), "synthetic"
        anchor = float(min(max(anchor, 600), 6000))
        g_pre = float(r.normal(0.10, 0.05))
        g_post = float(r.normal(-0.04, 0.04)) if nid in shifted else float(g_pre * r.uniform(0.6, 1.0))
        logg = [((g_pre if m < shift_m else g_post) / 12) + r.normal(0, 0.006) for m in range(len(MONTHS))]
        idx = np.exp(np.cumsum(logg))
        psf = (anchor * idx / idx[ref_m]).round(1).tolist()
        heat = [float(min(1.6, max(0.5, 1 + 3 * ((g_pre if m < shift_m else g_post) - 0.05)))) for m in range(len(MONTHS))]
        villa_share = 0.6 if any(h in n["name"].lower() for h in VILLA_HINTS) else 0.08
        profiles.append({
            "nodeId": n["_id"], "name": n["name"], "slug": n.get("slug"), "level": n["level"], "emirate": n.get("emirateName"),
            "dldAreaName": dld or n["name"], "dldAreaId": m["area_id"] if m else None, "dldMasterProjects": m["masters"] if m else [],
            "placeNodeId": LOC.rep(nid), "dldNameSynthetic": dld is None, "villaShare": villa_share,
            "locationPath": list(n.get("ancestors") or []) + [n["_id"]],
        })
        truths.append({
            "nodeId": n["_id"], "name": n["name"], "dldAreaName": dld or n["name"], "placeNodeId": LOC.rep(nid), "realDldSales2025p": (m or {}).get("vol", 0),
            "anchorPsf": round(anchor, 1), "anchorSource": anchor_src,
            "growthPre": round(g_pre, 4), "growthPost": round(g_post, 4), "regimeShift": nid in shifted, "shiftAt": C.REGIME_SHIFT_AT,
            "demandBase": C.VOL["dld_sales_per_month"] * C.SCALE * raw_demand[nid] / tot,
            "rentalYield": float(min(0.09, max(0.045, r.normal(0.065, 0.008)))),
            "psfByMonth": psf, "heatByMonth": heat, "popularity": raw_demand[nid],
            "months": [m.strftime("%Y-%m") for m in MONTHS],
        })
    insert("udl_area_profile", profiles, STEP)
    insert("udl_truth_areas", truths, STEP)
    print(f"  areas: {len(chosen)} | shifted: {len(shifted)} | anchors: {Counter(t['anchorSource'] for t in truths)}")


# ---------------- accessors for later steps ----------------
class World:
    def __init__(self):
        self.areas = {str(t["nodeId"]): t for t in mock.udl_truth_areas.find({})}
        self.profiles = {str(p["nodeId"]): p for p in mock.udl_area_profile.find({})}
        self.ids = list(self.areas)
        pop = np.array([self.areas[i]["popularity"] for i in self.ids])
        self.pop_w = pop / pop.sum()

    def psf(self, area_id, t):
        a = self.areas[area_id]
        m = min(max(month_index(t), 0), len(a["psfByMonth"]) - 1)
        return a["psfByMonth"][m]

    def heat(self, area_id, t):
        a = self.areas[area_id]
        m = min(max(month_index(t), 0), len(a["heatByMonth"]) - 1)
        return a["heatByMonth"][m]

    def growth_at(self, area_id, t):
        a = self.areas[area_id]
        return a["growthPre"] if t < C.REGIME_SHIFT_AT else a["growthPost"]
