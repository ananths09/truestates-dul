"""Step 'crm': leads -> assignment -> activities -> viewings -> opportunities (+stage events) -> sales orders -> ICM,
plus KPI targets, final listing status, DLD/Ejari records for our deals, and UnitEvent.leadId backfill.

Lead sources: portal enquiries (udl_truth_portal_enquiries), ad platform leads (udl_ext_ad_spend_daily),
offline (referral / walk-in / agency profile). Funnel probabilities are latent truth (D-017):
  contact  = s(2.2 + 1.0*intent - 0.5*ln(1+response_hours))
  qualify  = s(-1.6 + 3.2*intent + 0.4*skill_z)
  viewing  = s(-0.6 + 2.0*intent + 0.6*community_fit + 0.4*skill_z + 0.6*(heat-1))
  offer    = s(-1.0 + 2.0*intent + 0.4*skill_z - 3.0*overpricing)
  win      = s( 0.0 + 1.5*intent + 0.5*skill_z + 0.4*community_fit)
"""
import hashlib
import math
from bisect import bisect_right
from collections import Counter, defaultdict
from datetime import timedelta

import numpy as np
from pymongo import UpdateMany, UpdateOne

from . import config as C
from .common import MONTHS, NATIONALITIES, clear, email, insert, mock, oid, person, phone, rand_time, rng, sigmoid
from .world import World

STEP = "crm"
STAGE_PROB = {"New": 10, "Viewing": 25, "Offer": 50, "Transfer": 80, "Won": 100, "Lost": 0}
STAGE_FC = {"New": "Pipeline", "Viewing": "Pipeline", "Offer": "Best Case", "Transfer": "Commit", "Won": "Closed", "Lost": "Omitted"}
LOSS = ["Price", "Lost to competitor", "Financing", "Changed requirements", "Unresponsive"]


def h(s):
    return hashlib.sha1(s.encode()).hexdigest()[:16]


def run():
    r = rng(STEP)
    W = World()
    colls = ["leads", "activities", "appointments", "opportunities", "udl_opportunity_stage_events", "salesorders", "icmtransactions",
             "kpitargets", "udl_ext_dld_transactions", "udl_ext_dld_rent_contracts", "udl_truth_leads", "udl_truth_deals"]
    clear(STEP, colls)
    # reset listing finalisation + event backfill from previous runs
    mock.units.update_many({"_mock_step": "listings"}, {"$set": {"publishStatus": "Published", "status": "Available", "isSold": False},
                                                        "$unset": {"unpublishedAt": "", "soldAt": ""}})
    mock.unitevents.update_many({"_mock_step": "portal"}, {"$unset": {"leadId": "", "listingAgentId": "", "listingOrganizationId": ""}})
    mock.udl_ext_dld_transactions.update_many({"_attributed": {"$exists": True}}, {"$unset": {"_attributed": ""}})

    agents = {a["userId"]: a for a in mock.udl_truth_agents.find({})}
    by_org = defaultdict(list)
    for a in agents.values():
        by_org[a["orgId"]].append(a)
    org_t = {o["orgId"]: o for o in mock.udl_truth_orgs.find({})}
    managers = {u["organizationId"]: u["_id"] for u in mock.users.find({"roles": "agency_admin", "_mock_step": "agents"}, {"organizationId": 1})}
    lst = {t["unitId"]: t for t in mock.udl_truth_listings.find({})}
    ldoc = {u["_id"]: u for u in mock.units.find({"_mock_step": "listings"}, {"price": 1, "rentalPricing": 1, "project": 1, "developer": 1, "title": 1})}
    for uid, t in lst.items():
        d = ldoc[uid]
        t["ask"] = d.get("price") or (d.get("rentalPricing") or {}).get("rentAnnual")
    users_by_id = {u["_id"]: u for u in mock.users.find({"_mock_step": "portal"}, {"email": 1, "phone": 1, "name": 1})}
    visitors = list(mock.udl_truth_customers.find({}, {"anonId": 1, "userId": 1, "prefAreas": 1, "arrivalAt": 1, "name": 1, "intent": 1}))
    proj_map = {p["project_number"]: p.get("appProjectId") for p in mock.udl_truth_project_map.find({})}
    proj_dev = {p["_id"]: p.get("masterDeveloper") for p in mock.projects.find({}, {"masterDeveloper": 1})}
    unit_area = {u["unit_ref"]: u["areaId"] for u in mock.udl_truth_units.find({}, {"unit_ref": 1, "areaId": 1})}   # generator-side link (truth)

    def active_agents(org, t):
        return [a for a in by_org.get(org, []) if a["joinAt"] <= t and (a["churnAt"] is None or a["churnAt"] > t)]

    # ------------------------------------------------------------------ 1. lead specs
    specs = []

    def new_person():
        f, l = person(r)
        return {"name": f"{f} {l}", "email": email(f, l, r), "phone": phone(r), "nationality": NATIONALITIES[r.integers(len(NATIONALITIES))]}

    for e in mock.udl_truth_portal_enquiries.find({}):
        u = users_by_id.get(e.get("userId")) or {}
        p = {"name": e["name"], "email": u.get("email") or email(*e["name"].split(" ", 1), r), "phone": u.get("phone") or phone(r),
             "nationality": NATIONALITIES[r.integers(len(NATIONALITIES))]}
        specs.append({"channel": "portal", "source": e["type"], "org": e["orgId"], "area": e["areaId"], "t": e["at"], "purpose": e["purpose"],
                      "intent": e["intent"], "budget": e["budget"], "beds": e["beds"], "persona": e["persona"], "unit": e["unitId"],
                      "listingAgent": e["listingAgentId"], "userId": e.get("userId"), "anonId": e["anonId"], "person": p, "campaign": None,
                      "visitorAnon": e["anonId"]})
    for row in mock.udl_ext_ad_spend_daily.find({"platform_leads": {"$gt": 0}}, {"date": 1, "platform": 1, "campaign_id": 1, "organizationId": 1,
                                                                               "target_location_id": 1, "platform_leads": 1}):
        ch = C.CHANNELS[row["platform"]]
        area = str(row["target_location_id"])
        for _ in range(int(r.binomial(row["platform_leads"], C.KNOBS["crm_receives_platform_leads"]))):
            t = row["date"] + timedelta(hours=float(r.uniform(7, 23)))
            if t >= C.END:
                continue
            purpose = "rent" if r.random() < (0.35 if row["platform"] in ("meta", "tiktok") else 0.25) else "buy"
            p, uid, anon = new_person(), None, None
            if r.random() < C.KNOBS["ad_visitor_overlap"]:
                v = visitors[r.integers(len(visitors))]
                if v.get("userId") in users_by_id:          # same person: identical email -> resolvable by hash only
                    u = users_by_id[v["userId"]]
                    p = {"name": u["name"], "email": u["email"], "phone": u.get("phone") or phone(r), "nationality": p["nationality"]}
                    anon = v["anonId"]
            specs.append({"channel": row["platform"], "source": ch["source"], "org": row["organizationId"], "area": area, "t": t, "purpose": purpose,
                          "intent": float(r.beta(*ch["intent"])), "budget": None, "beds": int(r.choice([0, 1, 2, 3, 4], p=[0.12, 0.33, 0.3, 0.17, 0.08])),
                          "persona": "tenant" if purpose == "rent" else ("investor" if r.random() < 0.4 else "end_user"), "unit": None,
                          "listingAgent": None, "userId": None, "anonId": None, "person": p,
                          "campaign": row["campaign_id"] if r.random() >= C.KNOBS["lead_campaign_id_lost"] else None, "visitorAnon": anon})
    orgs = list(org_t)
    ow = np.array([org_t[o].get("nAgents", 1) for o in orgs], float)
    for _ in range(int(C.VOL["offline_leads"] * C.SCALE)):
        o = orgs[r.choice(len(orgs), p=ow / ow.sum())]
        kind = ["Referral", "Walk-in", "Website - Agency Profile"][r.choice(3, p=[0.5, 0.2, 0.3])]
        a, b = {"Referral": (3, 3), "Walk-in": (2.5, 3), "Website - Agency Profile": (2, 3.5)}[kind]
        purpose = "rent" if r.random() < 0.3 else "buy"
        specs.append({"channel": "offline", "source": kind, "org": o, "area": org_t[o]["focusAreas"][r.integers(len(org_t[o]["focusAreas"]))],
                      "t": rand_time(r, C.START, C.END), "purpose": purpose, "intent": float(r.beta(a, b)), "budget": None,
                      "beds": int(r.choice([0, 1, 2, 3, 4], p=[0.12, 0.33, 0.3, 0.17, 0.08])),
                      "persona": "tenant" if purpose == "rent" else ("investor" if r.random() < 0.4 else "end_user"), "unit": None, "listingAgent": None,
                      "userId": None, "anonId": None, "person": new_person(), "campaign": None, "visitorAnon": None})
    # duplicates: same person enquires again (often other org)
    for s in list(specs):
        if r.random() < C.KNOBS["duplicate_lead_rate"]:
            d = dict(s)
            d["t"] = s["t"] + timedelta(days=float(r.uniform(1, 30)))
            if d["t"] < C.END:
                if r.random() < 0.5:
                    d["org"] = orgs[r.choice(len(orgs), p=ow / ow.sum())]
                d["dupOf"] = True
                specs.append(d)
    specs.sort(key=lambda s: s["t"])

    # listing availability index for allocation (by org, area, purpose)
    avail = defaultdict(list)
    for uid, t in lst.items():
        if t["kind"] != "offplan" or True:
            avail[(t["orgId"], t["areaId"], "rent" if t["kind"] == "rental" else "buy")].append(t)
    taken = {}

    def typical(area, purpose):
        xs = [t["ask"] for (o, a, p), v in avail.items() if a == area and p == purpose for t in v[:50] if t["ask"]]
        return float(np.median(xs)) if xs else (1_500_000 if purpose == "buy" else 90_000)

    typ_cache = {}
    offplan_tx = defaultdict(list)
    for tx in mock.udl_ext_dld_transactions.find({"reg_type_en": "Off-Plan Properties", "_mock_step": "dld"}, {"instance_date": 1, "area_name_en": 1, "actual_worth": 1, "project_number": 1, "unit_ref": 1, "transaction_id": 1}):
        a = unit_area.get(tx.get("unit_ref"))
        if a:
            offplan_tx[a].append(tx)
    for a in offplan_tx:
        offplan_tx[a].sort(key=lambda x: x["instance_date"])
    op_dates = {a: [x["instance_date"] for x in v] for a, v in offplan_tx.items()}
    attributed = set()

    # ------------------------------------------------------------------ 2. simulate
    leads, acts, appts, opps, stage_ev, sos, icm, tdeals, tleads, new_tx, new_rent = [], [], [], [], [], [], [], [], [], [], []
    unit_updates = {}
    so_n, run_ids = 0, {}

    def act(lead_id, opp_id, ag, t, typ, subject, dur, org):
        if t >= C.END or r.random() > ag["loggingCompliance"]:
            return
        ent, eid = ("Opportunity", opp_id) if opp_id else ("Lead", lead_id)
        acts.append({"type": typ, "subject": subject, "body": subject, "entity": ent, "entityId": eid, "whatId": eid, "whatType": ent,
                     "whoId": ag["userId"], "whoType": "User", "assignee": ag["userId"], "createdBy": ag["userId"], "organizationId": org,
                     "status": "completed", "completedAt": t, "createdAt": t, "updatedAt": t, "deletedAt": None, "durationMinutes": dur,
                     "direction": "outbound"})

    for i, s in enumerate(specs):
        org = s["org"]
        pool = active_agents(org, s["t"])
        if not pool:
            continue
        la = agents.get(s["listingAgent"])
        if la and la in pool and r.random() < 0.7:
            ag = la
        else:
            spec_pool = [a for a in pool if s["area"] in a["homeAreas"]]
            ag = spec_pool[r.integers(len(spec_pool))] if spec_pool and r.random() < 0.6 else pool[r.integers(len(pool))]
        if s["budget"] is None:
            k = (s["area"], s["purpose"])
            typ_cache.setdefault(k, typical(*k))
            s["budget"] = typ_cache[k] * float(r.lognormal(0, 0.35))
        z = math.log(ag["skill"]) / 0.3
        fit = 1.0 if s["area"] in ag["homeAreas"] else 0.0
        heat = W.heat(s["area"], s["t"])
        over = lst[s["unit"]]["overpricing"] if s["unit"] in lst else float(r.normal(0.04, 0.1))
        resp_min = float(r.lognormal(math.log(ag["responseMedianMin"]), 0.7)) + (600 if s["t"].hour >= 21 else 0)
        intent = s["intent"]
        p = {"contact": sigmoid(2.2 + 1.0 * intent - 0.5 * math.log1p(resp_min / 60)),
             "qualify": sigmoid(-1.6 + 3.2 * intent + 0.4 * z),
             "viewing": sigmoid(-0.6 + 2.0 * intent + 0.6 * fit + 0.4 * z + 0.6 * (heat - 1)),
             "offer": sigmoid(-1.0 + 2.0 * intent + 0.4 * z - 3.0 * over),
             "win": sigmoid(0.0 + 1.5 * intent + 0.5 * z + 0.4 * fit)}
        lead_id = oid()
        t0 = s["t"]
        logs = [{"_id": oid(), "action": "Created", "description": "Lead created", "timestamp": t0, "user": None}]
        stage_reached, fail_at, opp_id = "new", None, None
        t_contact = t0 + timedelta(minutes=resp_min)
        # contact attempts / response
        n_attempts = 1 + int(r.poisson(1.0))
        for k in range(n_attempts):
            ta = t0 + timedelta(minutes=resp_min * (1 + k * 3))
            act(lead_id, None, ag, ta, "call" if r.random() < 0.6 else "whatsapp", "First response" if k == 0 else "Follow-up attempt",
                int(r.integers(1, 6)), org)
        times = {}
        if t_contact < C.END and r.random() < p["contact"]:
            stage_reached, times["contact"] = "contacted", t_contact
            logs.append({"_id": oid(), "action": "status-updated", "description": "Status changed to Prospect", "timestamp": t_contact, "user": ag["userId"]})
            act(lead_id, None, ag, t_contact + timedelta(minutes=5), "call", "Discovery call", int(r.integers(5, 20)), org)
            t_q = t_contact + timedelta(days=float(r.uniform(0.5, 5)))
            if t_q < C.END and r.random() < p["qualify"]:
                stage_reached, times["qualify"] = "qualified", t_q
                opp_id = oid()
                logs.append({"_id": oid(), "action": "status-updated", "description": "Status changed to Converted", "timestamp": t_q, "user": ag["userId"]})
                t_v = t_q + timedelta(days=float(r.uniform(2, 14)))
                for k in range(int(r.poisson(1 + 2 * intent))):
                    act(lead_id, opp_id, ag, rand_time(r, t_q, min(t_v, C.END)), ["whatsapp", "email", "call"][r.integers(3)], "Shared options", int(r.integers(2, 8)), org)
                if t_v < C.END and r.random() < p["viewing"]:
                    stage_reached, times["viewing"] = "viewing", t_v
                    t_o = t_v + timedelta(days=float(r.uniform(2, 20)))
                    if t_o < C.END and r.random() < p["offer"]:
                        stage_reached, times["offer"] = "offer", t_o
                        act(lead_id, opp_id, ag, t_o, "email", "Offer submitted", int(r.integers(5, 15)), org)
                        t_c = t_o + timedelta(days=float(r.uniform(3, 15) if s["purpose"] == "rent" else r.uniform(7, 45)))
                        if t_c < C.END and r.random() < p["win"]:
                            stage_reached, times["won"] = "won", t_c
                        elif t_c < C.END:
                            fail_at = ("offer", t_c)
                    elif t_o < C.END:
                        fail_at = ("viewing", t_o)
                elif t_v < C.END:
                    fail_at = ("qualified", t_v)
            elif t_q < C.END:
                fail_at = ("contacted", t_q)
                logs.append({"_id": oid(), "action": "status-updated", "description": "Status changed to Disqualified", "timestamp": t_q, "user": ag["userId"]})

        # ---- unit allocation for winners
        unit_t, market, price, dld_tx = None, None, None, None
        if stage_reached == "won":
            t_c = times["won"]
            cands = []
            if s["unit"] in lst and s["unit"] not in taken:
                cands = [lst[s["unit"]]]
            if not cands:
                cands = [x for x in avail[(org, s["area"], s["purpose"])] if x["unitId"] not in taken and x["listedAt"] <= t_c
                         and (x["provisionalOffMarketAt"] is None or x["provisionalOffMarketAt"] > t_c - timedelta(days=30))]
                cands.sort(key=lambda x: abs((x["ask"] or 0) - s["budget"]))
                cands = cands[:3]
            if cands:
                unit_t = cands[0]
                taken[unit_t["unitId"]] = t_c
                market = "rental" if unit_t["kind"] == "rental" else "secondary"
                price = round(unit_t["ask"] * (1 - float(r.uniform(0, 0.03 if market == "rental" else 0.05))), -3)
            elif s["purpose"] == "buy" and offplan_tx.get(s["area"]) and r.random() < 0.6:
                lo = bisect_right(op_dates[s["area"]], t_c - timedelta(days=20))
                hi = bisect_right(op_dates[s["area"]], t_c + timedelta(days=20))
                free = [x for x in offplan_tx[s["area"]][lo:hi] if x["transaction_id"] not in attributed]
                if free:
                    dld_tx = free[r.integers(len(free))]
                    attributed.add(dld_tx["transaction_id"])
                    market, price, t_c = "primary", dld_tx["actual_worth"], dld_tx["instance_date"]
                    times["won"] = t_c
            if market is None:
                stage_reached, fail_at = "offer", ("offer", t_c)          # no stock -> lost to competitor
        won = stage_reached == "won"

        # ---- viewing appointment
        if "viewing" in times:
            vu = unit_t["unitId"] if unit_t else (s["unit"] if s["unit"] in lst else None)
            if vu is None:
                c = avail.get((org, s["area"], s["purpose"]))
                vu = c[r.integers(len(c))]["unitId"] if c else None
            tv = times["viewing"]
            appts.append({"type": "viewing", "title": f"Viewing - {s['person']['name']}", "startTime": tv, "endTime": tv + timedelta(minutes=45),
                          "status": "completed" if r.random() > 0.1 else "cancelled", "ownerId": ag["userId"], "createdBy": ag["userId"],
                          "organizationId": org, "relatedTo": {"entity": "Opportunity", "entityId": opp_id}, "relatedUnit": vu,
                          "viewing": {"units": [{"unitId": vu}] if vu else [], "formBOnFile": bool(r.random() < 0.7)}, "timezone": "Asia/Dubai",
                          "attendees": [], "createdAt": tv - timedelta(days=2), "updatedAt": tv})
            act(lead_id, opp_id, ag, tv, "meeting", "Property viewing", int(r.integers(30, 75)), org)

        # ---- opportunity + stage events
        if opp_id:
            seq = [("New", times["qualify"])]
            if "viewing" in times:
                seq.append(("Viewing", times["viewing"]))
            if "offer" in times:
                seq.append(("Offer", times["offer"]))
            if won:
                if market != "rental":
                    seq.append(("Transfer", times["won"] - timedelta(days=float(r.uniform(2, 6)))))
                seq.append(("Won", times["won"]))
            elif fail_at:
                seq.append(("Lost", fail_at[1]))
            prev = None
            for st, ts in seq:
                stage_ev.append({"opportunityId": opp_id, "organizationId": org, "fromStage": prev, "toStage": st, "at": ts, "by": ag["userId"]})
                prev = st
            final = seq[-1][0]
            amount = price or round(s["budget"], -3)
            rt = {"rental": "re-rental", "primary": "re-offplan"}.get(market, "re-rental" if s["purpose"] == "rent" else "re-sale")
            opps.append({"_id": opp_id, "name": f"{s['person']['name']} - {s['beds']}BR {W.profiles[s['area']]['name']}", "amount": amount,
                         "assignee": ag["userId"], "ownerId": ag["userId"], "createdBy": ag["userId"], "organizationId": org, "stage": final,
                         "probability": STAGE_PROB[final], "forecastCategory": STAGE_FC[final], "isClosed": final in ("Won", "Lost"),
                         "isWon": final == "Won", "wonAt": times.get("won") if won else None,
                         "closeDate": times.get("won") or (fail_at[1] if fail_at else times["qualify"] + timedelta(days=float(r.uniform(30, 90)))),
                         "lossReason": LOSS[r.integers(len(LOSS))] if final == "Lost" else None, "leadSource": s["source"],
                         "convertedFromLead": lead_id, "sourceLeads": [lead_id], "leadPersonKey": f"lead:{lead_id}",
                         "property": unit_t["unitId"] if unit_t else None, "recordTypeId": rt, "type": "New Business",
                         "createdAt": times["qualify"], "updatedAt": seq[-1][1], "deletedAt": None})

        # ---- deal artefacts
        if won:
            so_n += 1
            so_id, t_c = oid(), times["won"]
            pct = {"secondary": 2, "rental": 5, "primary": int(r.integers(4, 8))}[market]
            comm = round(price * pct / 100, 2)
            listing_agent = unit_t["agentId"] if unit_t else None
            app_proj = proj_map.get(dld_tx["project_number"]) if dld_tx else (ldoc[unit_t["unitId"]].get("project") if unit_t else None)
            dev = proj_dev.get(app_proj) if app_proj else (ldoc[unit_t["unitId"]].get("developer") if unit_t else None)
            recent = (C.END - t_c).days < 30
            status = ["draft", "confirmed"][r.integers(2)] if recent else ("approved" if r.random() < 0.7 else "commission_eligible")
            sos.append({"_id": so_id, "orderNumber": f"SO-M{so_n:06d}", "name": f"{s['person']['name']} - {market}", "customerName": s["person"]["name"],
                        "organizationId": org, "market": market, "recordTypeId": market, "status": status, "price": price, "totalPrice": price,
                        "commissionPct": pct, "commissionBasis": "sale_price", "sourceCommissionAmount": comm, "sourceCommissionRatePct": pct,
                        "commissionPayer": {"secondary": "Seller", "rental": "Landlord", "primary": "Developer"}[market],
                        "transferFee": {"authority": "DLD", "ratePct": 0 if market == "rental" else 4, "amount": 0 if market == "rental" else round(price * 0.04, 2)},
                        "sellingAgentId": ag["userId"], "listingAgentId": listing_agent, "listedByAgencyId": org,
                        "unitId": unit_t["unitId"] if unit_t else None, "projectId": app_proj, "developerId": dev, "opportunityId": opp_id,
                        "opportunitySource": "crm", "opportunityLinked": True, "salesOrderDate": t_c, "emirate": "Dubai", "currency": "AED",
                        "isExternal": False, "commissionEligible": status in ("approved", "commission_eligible"), "createdAt": t_c, "updatedAt": t_c})
            reg_t = t_c + timedelta(days=float(r.uniform(0, 10)))
            if market == "secondary":
                ud = mock.udl_ext_dld_units.find_one({"unit_ref": unit_t["unitRef"]})
                txid = f"1-11-{reg_t.year}-D{so_n:06d}"
                new_tx.append({"transaction_id": txid, "instance_date": reg_t, "trans_group_en": "Sales", "procedure_name_en": "Sell",
                               "property_type_en": ud["property_type_en"], "property_sub_type_en": ud["property_sub_type_en"], "reg_type_en": "Existing Properties",
                               "area_id": ud.get("area_id"), "area_name_en": ud["area_name_en"], "master_project_en": ud.get("master_project_en"),
                               "project_number": ud["project_number"], "project_name_en": ud["project_name_en"],
                               "building_name_en": ud["building_name_en"], "rooms_en": ud["rooms_en"], "procedure_area": ud["actual_area"], "actual_worth": price,
                               "meter_sale_price": round(price / ud["actual_area"], 2), "has_parking": True, "unit_ref": ud["unit_ref"], "source": "market"})
                tdeals.append({"salesOrderId": so_id, "dldTransactionId": txid, "unitRef": unit_t["unitRef"], "market": market})
            elif market == "rental":
                ud = mock.udl_ext_dld_units.find_one({"unit_ref": unit_t["unitRef"]})
                cid = f"CNTM{reg_t.year}S{so_n:06d}"
                new_rent.append({"contract_id": cid, "contract_reg_type_en": "New", "contract_start_date": reg_t, "contract_end_date": reg_t + timedelta(days=365),
                                 "contract_amount": price, "annual_amount": price, "area_id": ud.get("area_id"), "area_name_en": ud["area_name_en"],
                                 "master_project_en": ud.get("master_project_en"), "project_number": ud["project_number"],
                                 "project_name_en": ud["project_name_en"], "property_type_en": ud["property_type_en"],
                                 "ejari_property_sub_type_en": ud["property_sub_type_en"], "rooms": ud["rooms_en"], "actual_area": ud["actual_area"],
                                 "unit_ref": ud["unit_ref"], "source": "market"})
                tdeals.append({"salesOrderId": so_id, "ejariContractId": cid, "unitRef": unit_t["unitRef"], "market": market})
            else:
                tdeals.append({"salesOrderId": so_id, "dldTransactionId": dld_tx["transaction_id"], "unitRef": dld_tx["unit_ref"], "market": market})
            if status in ("approved", "commission_eligible"):
                period = t_c.strftime("%Y-%m")
                run_id = run_ids.setdefault((org, period), oid())
                lines = [(ag["userId"], "Selling Agent", "base", 0.5)] if listing_agent in (None, ag["userId"]) else \
                        [(ag["userId"], "Selling Agent", "base", 0.3), (listing_agent, "Listing Agent", "base", 0.2)]
                mgr = managers.get(org)
                if mgr and mgr != ag["userId"]:
                    lines.append((mgr, "Manager", "manager_override", 0.05))
                for payee, role, kind, share in lines:
                    amt = int(round(comm * share * 100))
                    icm.append({"payeeId": payee, "payeeType": "user", "participantRole": role, "kind": kind, "rate": share, "basisAmount": comm,
                                "amountMinor": amt, "grossMinor": amt, "netMinor": amt, "deductionMinor": 0, "currency": "AED", "moneyScale": "icm_2dp",
                                "period": period, "earnedAt": t_c, "payableAt": t_c + timedelta(days=30), "salesOrderId": so_id, "organizationId": org,
                                "calculationRunId": run_id, "lineKey": f"{so_id}:{payee}:{kind}", "active": True,
                                "commissionNumber": f"CM-{so_n:06d}-{role[:1]}", "createdAt": t_c})

        # ---- lead doc
        status = {"new": "New Lead", "contacted": "Prospect", "qualified": "Converted", "viewing": "Converted", "offer": "Converted", "won": "Converted"}[stage_reached]
        if fail_at and fail_at[0] == "contacted":
            status = "Disqualified"
        perceived = intent + float(r.normal(0, 0.2))
        fn, ln = s["person"]["name"].split(" ", 1)
        lead = {"_id": lead_id, "fullName": s["person"]["name"], "lastName": ln, "email": s["person"]["email"], "phoneNumber": s["person"]["phone"],
                "countryCode": "+971", "leadSource": None if r.random() < C.KNOBS["lead_source_missing"] else s["source"], "status": status,
                "assignee": ag["userId"], "organizationId": org, "createdAt": t0, "updatedAt": logs[-1]["timestamp"], "deletedAt": None,
                "serviceType": "Rent" if s["purpose"] == "rent" else "Buy",
                "propertyType": "Villa" if W.profiles[s["area"]]["villaShare"] > 0.5 and r.random() < 0.6 else "Apartment",
                "budget": int(round(s["budget"], -3)), "bedrooms": {"min": max(0, s["beds"] - 1), "max": s["beds"] + 1},
                "preferredLocation": W.profiles[s["area"]]["name"], "clientType": None if s["persona"] == "tenant" else s["persona"],
                "intentLevel": ("high" if perceived > 0.6 else "medium" if perceived > 0.35 else "low") if r.random() < 0.35 else None,
                "nationality": s["person"]["nationality"], "message": "", "logs": logs,
                "dedupeKeys": [f"e:{h(s['person']['email'].lower())}", f"p:{s['person']['phone'][-9:]}"],
                "customFields": {k: v for k, v in {"campaignId": s["campaign"], "channel": s["channel"]}.items() if v}}
        if s["userId"]:
            lead["userId"] = s["userId"]
        if s["anonId"] and r.random() < C.KNOBS["anon_stitch_rate"]:
            lead["anonId"] = s["anonId"]
        if s["unit"] in lst:
            lead["associatedProperty"] = s["unit"]
            lead["associatedPropertyType"] = "Rental" if lst[s["unit"]]["kind"] == "rental" else "Property"
            lead["sourceListing"] = {"unitId": s["unit"]}
        if opp_id:
            lead.update(convertedOpportunity=opp_id, convertedAt=times["qualify"], conversionActorId=ag["userId"])
        leads.append(lead)
        tleads.append({"leadId": lead_id, "channel": s["channel"], "intent": round(intent, 4), "persona": s["persona"], "agentId": ag["userId"],
                       "communityFit": fit, "responseMinutes": round(resp_min, 1), "probs": {k: round(v, 4) for k, v in p.items()},
                       "stageReached": stage_reached, "won": won, "visitorAnonId": s["visitorAnon"], "personKey": h(s["person"]["email"].lower()),
                       "duplicate": bool(s.get("dupOf")), "areaId": s["area"]})

    # ------------------------------------------------------------------ 3. KPI targets
    targets = []
    existing_t = {(t["organizationId"], t["userId"], t["period"]) for t in mock.kpitargets.find({"_mock": {"$exists": False}}, {"organizationId": 1, "userId": 1, "period": 1})}
    for a in agents.values():
        for m in MONTHS:
            if a["joinAt"] <= m and (a["churnAt"] is None or a["churnAt"] > m) and (a["orgId"], a["userId"], m.strftime("%Y-%m")) not in existing_t:
                targets.append({"organizationId": a["orgId"], "userId": a["userId"], "period": m.strftime("%Y-%m"), "periodType": "monthly",
                                "yearStartMonth": 1, "currency": "AED", "recordTypeId": "secondary", "creditBasis": "sourceCommissionAmount",
                                "scope": "own", "targetAmount": int(round(a["capacityLeadsPerMonth"] * 900 * float(r.uniform(0.8, 1.2)), -3)),
                                "createdAt": m})

    insert("leads", leads, STEP)
    insert("activities", acts, STEP)
    insert("appointments", appts, STEP)
    insert("opportunities", opps, STEP)
    insert("udl_opportunity_stage_events", stage_ev, STEP)
    insert("salesorders", sos, STEP)
    insert("icmtransactions", icm, STEP)
    insert("kpitargets", targets, STEP)
    insert("udl_ext_dld_transactions", new_tx, STEP)
    insert("udl_ext_dld_rent_contracts", new_rent, STEP)
    insert("udl_truth_leads", tleads, STEP)
    insert("udl_truth_deals", tdeals, STEP)

    # ------------------------------------------------------------------ 4. finalise listings
    ops, tops = [], []
    for uid, t in lst.items():
        if uid in taken:
            off, reason = taken[uid], ("rented" if t["kind"] == "rental" else "sold")
            closed_by_us = True
        else:
            off, reason, closed_by_us = t["provisionalOffMarketAt"], t["provisionalReason"], False
        if reason == "live" or off is None:
            continue
        if reason == "expired":
            ops.append(UpdateOne({"_id": uid}, {"$set": {"publishStatus": "Unpublished", "status": "Unavailable", "unpublishedAt": off, "updatedAt": off}}))
        else:
            ops.append(UpdateOne({"_id": uid}, {"$set": {"publishStatus": "Rented" if reason == "rented" else "Sold", "status": "Unavailable" if reason == "rented" else "Sold",
                                                       "isSold": reason == "sold", "unpublishedAt": off, "updatedAt": off}}))
        tops.append(UpdateOne({"unitId": uid}, {"$set": {"finalOffMarketAt": off, "finalReason": reason, "closedByTruestatesDeal": closed_by_us}}))
    if ops:
        mock.units.bulk_write(ops, ordered=False)
        mock.udl_truth_listings.bulk_write(tops, ordered=False)
    # drop portal events that fall after a listing left the market
    final_off = {uid: (taken.get(uid) or t["provisionalOffMarketAt"]) for uid, t in lst.items()}
    dels = [UpdateMany({"unit": uid, "createdAt": {"$gt": off}, "_mock_step": "portal"}, {"$set": {"_drop": True}}) for uid, off in final_off.items() if off]
    if dels:
        mock.unitevents.bulk_write(dels, ordered=False)
        n_drop = mock.unitevents.delete_many({"_drop": True}).deleted_count
        print(f"  dropped {n_drop} portal events after listing off-market")

    # ------------------------------------------------------------------ 5. declared-but-empty edges now populated
    eops = []
    for l in leads:
        if l.get("anonId"):
            eops.append(UpdateMany({"anonId": l["anonId"], "createdAt": {"$lte": l["createdAt"]}, "_mock_step": "portal", "leadId": {"$exists": False}},
                                   {"$set": {"leadId": l["_id"]}}))
    for uid, t in lst.items():
        eops.append(UpdateMany({"unit": uid, "_mock_step": "portal"}, {"$set": {"listingAgentId": t["agentId"], "listingOrganizationId": t["orgId"]}}))
    if eops:
        mock.unitevents.bulk_write(eops, ordered=False)
    won = sum(1 for t in tleads if t["won"])
    print(f"  leads {len(leads)} | won {won} ({100 * won / max(1, len(leads)):.1f}%) | opps {len(opps)} | SOs {len(sos)} {dict(Counter(s['market'] for s in sos))}"
          f" | activities {len(acts)} | viewings {len(appts)} | listings taken by our deals {len(taken)}")
