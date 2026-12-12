"""
build_notebook_02.py - generates notebooks/02_mock_first_insights.ipynb
First pass at "what meaning can be extracted": answers PRD questions on the MOCK DB (truestates_udl_mock) and scores
each method against ground truth (udl_truth_*, local files data/mock_world/ - D-022). All numbers are MOCK (P7) - they validate methods, not the market.

  .venv/bin/python scripts/build_notebook_02.py
  (cd notebooks && ../.venv/bin/jupyter nbconvert --to notebook --execute --inplace 02_mock_first_insights.ipynb)
"""
import os

import nbformat as nbf

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "notebooks", "02_mock_first_insights.ipynb")
cells = []
md = lambda s: cells.append(nbf.v4.new_markdown_cell(s.strip()))
code = lambda s: cells.append(nbf.v4.new_code_cell(s.strip()))

md("""
# 02 - First insights on the mock unified data (MOCK DATA)

> **Every number here is synthetic** (`truestates_udl_mock`, generator `mockgen/`, plan `docs/09_MOCK_DATA_PLAN.md`).
> The point is to show *what can be answered and how* once sources are unified, and to check each method against the
> latent ground truth (`udl_truth_*`), which analytics code must never use as an input.
>
> **Where things live (D-022):** the mock DB holds only staging's collections and fields. The answer key, the simulated
> external feeds (DLD, ads, clickstream) and the manifest of which docs are mock are local files in `data/mock_world/`
> (`mockgen/store.py`).
>
> **Re-anchored on real DLD (D-029):** area price levels, DLD area ids/names, master projects, project numbers/names and
> unit attributes come from the real registry (`truestates_r2`) via the v1 crosswalks; agents carry real BRNs and orgs
> real ORNs. All *activity* (transactions, rents, listings, leads, deals, performance) is still simulated. DLD rows are
> mapped to app places with the real location crosswalk (`udl/crosswalk.py`), exactly as production would.

| § | PRD question / capability | Sources unified |
|---|---|---|
| 1 | Coverage: staging vs mock (what "good data" looks like) | all |
| 2 | End-to-end funnel ad spend → commission, by channel | ads + CRM + deals |
| 3 | Agent: which new leads first? (lead score vs arrival order) | CRM + portal behaviour |
| 4 | Buyer: is the asking price fair? | listings + DLD + crosswalk |
| 5 | Agency: which agents should cover a community? | CRM + listings + location |
| 6 | Developer / in-house: market-shift detection | DLD + crosswalk |
| 7 | Agency: revenue outlook and runway | pipeline + targets |
| 8 | Agent / agency identity against the real DLD registry (X6) | CRM users + real `dld_brokers` |
""")
code("""
import json, math, os
from pathlib import Path
from datetime import datetime, timedelta
import sys
import numpy as np, pandas as pd
from pymongo import MongoClient

ROOT = Path.cwd().parent if Path.cwd().name == "notebooks" else Path.cwd()
db = MongoClient(os.environ.get("MONGO_URI", "mongodb://localhost:27017"), datetime_conversion="DATETIME_AUTO")["truestates_udl_mock"]
pd.set_option("display.width", 200, "display.max_columns", 30)
df = lambda c, q=None, p=None: pd.DataFrame(list(db[c].find(q or {}, p)))
sys.path.insert(0, str(ROOT))
from mockgen import store                     # local world store: answer key + simulated external feeds + mock manifest
from udl.crosswalk import Locations           # real X1 location crosswalk (DLD area_id / master project -> app node), D-029
LOC = Locations()
W = store.load
def dfm(c, step, q=None, p=None):             # mock docs of one generator step (manifest), optional extra filter
    return df(c, {"_id": {"$in": list(store.mock_ids(c, step))}, **(q or {})}, p)

def auc(y, s):
    y, s = np.asarray(y, bool), np.asarray(s, float)
    r = pd.Series(s).rank().values
    n1, n0 = y.sum(), (~y).sum()
    return (r[y].sum() - n1 * (n1 + 1) / 2) / (n1 * n0)
print("docs in mock DB (staging clone + mock):", db.command("dbstats")["objects"], "| mock docs (manifest):", len(store.read(store.MANIFEST)))
""")

md("## 1. Coverage: staging vs mock")
code("""
a = pd.DataFrame(json.load(open(ROOT / "data/profile/join_coverage.json")))
b = pd.DataFrame(json.load(open(ROOT / "data/profile/join_coverage__truestates_udl_mock.json")))
m = a.merge(b, on=["group", "check"], suffixes=("_staging", "_mock"))
m[m.group.isin(["identity_agent", "identity_customer", "identity_unit", "crm_funnel"])][["group", "check", "pct_staging", "pct_mock", "den_mock"]]
""")

md("## 2. Ad spend → leads → deals → commission, by channel")
code("""
spend = W("udl_ext_ad_spend_daily", ["platform", "spend_aed", "platform_leads"]).groupby("platform").agg(spend=("spend_aed", "sum"), platform_leads=("platform_leads", "sum")).reset_index()
camp = W("udl_ext_ad_campaigns", ["campaign_id", "platform"]).set_index("campaign_id").platform.to_dict()
src2plat = {"Meta Ads": "meta", "Google Ads": "google", "TikTok Ads": "tiktok", "Property Finder": "propertyfinder", "Bayut": "bayut"}
leads = dfm("leads", "crm", None, {"leadSource": 1, "customFields": 1, "convertedOpportunity": 1, "createdAt": 1})
leads["campaignId"] = leads["customFields"].map(lambda x: (x or {}).get("campaignId"))
# attribution: campaign id first, then leadSource (UTM-lost leads) - this is the unification rule
leads["platform"] = leads["campaignId"].map(camp).fillna(leads["leadSource"].map(src2plat))
so = dfm("salesorders", "crm", None, {"opportunityId": 1, "sourceCommissionAmount": 1, "status": 1})
opp2lead = dfm("opportunities", "crm", None, {"convertedFromLead": 1}).set_index("_id").convertedFromLead.to_dict()
so["leadId"] = so["opportunityId"].map(opp2lead)
deals = so.merge(leads[["_id", "platform"]], left_on="leadId", right_on="_id", how="left")
g = deals.groupby("platform").agg(deals=("leadId", "count"), commission=("sourceCommissionAmount", "sum"))
crm_leads = leads.groupby("platform").size().rename("crm_leads")
t = spend.set_index("platform").join(crm_leads).join(g).fillna(0)
t["CPL"] = t.spend / t.crm_leads
t["win_rate_%"] = 100 * t.deals / t.crm_leads
t["cost_per_deal"] = t.spend / t.deals
t["ROAS_commission/spend"] = t.commission / t.spend
print("campaign-id attribution rate on ad leads:", round(leads.loc[leads.platform.isin(src2plat.values()), "campaignId"].notna().mean(), 3))
t.round(1).sort_values("ROAS_commission/spend", ascending=False)
""")
md("""
**Reading it:** the win-rate ranking recovers the latent channel quality (`mockgen/config.py` `CHANNELS[*].intent`: portals > Google > Meta > TikTok).
But cost per lead differs 3-5x, so the cheapest cost per *deal* and the best commission ROAS sit with the cheaper channels.
Neither CPL nor win rate alone is the right lens: spend has to be joined to closed commission, which is impossible today (no spend data, H4).
Absolute AED levels reflect the budget calibration factor stored in `udl_truth_orgs.adBudgetCalibration` (local store).
""")

md("## 3. Lead score: which leads first? (train before 2026-03, test after)")
code("""
L = dfm("leads", "crm", None, {"leadSource": 1, "userId": 1, "anonId": 1, "createdAt": 1, "budget": 1, "intentLevel": 1, "serviceType": 1, "sourceListing": 1})
T = W("udl_truth_leads", ["leadId", "won", "intent", "channel"])
L = L.merge(T, left_on="_id", right_on="leadId")
# unit events (app DB) + dwell/session from the clickstream sidecar (fields the app schema does not have)
E = df("unitevents", {"leadId": {"$exists": True}}, {"leadId": 1, "type": 1}).merge(store.sidecar("unitevents"), on="_id", how="left")
ev = E.groupby("leadId").agg(views=("type", lambda t: (t == "view").sum()), favs=("type", lambda t: (t == "favorite").sum()),
                             dwell_s=("dwellMs", lambda x: x.fillna(0).sum() / 1000), sessions=("sessionId", "nunique")).reset_index().rename(columns={"leadId": "_id"})
L = L.merge(ev.rename(columns={"_id": "leadId"}), on="leadId", how="left").fillna({"views": 0, "favs": 0, "dwell_s": 0, "sessions": 0})
X = pd.DataFrame({
    "portal_account": L.userId.notna().astype(float),
    "log_views": np.log1p(L.views), "log_dwell": np.log1p(L.dwell_s), "favs": np.minimum(L.favs, 5), "log_sessions": np.log1p(L.sessions),
    "src_offer": (L.leadSource == "Make an Offer").astype(float), "src_portal": L.leadSource.isin(["Property Finder", "Bayut"]).astype(float),
    "src_google": (L.leadSource == "Google Ads").astype(float), "src_social": L.leadSource.isin(["Meta Ads", "TikTok Ads"]).astype(float),
    "src_referral": (L.leadSource == "Referral").astype(float), "agent_high": (L.intentLevel == "high").astype(float), "agent_low": (L.intentLevel == "low").astype(float),
})
y = L.won.values.astype(float)
train = (L.createdAt < datetime(2026, 3, 1)).values
mu, sd = X[train].mean(), X[train].std().replace(0, 1)
Z = ((X - mu) / sd).values
w, b = np.zeros(Z.shape[1]), 0.0
for _ in range(3000):                     # plain logistic regression, gradient descent
    p = 1 / (1 + np.exp(-(Z[train] @ w + b)))
    w -= 0.1 * (Z[train].T @ (p - y[train]) / train.sum() + 1e-3 * w)
    b -= 0.1 * (p - y[train]).mean()
score = 1 / (1 + np.exp(-(Z @ w + b)))
test = ~train
res = pd.DataFrame({"method": ["arrival order (today)", "lead score (observable features)", "oracle: true latent intent"],
                    "AUC_test": [0.5, auc(y[test], score[test]), auc(y[test], L.intent.values[test])]})
display(res.round(3))
k = int(0.2 * test.sum())
top = np.argsort(-score[test])[:k]
print(f"test leads {test.sum()} | base win rate {y[test].mean():.3f} | win rate in top-20% by score {y[test][top].mean():.3f} (lift {y[test][top].mean() / y[test].mean():.1f}x)")
print("corr(score, true intent):", round(np.corrcoef(score, L.intent)[0, 1], 3))
pd.Series(w, index=X.columns).sort_values().round(2)
""")

md("## 4. Price fairness: listing ask vs DLD comparables (via crosswalk)")
code("""
tx = W("udl_ext_dld_transactions", ["reg_type_en", "area_id", "master_project_en", "instance_date", "meter_sale_price", "rooms_en"]); tx = tx[tx.reg_type_en == "Existing Properties"].copy()
tx["nodeId"] = [LOC.resolve(a, m)[0] for a, m in zip(tx.area_id, tx.master_project_en)]   # production method: X1 v1
print(f"DLD resale rows resolved to an app place: {tx.nodeId.notna().mean():.1%}")
tx["psf"] = tx.meter_sale_price * 0.092903
tx["ym"] = tx.instance_date.dt.to_period("Q")
comp = tx.groupby(["nodeId", "ym"]).psf.median()
U = dfm("units", "listings", {"transactionType": "resale", "propertyStatus": "Ready"}, {"price": 1, "areas": 1, "locationId": 1, "publishedAt": 1, "unpublishedAt": 1, "publishStatus": 1})
U["psf"] = U.price / U.areas.map(lambda a: a["totalArea"])
U["key"] = list(zip(U.locationId.astype(str).map(LOC.rep), (U.publishedAt - pd.offsets.QuarterBegin(1)).dt.to_period("Q")))
U["dld_psf"] = U.key.map(lambda k: comp.get(k))
U = U.dropna(subset=["dld_psf"])
U["fairness"] = U.psf / U.dld_psf - 1
TL = W("udl_truth_listings", ["unitId", "overpricing"])
U = U.merge(TL, left_on="_id", right_on="unitId")
print(f"ready resale listings with a DLD comparable: {len(U)} | corr(fairness, TRUE overpricing) = {np.corrcoef(U.fairness, U.overpricing)[0, 1]:.2f}")
U["band"] = pd.cut(U.fairness, [-1, -0.05, 0.05, 0.15, 5], labels=["below market", "fair (±5%)", "5-15% above", ">15% above"])
U["sold"] = U.publishStatus.eq("Sold")
U["dom_days"] = (U.unpublishedAt - U.publishedAt).dt.days.where(U.sold)
U.groupby("band", observed=True).agg(listings=("_id", "count"), sold_share=("sold", "mean"), median_days_on_market=("dom_days", "median")).round(2)
""")
md("Unit-mix differences (beds, premium) add noise; segmenting comparables by rooms/size bands is the next refinement.")

md("## 5. Agent × community: does local track record predict conversion?")
code("""
TLd = W("udl_truth_leads", ["leadId", "agentId", "areaId", "won", "communityFit"])
Ld = dfm("leads", "crm", None, {"createdAt": 1})
TLd = TLd.merge(Ld, left_on="leadId", right_on="_id").sort_values("createdAt")
# observable 'experience': agent's prior won deals in the same community before this lead (no truth used)
seen, exp = {}, []
for r in TLd.itertuples():
    k = (r.agentId, r.areaId)
    exp.append(seen.get(k, 0))
    if r.won:
        seen[k] = seen.get(k, 0) + 1
TLd["prior_local_wins"] = exp
TLd["experience"] = pd.cut(TLd.prior_local_wins, [-1, 0, 2, 1000], labels=["none", "1-2", "3+"])
display(TLd.groupby("experience", observed=True).won.agg(["count", "mean"]).round(3).rename(columns={"mean": "win_rate"}))
print("truth check - win rate by latent community fit:")
TLd.groupby("communityFit").won.mean().round(3)
""")
md("Recommendation for Q1: rank agents per community by (prior local wins, recent response time, current load) - each is observable once CRM, listings and location are unified.")

md("## 6. Market-shift detection from DLD prices vs true regime shifts")
code("""
truth = W("udl_truth_areas", ["nodeId", "name", "regimeShift", "growthPre", "growthPost"]); truth["place"] = truth.nodeId.astype(str).map(LOC.rep)
m = W("udl_ext_dld_transactions", ["area_id", "master_project_en", "instance_date", "meter_sale_price"])
m["place"] = [LOC.resolve(a, mp)[0] for a, mp in zip(m.area_id, m.master_project_en)]
m["month"] = m.instance_date.dt.to_period("M").dt.to_timestamp()
s = m.dropna(subset=["place"]).groupby(["place", "month"]).meter_sale_price.median().reset_index()
out = []
cut = pd.Timestamp("2025-10-01")
for a, g in s.groupby("place"):
    g = g.sort_values("month")
    x = (g.month - g.month.min()).dt.days.values / 365
    lp = np.log(g.meter_sale_price.values)
    pre, post = g.month < cut, g.month >= cut
    if pre.sum() > 6 and post.sum() > 4:
        sp, so_ = np.polyfit(x[pre], lp[pre], 1)[0], np.polyfit(x[post], lp[post], 1)[0]
        out.append({"place": a, "slope_pre": sp, "slope_post": so_, "drop": sp - so_})
d = pd.DataFrame(out).merge(truth, on="place")
d["flagged"] = d["drop"] > 0.08
tp = (d.flagged & d.regimeShift).sum(); fp = (d.flagged & ~d.regimeShift).sum(); fn = (~d.flagged & d.regimeShift).sum()
print(f"areas {len(d)} | true shifts {d.regimeShift.sum()} | flagged {d.flagged.sum()} | precision {tp / max(1, tp + fp):.2f} | recall {tp / max(1, tp + fn):.2f}")
d.sort_values("drop", ascending=False)[["name", "slope_pre", "slope_post", "drop", "flagged", "regimeShift"]].round(3).head(15)
""")

md("## 7. Revenue outlook and runway (demo orgs)")
code("""
orgs = {o["_id"]: o["name"] for o in db.organizations.find({"name": {"$in": ["Andstone Realty", "XYZ Broker Agency"]}}, {"name": 1})}
O = dfm("opportunities", "crm", {"organizationId": {"$in": list(orgs)}, "isClosed": False}, {"organizationId": 1, "amount": 1, "probability": 1, "recordTypeId": 1, "closeDate": 1})
O = O[O.closeDate >= datetime(2026, 9, 1)]   # exclude stale open deals
O["pct"] = O.recordTypeId.map({"re-rental": 5, "re-offplan": 5}).fillna(2)
O["weighted_commission"] = O.amount * O.probability / 100 * O.pct / 100
# mock records only: the cloned REAL staging targets/orders for these demo orgs contain outliers (see the cell below)
K = dfm("kpitargets", "crm", {"organizationId": {"$in": list(orgs)}, "period": {"$in": ["2026-10", "2026-11", "2026-12"]}}, {"organizationId": 1, "targetAmount": 1})
won = pd.DataFrame(list(db.salesorders.aggregate([{"$match": {"_id": {"$in": list(store.mock_ids("salesorders", "crm"))}, "organizationId": {"$in": list(orgs)}, "salesOrderDate": {"$gte": datetime(2026, 9, 1)}}},
        {"$group": {"_id": "$organizationId", "commission_last_3m": {"$sum": "$sourceCommissionAmount"}}}])))
r = O.groupby("organizationId").weighted_commission.sum().to_frame().join(K.groupby("organizationId").targetAmount.sum().rename("target_last_3m")).join(won.set_index("_id"))
r["pipeline_coverage_vs_quarterly_target"] = r.weighted_commission / r.target_last_3m
r["attainment_last_3m"] = r.commission_last_3m / r.target_last_3m
r.index = r.index.map(orgs)
r.round(2)
""")
code("""
# why the hygiene layer matters: REAL staging records cloned into the same orgs
real_t = df("kpitargets", {"_id": {"$nin": list(store.mock_ids("kpitargets"))}, "organizationId": {"$in": list(orgs)}}, {"targetAmount": 1})
real_so = df("salesorders", {"_id": {"$nin": list(store.mock_ids("salesorders"))}, "organizationId": {"$in": list(orgs)}}, {"totalPrice": 1, "status": 1})
print("real staging targets: n =", len(real_t), "| max targetAmount =", f"{real_t.targetAmount.max():,.0f}")
print("real staging sales orders: n =", len(real_so), "| max totalPrice =", f"{real_so.totalPrice.max():,.0f}", "| statuses:", real_so.status.value_counts().to_dict())
""")
md("## 8. Agent and agency identity: CRM BRN -> real DLD broker registry (X6)")
code("""
R2 = MongoClient(os.environ.get("MONGO_URI", "mongodb://localhost:27017"))[os.environ.get("R2_MONGO_DB", "truestates_r2")]
reg = pd.DataFrame(list(R2.dld_brokers.find({}, {"_id": 0, "broker_number": 1, "real_estate_number": 1})))   # real registry, names not read
reg["brn"] = reg.broker_number.astype(int).astype(str); reg["orn"] = reg.real_estate_number.astype(int).astype(str)
A = df("users", {"roles": {"$in": ["agency_agent", "agency_admin", "agency_owner"]}}, {"licenseNumber": 1, "organizationId": 1})
A["brn"] = A.licenseNumber.fillna("").astype(str).str.strip()
A = A.merge(reg[["brn", "orn"]], on="brn", how="left")
print(f"agency users {len(A)} | BRN filled {(A.brn != '').mean():.1%} | found in the real DLD registry {A.orn.notna().mean():.1%}")
# observable agency ORN = the office most of its agents are registered at (the CRM ORN field holds test values in staging)
inferred = A.dropna(subset=["orn"]).groupby("organizationId").orn.agg(lambda s: s.value_counts().index[0])
T = W("udl_truth_orgs", ["orgId", "orn"]).set_index("orgId").orn.astype(str)
chk = pd.DataFrame({"inferred": inferred, "true": T.reindex(inferred.index)})
print(f"orgs with an inferred ORN {len(chk)}/{len(T)} | inferred == true ORN (truth check): {(chk.inferred == chk.true).mean():.1%}")
A["org_orn"] = A.organizationId.map(inferred)
print(f"agents registered at their agency's inferred office: {(A.orn == A.org_orn)[A.orn.notna()].mean():.1%} (the rest: moved / registry lag / typo)")
""")
md("Production recipe: exact BRN join to `dld_brokers`, then infer the agency ORN by majority and flag agents registered elsewhere. "
   "Staging BRNs/ORNs are test values (0% match), so this needs production data to measure for real.")

md("""
## What this shows
- Every PRD question above becomes answerable **once the hubs exist** (campaign id on leads, leadId on events, crosswalk on areas, unit links on deals).
- Methods can be validated against truth before production: the lead score's AUC, how well fairness correlates with true overpricing, and shift-detection precision/recall.
- Next: NB03–NB07 per stakeholder (`docs/09_MOCK_DATA_PLAN.md` §5), and hub/crosswalk builders that run unchanged on real data.
""")

nb = nbf.v4.new_notebook()
nb["cells"] = cells
nb["metadata"]["kernelspec"] = {"name": "python3", "display_name": "Python 3 (.venv)", "language": "python"}
nbf.write(nb, OUT)
print("wrote", OUT)
