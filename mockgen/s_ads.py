"""Step 'ads': ad campaigns + daily spend (udl_ext_ad_campaigns, udl_ext_ad_spend_daily) per org and channel.

Each org has a monthly budget and channel mix (udl_truth_orgs). Campaigns run one month, target one focus area.
CPL varies by channel and area price level; platform-reported leads ~ Poisson(spend / CPL).
Budgets are calibrated (one global factor) so expected platform leads ~= VOL['ad_leads'] * SCALE; the factor is
stored in udl_truth_orgs.adBudgetCalibration so absolute AED levels can be interpreted.
"""
import math
from datetime import timedelta

from . import config as C
from .common import MONTHS, clear, insert, mock, rng
from .world import World

STEP = "ads"


def run():
    r = rng(STEP)
    W = World()
    clear(STEP, ["udl_ext_ad_campaigns", "udl_ext_ad_spend_daily"])
    orgs = list(mock.udl_truth_orgs.find({}))
    org_name = {o["_id"]: o["name"] for o in mock.organizations.find({}, {"name": 1})}

    def cpl(ch, area):
        lo, hi = C.CHANNELS[ch]["cpl"]
        return (lo + hi) / 2 * (W.areas[area]["anchorPsf"] / 1800) ** 0.3

    # calibration: expected leads at nominal budgets
    exp_leads = 0.0
    for o in orgs:
        for ch, w in o["channelMix"].items():
            if w >= 0.08:
                exp_leads += o["monthlyAdBudget"] * w / ((sum(C.CHANNELS[ch]["cpl"]) / 2)) * len(MONTHS)
    factor = C.VOL["ad_leads"] * C.SCALE / max(1.0, exp_leads)
    mock.udl_truth_orgs.update_many({}, {"$set": {"adBudgetCalibration": round(factor, 4)}})

    camps, rows, n = [], [], 0
    for o in orgs:
        for mi, m in enumerate(MONTHS):
            m_end = MONTHS[mi + 1] if mi + 1 < len(MONTHS) else C.END
            days = max(1, (m_end - m).days)
            season = 1 + 0.15 * math.cos(2 * math.pi * (m.month - 1) / 12)
            budget_m = o["monthlyAdBudget"] * factor * season * float(r.uniform(0.75, 1.25))
            for ch, w in o["channelMix"].items():
                if w < 0.08 or r.random() < 0.1:          # skip tiny channels; occasional pause
                    continue
                area = o["focusAreas"][r.integers(len(o["focusAreas"]))]
                n += 1
                cid = f"{ch[:2].upper()}-{n:06d}"
                name = f"{m.year}-{m.month:02d} | {W.profiles[area]['name']} | {C.CHANNELS[ch]['source']} | LeadGen"
                camps.append({"campaign_id": cid, "platform": ch, "account_id": f"{ch}-{str(o['orgId'])[-6:]}", "campaign_name": name,
                              "organizationId": o["orgId"], "organization_name": org_name.get(o["orgId"]), "target_location_id": W.profiles[area]["nodeId"],
                              "target_area_name": W.profiles[area]["name"], "objective": "LEAD_GENERATION", "start_date": m, "end_date": m_end,
                              "currency": "AED"})
                spend_c = budget_m * w
                c_cpl = cpl(ch, area) * float(r.lognormal(0, 0.2))
                for d in range(days):
                    day = m + timedelta(days=d)
                    spend = round(spend_c / days * float(r.lognormal(0, 0.25)), 2)
                    imps = int(spend / C.CHANNELS[ch]["cpm"] * 1000)
                    clicks = int(r.binomial(max(imps, 0), C.CHANNELS[ch]["ctr"]))
                    leads = int(r.poisson(spend / c_cpl))
                    rows.append({"date": day, "platform": ch, "account_id": camps[-1]["account_id"], "campaign_id": cid, "campaign_name": name,
                                 "organizationId": o["orgId"], "target_location_id": W.profiles[area]["nodeId"], "spend_aed": spend,
                                 "impressions": imps, "clicks": clicks, "platform_leads": leads})
    insert("udl_ext_ad_campaigns", camps, STEP)
    insert("udl_ext_ad_spend_daily", rows, STEP)
    tot_spend = sum(x["spend_aed"] for x in rows)
    tot_leads = sum(x["platform_leads"] for x in rows)
    print(f"  calibration factor {factor:.3f} | spend AED {tot_spend:,.0f} | platform leads {tot_leads:,} | blended CPL {tot_spend / max(1, tot_leads):.0f}")
