"""Mock-data configuration (D-013, D-015). Override with env vars MOCK_SCALE, MOCK_DB, MONGO_URI."""
import os
from datetime import datetime

MONGO_URI = os.environ.get("MONGO_URI", "mongodb://localhost:27017")
SRC_DB = "truestates_staging"                       # read-only source (D-001)
MOCK_DB = os.environ.get("MOCK_DB", "truestates_udl_mock")
R2_DB = os.environ.get("R2_MONGO_DB", "truestates_r2")   # real DLD/govt (read-only here); anchors the mock (D-029)
WORLD_DB = MOCK_DB + "__world_scratch"              # udl_* world/truth/external sims live here DURING a run only (D-022)
WORLD_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "mock_world")  # ...then exported here
TAG = "v1"                                          # mock docs tagged {_mock, _mock_step} during a run; stripped at finalize (D-022)
SEED = 20261209
SCALE = float(os.environ.get("MOCK_SCALE", "1.0"))

START = datetime(2024, 1, 1)
END = datetime(2026, 12, 8)                         # last day of data in staging
REGIME_SHIFT_AT = datetime(2025, 10, 1)

N_AREAS = 36

# Target volumes at SCALE = 1.0 (multiplied by SCALE)
VOL = {
    "agents_total": 350,          # incl. existing real agency users
    "listings": 6000,
    "visitors": 20000,
    "offline_leads": 3500,
    "ad_leads": 30000,            # approx; drives budget calibration
    "dld_sales_per_month": 2000,  # across all modelled areas
    "dld_rents_per_month": 1500,
    "competitor_offices": 120,
    "competitor_brokers": 700,
    "dld_units_cap_per_project": 350,
}

# Realistic imperfections (P5). Rates are probabilities.
KNOBS = {
    "agent_brn_fill": 0.85,            # BRN present on CRM user
    "agent_brn_typo": 0.03,            # BRN present but wrong (digit swap)
    "registry_stale_orn": 0.05,        # broker registry shows previous office
    "agent_annual_churn": 0.15,
    "listing_permit_fill": 0.75,
    "listing_project_link": 0.60,      # units.project/developer FK set (else only customProjectName)
    "listing_unitno_fill": 0.60,
    "listing_titledeed_fill": 0.30,    # resale listings only
    "dld_project_name_variant": 0.50,  # DLD project name differs from app name
    "lead_source_missing": 0.12,
    "lead_campaign_id_lost": 0.15,     # ad lead arrives without campaign id (UTM lost)
    "duplicate_lead_rate": 0.08,
    "anon_stitch_rate": 0.70,          # portal lead keeps anonId -> events can be linked
    "ad_visitor_overlap": 0.15,        # ad lead who is also a portal visitor
    "crm_receives_platform_leads": 0.90,
    "regime_shift_share": 0.30,
}

# Ad channels: CPL range (AED) and lead-intent Beta(a, b) - channel quality is latent truth (D-017)
CHANNELS = {
    "meta":           {"source": "Meta Ads",        "cpl": (60, 120),  "intent": (1.5, 5.0), "ctr": 0.012, "cpm": 18},
    "google":         {"source": "Google Ads",      "cpl": (150, 250), "intent": (2.5, 4.0), "ctr": 0.035, "cpm": 45},
    "tiktok":         {"source": "TikTok Ads",      "cpl": (40, 80),   "intent": (1.2, 6.0), "ctr": 0.009, "cpm": 9},
    "propertyfinder": {"source": "Property Finder", "cpl": (250, 400), "intent": (3.5, 3.5), "ctr": 0.050, "cpm": 60},
    "bayut":          {"source": "Bayut",           "cpl": (230, 380), "intent": (3.3, 3.7), "ctr": 0.048, "cpm": 55},
}

DEMO_ORG_NAMES = {"Andstone Realty", "XYZ Broker Agency"}
