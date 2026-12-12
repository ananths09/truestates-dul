"""Step 'validate': integrity checks on the mock DB + world (before finalize). rerun_coverage(): scripts 02/04 on the mock DB (outputs suffixed __<db>)."""
import json
import os
import subprocess
from collections import Counter

import numpy as np

from . import config as C
from .common import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def check(label, ok, total):
    pct = 100 * ok / total if total else 0
    flag = "OK " if pct >= 99.5 else "!! "
    print(f"  {flag}{label:<70} {ok:>7}/{total:<7} {pct:5.1f}%")
    return {"check": label, "ok": ok, "total": total, "pct": round(pct, 2)}


def run():
    res = []
    M = {"_mock_step": "crm"}
    users = {u["_id"]: u.get("organizationId") for u in mock.users.find({}, {"organizationId": 1})}
    leads = list(mock.leads.find(M, {"assignee": 1, "organizationId": 1, "convertedOpportunity": 1}))
    res.append(check("mock leads: assignee exists and belongs to lead's org", sum(1 for l in leads if users.get(l["assignee"]) == l["organizationId"]), len(leads)))
    opp_ids = {o["_id"] for o in mock.opportunities.find(M, {"_id": 1})}
    res.append(check("converted leads -> opportunity exists", sum(1 for l in leads if l.get("convertedOpportunity") in opp_ids), sum(1 for l in leads if l.get("convertedOpportunity"))))
    sos = list(mock.salesorders.find(M))
    unit_ids = {u["_id"]: u for u in mock.units.find({"_mock_step": "listings"}, {"publishedAt": 1})}
    res.append(check("sales orders -> opportunity (crm) exists", sum(1 for s in sos if s["opportunityId"] in opp_ids), len(sos)))
    sec = [s for s in sos if s["market"] in ("secondary", "rental")]
    res.append(check("secondary/rental SOs -> listing unit exists", sum(1 for s in sec if s.get("unitId") in unit_ids), len(sec)))
    res.append(check("listing published before deal date", sum(1 for s in sec if unit_ids.get(s.get("unitId"), {}).get("publishedAt") and unit_ids[s["unitId"]]["publishedAt"] <= s["salesOrderDate"]), len(sec)))
    deals = {d["salesOrderId"]: d for d in mock.udl_truth_deals.find({})}
    tx = {t["transaction_id"] for t in mock.udl_ext_dld_transactions.find({}, {"transaction_id": 1})}
    ej = {t["contract_id"] for t in mock.udl_ext_dld_rent_contracts.find({}, {"contract_id": 1})}
    n_tx = mock.udl_ext_dld_transactions.count_documents({}); n_ej = mock.udl_ext_dld_rent_contracts.count_documents({})
    res.append(check("DLD transaction ids unique", len(tx), n_tx))
    res.append(check("Ejari contract ids unique", len(ej), n_ej))
    res.append(check("every SO has its DLD transaction / Ejari contract", sum(1 for s in sos if deals.get(s["_id"], {}).get("dldTransactionId") in tx or deals.get(s["_id"], {}).get("ejariContractId") in ej), len(sos)))
    icm_so = {i["salesOrderId"] for i in mock.icmtransactions.find(M, {"salesOrderId": 1})}
    appr = [s for s in sos if s["status"] in ("approved", "commission_eligible")]
    res.append(check("approved SOs have ICM lines", sum(1 for s in appr if s["_id"] in icm_so), len(appr)))
    agent_ids = {a["userId"] for a in mock.udl_truth_agents.find({}, {"userId": 1})}
    lst = list(mock.units.find({"_mock_step": "listings"}, {"createdBy": 1, "organizationId": 1}))
    res.append(check("mock listings: createdBy is a current agent of the listing's org", sum(1 for u in lst if u["createdBy"] in agent_ids and users.get(u["createdBy"]) == u["organizationId"]), len(lst)))
    icm_payees = [i["payeeId"] for i in mock.icmtransactions.find(M, {"payeeId": 1})]
    res.append(check("ICM payees exist in users", sum(1 for p in icm_payees if p in users), len(icm_payees)))
    ev = mock.unitevents.count_documents({"_mock_step": "portal"})
    res.append(check("portal unit events with listingAgentId (declared edge)", mock.unitevents.count_documents({"_mock_step": "portal", "listingAgentId": {"$exists": True}}), ev))
    print(f"  info: portal events with leadId (anon->lead stitched): {mock.unitevents.count_documents({'_mock_step': 'portal', 'leadId': {'$exists': True}})}/{ev}")

    # DLD price sanity: realised median psf per modelled area vs latent anchor (generator-side link unit_ref -> area)
    import pandas as pd
    truth = {str(t["nodeId"]): t["anchorPsf"] for t in mock.udl_truth_areas.find({})}
    ua = {u["unit_ref"]: str(u["areaId"]) for u in mock.udl_truth_units.find({}, {"unit_ref": 1, "areaId": 1})}
    t = pd.DataFrame(list(mock.udl_ext_dld_transactions.find({"instance_date": {"$gte": __import__("datetime").datetime(2026, 4, 1)}},
                                                              {"unit_ref": 1, "meter_sale_price": 1, "_id": 0})))
    t["area"] = t.unit_ref.map(ua)
    ratios = (t.groupby("area").meter_sale_price.median() * 0.092903 / t.groupby("area").area.first().map(truth)).dropna()
    print(f"  info: DLD realised psf / anchor psf (2026-Q2..Q4): median {ratios.median():.2f}, p10 {ratios.quantile(.1):.2f}, p90 {ratios.quantile(.9):.2f} ({len(ratios)} areas)")
    anchors = Counter(a["anchorSource"] for a in mock.udl_truth_areas.find({}, {"anchorSource": 1}))
    real_units = mock.udl_truth_units.count_documents({"realDldUnit": True})
    print(f"  info: area anchors {dict(anchors)} | real DLD units {real_units}/{mock.udl_truth_units.count_documents({})} | "
          f"real-DLD projects {mock.udl_truth_project_map.count_documents({'realDld': True})}/{mock.udl_truth_project_map.count_documents({})}")

    counts = {c: mock[c].count_documents({"_mock": {"$exists": True}}) for c in sorted(set(mock.list_collection_names())) if mock[c].find_one({"_mock": {"$exists": True}})}
    print("  mock docs per collection:", json.dumps(counts))
    os.makedirs(os.path.join(ROOT, "data", "profile"), exist_ok=True)
    json.dump({"checks": res, "mock_counts": counts}, open(os.path.join(ROOT, "data", "profile", f"mock_validation__{C.MOCK_DB}.json"), "w"), indent=1, default=str)



def rerun_coverage():
    """Scripts 02/04 against the mock DB (called by finalize, so they see the final, schema-clean DB)."""
    env = {**os.environ, "MONGO_DB": C.MOCK_DB}
    for sc in ["02_join_coverage.py", "04_declared_vs_populated.py"]:
        out = subprocess.run([os.path.join(ROOT, ".venv", "bin", "python"), os.path.join(ROOT, "scripts", sc)], env=env, capture_output=True, text=True, cwd=ROOT)
        print(out.stdout[-2500:] if sc.startswith("04") else "  (02 join coverage written)", out.stderr[-800:])
