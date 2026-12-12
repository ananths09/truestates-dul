"""Step 'agents': agents for all 41 orgs (D-012) + DLD broker registry + org/agent latent truth.

Existing real agency users are kept (not modified) and receive latent truth like mock agents.
BRNs are REAL (D-029): each mock agent takes a real broker number from the real office (ORN) assigned to its org in the
dld step; ~registry_stale_orn of them take one registered at another office (moved / registry lag). The mock registry
copy (udl_ext_dld_brokers) holds the real rows for those BRNs WITHOUT names. Staging users keep their CRM values.
Imperfections: BRN missing / typo in CRM, registry at another office, churn (status inactive + deletedAt).
"""
import math
from datetime import datetime, timedelta

import numpy as np

from . import config as C
from . import dld_real
from .common import LANGS, NATIONALITIES, clear, email, insert, mock, oid, person, phone, rand_time, rng, slugify
from .world import World

STEP = "agents"
AGENCY_ROLES = ["agency_agent", "agency_admin", "agency_owner", "agency"]
TEST_HINTS = ("sandbox", "test", "dev-", "xyz orga", "flipose")


def run():
    r = rng(STEP)
    W = World()
    clear(STEP, ["users", "udl_ext_dld_brokers", "udl_truth_agents"])
    mock.udl_truth_orgs.update_many({}, {"$unset": {"tier": "", "nAgents": "", "focusAreas": "", "monthlyAdBudget": "", "channelMix": ""}})

    orgs = list(mock.organizations.find({}, {"name": 1}))
    org_truth = {t["orgId"]: t for t in mock.udl_truth_orgs.find({})}
    org_orns = {t["orn"] for t in org_truth.values()}
    competitor_orns = [o["real_estate_number"] for o in mock.udl_ext_dld_offices.find({}) if o["real_estate_number"] not in org_orns]
    registry = dld_real.brokers()
    by_office = {}
    for b in registry:
        by_office.setdefault(b["real_estate_number"], []).append(b)
    reg_by_brn = {b["broker_number"]: b for b in registry}

    # ---- org sizing ----
    sizes = {}
    for o in orgs:
        n = o["name"].lower()
        if o["name"] in C.DEMO_ORG_NAMES:
            sizes[o["_id"]], tier = 35, "demo"
        elif any(h in n for h in TEST_HINTS):
            sizes[o["_id"]], tier = int(r.integers(2, 5)), "test"
        else:
            sizes[o["_id"]], tier = int(min(20, max(2, round(r.lognormal(math.log(7), 0.5))))), "agency"
        org_truth[o["_id"]]["tier"] = tier
    scale = (C.VOL["agents_total"] * C.SCALE) / sum(sizes.values())
    sizes = {k: max(2, int(round(v * scale))) for k, v in sizes.items()}

    existing = {}
    for u in mock.users.find({"roles": {"$in": AGENCY_ROLES}, "deletedAt": None, "_mock": {"$exists": False}}, {"organizationId": 1, "name": 1, "licenseNumber": 1, "createdAt": 1, "roles": 1}):
        if u.get("organizationId"):
            existing.setdefault(u["organizationId"], []).append(u)

    used_brn = set()

    def new_brn(orn):
        """a real, unused BRN: from office `orn`, or (stale / office full) from another org-free office"""
        pool = [b["broker_number"] for b in by_office.get(orn, []) if b["broker_number"] not in used_brn]
        if not pool or r.random() < C.KNOBS["registry_stale_orn"]:
            for _ in range(20):                                  # another office with free brokers
                other = competitor_orns[r.integers(len(competitor_orns))]
                alt = [b["broker_number"] for b in by_office.get(other, []) if b["broker_number"] not in used_brn]
                if alt:
                    pool = alt
                    break
        if not pool:                                             # last resort: any unused real broker
            pool = [b for b in reg_by_brn if b not in used_brn]
        b = pool[r.integers(len(pool))]
        used_brn.add(b)
        return b

    users, brokers, truths = [], [], []
    for o in orgs:
        ot = org_truth[o["_id"]]
        n_focus = 10 if ot["tier"] == "demo" else int(r.integers(3, 8))
        focus = list(r.choice(W.ids, size=min(n_focus, len(W.ids)), replace=False, p=W.pop_w))
        budget = {"demo": 120000, "test": 3000}.get(ot["tier"], float(r.lognormal(math.log(25000), 0.6)))
        mix = r.dirichlet([2.0, 1.5, 0.6, 1.8, 1.6])
        ot.update(nAgents=sizes[o["_id"]], focusAreas=focus, monthlyAdBudget=round(budget * C.SCALE, 0),
                  channelMix=dict(zip(C.CHANNELS, [round(float(x), 3) for x in mix])))
        mock.udl_truth_orgs.update_one({"orgId": o["_id"]}, {"$set": {k: ot[k] for k in ("tier", "nAgents", "focusAreas", "monthlyAdBudget", "channelMix")}})

        roster = [("real", u) for u in existing.get(o["_id"], [])]
        need = max(0, sizes[o["_id"]] - len(roster))
        manager_id = next((u["_id"] for _, u in roster if set(u.get("roles") or []) & {"agency_admin", "agency_owner"}), None)
        for k in range(need):
            roster.append(("mock", None))

        for kind, u in roster:
            if kind == "real":
                uid, name = u["_id"], u.get("name") or "Agent"
                crm_brn = (u.get("licenseNumber") or "").strip()
                brn_true = crm_brn                       # staging value kept as-is (test data; not in the real registry)
                join = u.get("createdAt") or C.START
                churn = None
            else:
                uid = oid()
                f, l = person(r)
                name = f"{f} {l}"
                join = datetime(int(r.integers(2016, 2024)), int(r.integers(1, 13)), int(r.integers(1, 28))) if r.random() < 0.4 else rand_time(r, C.START, datetime(2026, 10, 1))
                t0 = max(join, C.START)
                churn = t0 + timedelta(days=float(r.exponential(365 / C.KNOBS["agent_annual_churn"])))
                churn = churn if churn < C.END else None
                brn_true = new_brn(ot["orn"])
                crm_brn = brn_true if r.random() < C.KNOBS["agent_brn_fill"] else ""
                if crm_brn and r.random() < C.KNOBS["agent_brn_typo"]:
                    crm_brn = crm_brn[1] + crm_brn[0] + crm_brn[2:]
                role = "agency_admin" if manager_id is None else "agency_agent"
                if manager_id is None:
                    manager_id = uid
                users.append({
                    "_id": uid, "name": name, "email": email(f, l, r, "mock-agency.example"), "phone": phone(r), "whatsapp": phone(r),
                    "roles": [role], "licenseKey": "partner", "organizationId": o["_id"], "licenseNumber": crm_brn,
                    "status": "inactive" if churn else "active", "deletedAt": churn, "createdAt": join, "updatedAt": churn or C.END,
                    "dateOfJoining": join, "managerId": None if uid == manager_id else manager_id,
                    "languages": list(r.choice(LANGS, size=int(r.integers(1, 4)), replace=False)),
                    "nationality": NATIONALITIES[r.integers(len(NATIONALITIES))], "isVerified": True,
                    "publicProfile": {"slug": slugify(name) + "-" + str(uid)[-6:], "visible": True, "experienceSince": int(min(join.year, 2026) - r.integers(0, 6)),
                                      "specialties": list(r.choice(["off_plan", "ready_resale", "leasing", "luxury", "first_time_buyers"], size=2, replace=False)),
                                      "responsivenessPublic": True},
                    "preferences": {"language": "en", "currency": "AED", "areaUnit": "sqft"}, "kyc": {"status": "verified", "type": "resident"},
                })
            # latent truth
            n_home = int(r.integers(2, 5))
            fw = np.array([W.areas[a]["popularity"] for a in focus])
            home = list(r.choice(focus, size=min(n_home, len(focus)), replace=False, p=fw / fw.sum()))
            spec = r.dirichlet([3, 2, 1.5])
            truths.append({
                "userId": uid, "orgId": o["_id"], "real": kind == "real", "name": name,
                "skill": round(float(r.lognormal(0, 0.3)), 3),
                "responseMedianMin": round(float(r.lognormal(math.log(45), 0.9)), 1),
                "homeAreas": home, "specialty": {"sale": round(float(spec[0]), 3), "rental": round(float(spec[1]), 3), "offplan": round(float(spec[2]), 3)},
                "capacityLeadsPerMonth": int(r.integers(15, 60)), "loggingCompliance": round(float(r.uniform(0.4, 1.0)), 2),
                "joinAt": join, "churnAt": churn, "brnTrue": brn_true, "brnCrm": crm_brn,
                "registryOrn": (reg_by_brn.get(brn_true) or {}).get("real_estate_number"), "inRealRegistry": brn_true in reg_by_brn,
            })
            if brn_true in reg_by_brn:                                   # real registry row, no name
                brokers.append(dict(reg_by_brn[brn_true]))
    # competitor brokers: the real brokers of the competitor offices (false-positive risk for registry matching)
    for orn in competitor_orns:
        for b in by_office.get(orn, []):
            if b["broker_number"] not in used_brn:
                brokers.append(dict(b))
    insert("users", users, STEP)
    insert("udl_ext_dld_brokers", brokers, STEP)
    insert("udl_truth_agents", truths, STEP)
    print(f"  agents: {len(truths)} ({sum(t['real'] for t in truths)} real, {len(users)} mock) | churned: {sum(1 for t in truths if t['churnAt'])}")
