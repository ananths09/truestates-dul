"""Step 'listings': units (listings) for every agent, anchored to DLD registry units.

Truth (udl_truth_listings): fair value at listing, overpricing, provisional off-market date/reason
(days on market rise with overpricing and fall with area heat). Final status is set by the crm step.
Imperfections: permit / unit no. / project FK only partly filled; free-text project & community spellings.
"""
import math
from collections import defaultdict
from datetime import timedelta

import numpy as np

from . import config as C
from .common import clear, insert, mock, oid, rand_time, rng, slugify
from .s_dld import TYPE_PSF
from .world import World

STEP = "listings"
UNIT_TYPE = {"Flat": "Apartment", "Penthouse": "Penthouse", "Villa": "Villa", "Townhouse": "Townhouse"}


def run():
    r = rng(STEP)
    W = World()
    clear(STEP, ["units", "udl_truth_listings"])
    agents = list(mock.udl_truth_agents.find({}))
    proj_dev = {p["_id"]: p.get("masterDeveloper") for p in mock.projects.find({}, {"masterDeveloper": 1})}
    dev_name = {d["_id"]: d["name"] for d in mock.developers.find({}, {"name": 1})}
    proj_name = {p["_id"]: p["name"] for p in mock.projects.find({}, {"name": 1})}

    reg = {u["unit_ref"]: u for u in mock.udl_ext_dld_units.find({}, {"_id": 0})}
    by_area = defaultdict(list)
    for t in mock.udl_truth_units.find({}, {"_id": 0}):
        by_area[t["areaId"]].append(t)

    active_months = []
    for a in agents:
        s, e = max(a["joinAt"], C.START), a["churnAt"] or C.END
        active_months.append(max(0.0, (e - s).days / 30.4))
    lam = C.VOL["listings"] * C.SCALE / max(1.0, sum(active_months))

    units, truths, n = [], [], 0
    for a, am in zip(agents, active_months):
        if am <= 0:
            continue
        bias = float(r.normal(0, 0.04))                       # agent-level pricing habit
        s, e = max(a["joinAt"], C.START), a["churnAt"] or C.END
        hw = np.array([W.areas[h]["popularity"] for h in a["homeAreas"]])
        for _ in range(r.poisson(lam * am * (0.6 + 0.8 * a["skill"]))):
            t = rand_time(r, s, e)
            area = a["homeAreas"][r.choice(len(a["homeAreas"]), p=hw / hw.sum())]
            sp = np.array([a["specialty"]["sale"], a["specialty"]["rental"], a["specialty"]["offplan"]])
            kind = ["sale", "rental", "offplan"][r.choice(3, p=sp / sp.sum())]
            pool = [u for u in by_area[area] if (u["projectLaunch"] <= t < u["projectEnd"]) == (kind == "offplan")]
            if not pool:
                kind = "sale" if kind == "offplan" else kind
                pool = [u for u in by_area[area] if u["projectEnd"] <= t]
                if not pool:
                    continue
            u = pool[r.integers(len(pool))]
            d = reg[u["unit_ref"]]
            value = u["sqft"] * W.psf(area, t) * u["premium"] * TYPE_PSF[u["subType"]]
            over = float(r.normal(0.04, 0.10)) + bias
            heat = W.heat(area, t)
            if kind == "rental":
                fair = value * W.areas[area]["rentalYield"]
                ask = round(fair * (1 + over), -3)
                base_dom = 35
            else:
                fair = value
                ask = round(fair * (1 + over), -4)
                base_dom = 80
            dom = float(r.exponential(base_dom * math.exp(5 * max(over, -0.15)) / heat))
            sells = r.random() < 0.7
            off_at = t + timedelta(days=dom) if sells else t + timedelta(days=float(r.uniform(90, 200)))
            reason = ("rented" if kind == "rental" else "sold") if sells else "expired"
            if off_at > C.END:
                off_at, reason = None, "live"

            n += 1
            uid = oid()
            prof = W.profiles[area]
            beds = u["beds"]
            app_proj = u.get("appProjectId")
            linked = app_proj is not None and r.random() < C.KNOBS["listing_project_link"]
            seq = int(u["unit_ref"].split("-")[1])
            title_type = UNIT_TYPE[u["subType"]]
            comm = prof["name"] if r.random() > 0.2 else prof["name"].replace("Dubai ", "").upper()
            doc = {
                "_id": uid, "listingId": f"UN-M{n:06d}", "title": f"{'Studio' if beds == 0 else str(beds) + 'BR'} | {title_type} | {prof['name']}",
                "name": f"{title_type} in {prof['name']}", "slug": slugify(f"{beds}br-{title_type}-{prof['name']}") + f"-{n}",
                "description": f"{title_type} in {prof['name']}.", "transactionType": "rental" if kind == "rental" else "resale",
                "resaleStatus": "Secondary", "propertyStatus": "Off Plan" if kind == "offplan" else "Ready", "unitType": title_type,
                "counts": {"bedrooms": beds, "bathrooms": max(1, beds + int(r.integers(0, 2)))},
                "areas": {"totalArea": round(u["sqft"], 0)}, "areaUnit": "sq_ft", "currency": "AED",
                "city": "Dubai", "emirate": "Dubai", "state": "Dubai", "country": "United Arab Emirates",
                "communityName": comm, "buildingName": d["building_name_en"].title() if r.random() < 0.7 else d["building_name_en"],
                "locationId": prof["nodeId"], "locationPath": prof["locationPath"],
                "locationTag": {"by": "auto", "confidence": 0.9, "via": "name", "at": t},
                "organizationId": a["orgId"], "createdBy": a["userId"], "createdByRole": "agency_agent",
                "publishStatus": "Published", "publishedAt": t, "status": "Available", "isSold": False, "offersCount": 0,
                "isComplete": True, "listingQualityScore": int(r.integers(50, 96)),
                "furnishingStatus": ["Unfurnished", "Furnished", "Semi-Furnished"][r.choice(3, p=[0.55, 0.3, 0.15])],
                "createdAt": t, "updatedAt": t, "deletedAt": None,
            }
            if kind == "rental":
                doc["rentalPricing"] = {"rentAnnual": ask, "frequency": "Yearly", "cheques": int(r.choice([1, 2, 4, 6]))}
            else:
                doc["price"] = ask
            if kind == "offplan":
                doc["handoverYear"] = u["projectEnd"].year
            if linked:
                doc["project"] = app_proj
                if proj_dev.get(app_proj):
                    doc["developer"] = proj_dev[app_proj]
            elif app_proj is not None or r.random() < 0.5:
                doc["customProjectName"] = d["project_name_en"].title() if r.random() < 0.5 else proj_name.get(app_proj, d["project_name_en"])
                if app_proj and proj_dev.get(app_proj):
                    doc["customDeveloperName"] = dev_name.get(proj_dev[app_proj], "").upper()
            if r.random() < C.KNOBS["listing_permit_fill"]:
                doc["creditCharge"] = {"state": "captured", "amount": 25, "permitNumber": str(int(r.integers(10**9, 10**10)))}
            if r.random() < C.KNOBS["listing_unitno_fill"]:
                doc["unitNumber"] = [str(seq), f"A-{seq}", f"Unit {seq}", f"{seq:04d}"][r.integers(4)]
            if kind == "sale" and r.random() < C.KNOBS["listing_titledeed_fill"]:
                doc["titleDeedMeta"] = {"issuingAuthority": "DUBAI LAND DEPARTMENT", "titleDeedNumber": f"{int(r.integers(100000, 999999))}/{t.year - int(r.integers(1, 8))}"}
            units.append(doc)
            truths.append({"unitId": uid, "unitRef": u["unit_ref"], "areaId": area, "kind": kind, "agentId": a["userId"], "orgId": a["orgId"],
                           "listedAt": t, "fairValueAtList": round(fair, 0), "askAtList": ask, "overpricing": round(over, 4),
                           "provisionalOffMarketAt": off_at, "provisionalReason": reason, "beds": beds, "sqft": u["sqft"]})
    insert("units", units, STEP)
    insert("udl_truth_listings", truths, STEP)
    from collections import Counter
    print(f"  listings: {len(units)} | kinds: {dict(Counter(t['kind'] for t in truths))} | provisional: {dict(Counter(t['provisionalReason'] for t in truths))}")
