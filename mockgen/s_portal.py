"""Step 'portal': visitor journeys on truestates.ai driven by latent intent (udl_truth_customers).

visitor -> sessions -> searches (filters, incl. zero-result) -> views (dwell) -> favourite/share -> enquiry
Registration happens at first favourite/enquiry (p=0.65) or occasionally at random; events before registration
carry only anonId (realistic anonymous -> known gap). Enquiries go to udl_truth_portal_enquiries for the crm step.
Outputs: users (role user), udl_portal_sessions, udl_portal_search_events, unitevents (+sessionId, dwellMs), wishlists, suggestlogs.
"""
import math
from bisect import bisect_right
from collections import defaultdict
from datetime import timedelta

import numpy as np

from . import config as C
from .common import clear, email, insert, mock, oid, person, phone, rand_time, rng, sigmoid, anon_id
from .world import World

STEP = "portal"
UA = {"mobile": "Mozilla/5.0 (iPhone; CPU iPhone OS 18_1 like Mac OS X) Mobile/15E148", "desktop": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/131.0"}
CHANNELS = (["organic", "direct", "paid_social", "paid_search", "referral", "email"], [0.35, 0.2, 0.15, 0.15, 0.05, 0.1])
PERSONA = {"investor": (0.30, "buy", (2.0, 3.0)), "end_user": (0.45, "buy", (2.0, 3.5)), "tenant": (0.25, "rent", (2.5, 3.0))}


def run():
    r = rng(STEP)
    W = World()
    clear(STEP, ["users", "udl_portal_sessions", "udl_portal_search_events", "unitevents", "wishlists", "suggestlogs",
                 "udl_truth_customers", "udl_truth_portal_enquiries"])

    # listings index: (area, purpose) -> list of (listedAt, offAt, truth, doc-lite)
    docs = {u["_id"]: u for u in mock.units.find({"_mock_step": "listings"}, {"price": 1, "rentalPricing": 1, "counts": 1, "listingQualityScore": 1, "unitType": 1})}
    idx = defaultdict(list)
    for t in mock.udl_truth_listings.find({}):
        purpose = "rent" if t["kind"] == "rental" else "buy"
        d = docs[t["unitId"]]
        price = d.get("price") or (d.get("rentalPricing") or {}).get("rentAnnual")
        idx[(t["areaId"], purpose)].append((t["listedAt"], t["provisionalOffMarketAt"] or C.END, t, price, d))
    for k in idx:
        idx[k].sort(key=lambda x: x[0])
    starts = {k: [x[0] for x in v] for k, v in idx.items()}

    def active(area, purpose, t):
        lst = idx.get((area, purpose), [])
        hi = bisect_right(starts.get((area, purpose), []), t)
        return [x for x in lst[:hi] if x[1] > t]

    n_vis = int(C.VOL["visitors"] * C.SCALE)
    span = (C.END - C.START).total_seconds()
    users, sessions, searches, events, wish, suggests, truths, enquiries = [], [], [], [], [], [], [], []
    pers_names = list(PERSONA)
    pers_p = [PERSONA[p][0] for p in pers_names]

    for v in range(n_vis):
        # arrival skewed later (platform growth)
        x = math.log(1 + r.random() * (math.e ** 1.2 - 1)) / 1.2
        t0 = C.START + timedelta(seconds=x * span)
        persona = pers_names[r.choice(3, p=pers_p)]
        purpose = PERSONA[persona][1] if not (persona == "end_user" and r.random() < 0.1) else "rent"
        a, b = PERSONA[persona][2]
        intent = float(r.beta(1, 6)) if r.random() < 0.5 else float(r.beta(a, b))       # half are casual browsers
        heat_w = np.array([W.areas[i]["popularity"] * W.heat(i, t0) for i in W.ids])
        pref = list(r.choice(W.ids, size=int(r.integers(1, 4)), replace=False, p=heat_w / heat_w.sum()))
        beds = int(r.choice([0, 1, 2, 3, 4], p=[0.12, 0.33, 0.3, 0.17, 0.08]))
        typical = np.median([x[3] for ar in pref for x in idx.get((ar, purpose), []) if x[3]] or [1_500_000 if purpose == "buy" else 90_000])
        budget = float(typical * r.lognormal(0, 0.35))
        aid = anon_id(r)
        n_sess = int(min(15, 1 + r.poisson(1 + 4 * intent)))
        journey = float(r.exponential(30))
        sess_times = sorted(t0 + timedelta(days=float(r.uniform(0, journey))) for _ in range(n_sess))
        device = "mobile" if r.random() < 0.65 else "desktop"
        user_id, reg_at, n_enq, fav_units = None, None, 0, []
        first, last = person(r)

        def register(t):
            nonlocal user_id, reg_at
            if user_id is None:
                user_id, reg_at = oid(), t
                users.append({"_id": user_id, "name": f"{first} {last}", "email": email(first, last, r), "phone": phone(r) if r.random() < 0.7 else None,
                              "roles": ["user"], "licenseKey": "customer", "status": "active", "isVerified": True, "createdAt": t, "updatedAt": t,
                              "deletedAt": None, "kyc": {"status": "unverified", "type": "resident" if r.random() < 0.7 else "non-resident"},
                              "preferences": {"language": "en", "currency": "AED", "areaUnit": "sqft"}})

        for si, st in enumerate(sess_times):
            if st >= C.END or n_enq >= 2:
                break
            if user_id is None and r.random() < 0.03:
                register(st)
            sid = f"s-{aid[:8]}-{si}"
            ch = CHANNELS[0][r.choice(6, p=CHANNELS[1])]
            cur = st
            n_s = 1 + int(r.poisson(0.8))
            cands = []
            for k in range(n_s):
                area = pref[r.integers(len(pref))] if r.random() > 0.1 else W.ids[r.integers(len(W.ids))]
                lo, hi = budget * float(r.uniform(0.5, 0.8)), budget * float(r.uniform(1.05, 1.4))
                res = [x for x in active(area, purpose, cur) if x[3] and lo <= x[3] <= hi and abs((x[4].get("counts") or {}).get("bedrooms", beds) - beds) <= 1]
                searches.append({"sessionId": sid, "anonId": aid, "userId": user_id, "at": cur, "purpose": purpose, "locationIds": [W.profiles[area]["nodeId"]],
                                 "bedroomsMin": max(0, beds - 1), "bedroomsMax": beds + 1, "priceMin": round(lo, -3), "priceMax": round(hi, -3),
                                 "propertyTypes": ["Villa"] if W.profiles[area]["villaShare"] > 0.5 and r.random() < 0.6 else ["Apartment"],
                                 "resultCount": len(res), "device": device})
                if k == 0 and r.random() < 0.3:
                    suggests.append({"q": W.profiles[area]["name"][: int(r.integers(3, 10))].lower(), "purpose": purpose, "resultCount": len(res), "createdAt": cur})
                cands += res
                cur += timedelta(seconds=float(r.uniform(20, 120)))
            n_views, n_fav, best = 0, 0, None
            if cands:
                att = np.array([math.exp(-4 * x[2]["overpricing"]) * (1 + (x[4].get("listingQualityScore") or 70) / 100) for x in cands])
                k = int(min(len(cands), r.poisson(1.5 + 4 * intent) + 1))
                pick = r.choice(len(cands), size=k, replace=False, p=att / att.sum())
                for j in pick:
                    x = cands[j]
                    fit = max(0.0, 1 - abs(x[3] / budget - 0.95))
                    dwell = float(r.lognormal(math.log(30 + 150 * intent * (0.5 + fit)), 0.6))
                    ev = {"type": "view", "unit": x[2]["unitId"], "user": user_id, "anonId": aid, "createdAt": cur, "updatedAt": cur, "source": "web",
                          "referrer": "https://truestates.ai/", "userAgent": UA[device], "ip": f"10.{r.integers(0, 255)}.{r.integers(0, 255)}.{r.integers(1, 255)}",
                          "sessionId": sid, "dwellMs": int(dwell * 1000)}
                    events.append(ev)
                    n_views += 1
                    if best is None or dwell * (0.5 + fit) > best[0]:
                        best = (dwell * (0.5 + fit), x, fit)
                    cur += timedelta(seconds=dwell + float(r.uniform(5, 40)))
                    if r.random() < 0.04 + 0.25 * intent * fit:
                        if user_id is None and r.random() < 0.65:
                            register(cur)
                        events.append({**ev, "_id": oid(), "type": "favorite", "user": user_id, "dwellMs": None, "createdAt": cur, "updatedAt": cur})
                        if user_id:
                            fav_units.append((x[2]["unitId"], purpose))
                        n_fav += 1
                    if r.random() < 0.02 + 0.05 * intent:
                        events.append({**ev, "_id": oid(), "type": "share", "dwellMs": None, "createdAt": cur, "updatedAt": cur})
            enquired = False
            if best and r.random() < sigmoid(-4.4 + 5 * intent + 0.8 * best[2] + 0.15 * si):
                if user_id is None and r.random() < 0.65:
                    register(cur)
                n_enq += 1
                enquired = True
                x = best[1]
                kind = "Make an Offer" if purpose == "buy" and intent > 0.7 and r.random() < 0.3 else ["Property Showcase", "TruEstates", "Website"][r.choice(3, p=[0.35, 0.4, 0.25])]
                enquiries.append({"enquiryId": f"enq-{aid[:8]}-{si}", "sessionId": sid, "anonId": aid, "userId": user_id, "unitId": x[2]["unitId"],
                                  "orgId": x[2]["orgId"], "listingAgentId": x[2]["agentId"], "areaId": x[2]["areaId"], "at": cur, "type": kind,
                                  "purpose": purpose, "intent": intent, "budget": budget, "beds": beds, "persona": persona, "fit": best[2],
                                  "name": f"{first} {last}", "registeredAt": reg_at})
            sessions.append({"sessionId": sid, "anonId": aid, "userId": user_id, "startedAt": st, "endedAt": cur, "device": device, "channel": ch,
                             "nSearches": n_s, "nViews": n_views, "nFavorites": n_fav, "enquired": enquired})
        if user_id and fav_units:
            wish.append({"user": user_id, "units": list({u for u, p in fav_units if p == "buy"}), "rentals": list({u for u, p in fav_units if p == "rent"}),
                         "projects": [], "createdAt": reg_at, "updatedAt": C.END})
        truths.append({"anonId": aid, "userId": user_id, "registeredAt": reg_at, "persona": persona, "purpose": purpose, "intent": round(intent, 4),
                       "budget": round(budget, -3), "prefAreas": pref, "beds": beds, "arrivalAt": t0, "nSessions": len(sess_times), "enquiries": n_enq,
                       "name": f"{first} {last}"})

    insert("users", users, STEP)
    insert("udl_portal_sessions", sessions, STEP)
    insert("udl_portal_search_events", searches, STEP)
    insert("unitevents", events, STEP)
    insert("wishlists", wish, STEP)
    insert("suggestlogs", suggests, STEP)
    insert("udl_truth_customers", truths, STEP)
    insert("udl_truth_portal_enquiries", enquiries, STEP)
    print(f"  visitors {n_vis} | registered {len(users)} | sessions {len(sessions)} | events {len(events)} | enquiries {len(enquiries)} | zero-result searches {sum(1 for s in searches if s['resultCount'] == 0)}/{len(searches)}")
