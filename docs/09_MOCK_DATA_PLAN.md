# Mock data plan

**Goal:** fill the tables the PRD needs with realistic, internally consistent mock data. This lets us explore what can be done with a unified layer and how, and see what meaning can be drawn out for each stakeholder before production data is good enough.
**Status:** v1 **generated and validated** (CP-2, 2026-12-09) at SCALE = 1.0. A clean rebuild (clone + all) takes about 2 minutes. Actual volumes are in §7.

## 1. Principles

| # | Principle | Why |
|---|---|---|
| P1 | **Separate database** `truestates_udl_mock`, cloned from staging and then augmented. Staging stays untouched (D-001, D-013) | Safe and repeatable: drop and re-clone at any time |
| P2 | **Native schemas.** Mock app documents use the real collection field names (from the profile). External sources (DLD, government, ads) use their own native shapes, in `udl_ext_*` collections | Code written against mock data then works on real data unchanged |
| P3 | **Anchored to real reference data:** real orgs (all 41, demo included, D-012), real agents, real `locationnodes`, real `projects`/`developers`, real DLD area names and price levels | Numbers stay plausible, and the crosswalk work is real work |
| P4 | **A latent "world model" with stored ground truth.** Hidden variables drive behaviour: customer intent, agent skill and community fit, area price trend and regime shifts, listing fair value, channel quality. They're stored in `udl_truth_*` and **never** read by the analytics | We can check whether a lead score, a forecast or a fairness metric actually recovers the truth |
| P5 | **Realistic imperfections, controlled by knobs:** missing BRNs and permits, free-text project names, duplicate leads, partial anonymous → known stitching, uneven activity logging, a few outliers | Hub and crosswalk logic gets tested against realistic mess |
| P6 | **Tagged and seeded.** Every mock document carries `_mock: "v1"`. A fixed RNG seed per step. Scale is a parameter | Can be removed in one query (`{_mock: {$exists: true}}`). Rebuilds reproduce **statistically**: fresh ObjectIds change iteration order, so counts can move by about 1% |
| P7 | **Mock results are never presented as market facts.** Docs and notebooks label mock-derived numbers as mock | Prevents synthetic findings leaking into product or commercial claims |

## 2. Window and scale (SCALE = 1.0)

The window runs from 2024-01-01 to 2026-12-08: 35 months, about 12 quarters, enough to fit and back-test quarterly forecasts.

| Domain | Collection(s) | Native / new | ≈ Volume | Key links populated |
|---|---|---|---|---|
| **Reference** | `udl_area_crosswalk` (real, v0), `udl_area_profile` | new | 80–150 / 35 | DLD area ↔ `locationnodes._id` |
| **DLD registry** | `udl_ext_dld_projects`, `udl_ext_dld_units`, `udl_ext_dld_brokers`, `udl_ext_dld_offices` | new (DLD open-data shapes) | 300 / 40k / 500 / 41 | project_number ↔ `projects`, BRN ↔ `users`, ORN ↔ `organizations` |
| **DLD activity** | `udl_ext_dld_transactions`, `udl_ext_dld_rent_contracts` | new | 70k / 50k | area_name, project_number, unit ref |
| **Government / macro** | `udl_ext_govt_macro` | new | 35 months × series | month |
| **Agents** | `users` (role `agency_agent`) | native | +350 (all 41 orgs) | `organizationId`, `managerId`, `licenseNumber` (BRN), `publicProfile` |
| **Listings** | `units` | native | +6k | `locationId`/`locationPath`, `project`, `developer`, `organizationId`, `createdBy`, permit, `unitNumber` |
| **Ads** | `udl_ext_ad_campaigns`, `udl_ext_ad_spend_daily` | new (Meta / Google / TikTok / PF / Bayut shapes) | 600 / 60k | org, agent, community, project, campaign → lead |
| **Portal behaviour** | `users` (role `user`), `udl_portal_sessions`, `udl_portal_search_events`, `unitevents`, `wishlists`, `suggestlogs` | mix | 20k visitors, 6k registered, 70k sessions, 250k unit events | `anonId` → `user`, `sessionId`, `leadId` (now populated) |
| **Leads** | `leads` | native | +15k | `userId`, `anonId`, `assignee`, `organizationId`, `leadSource`, `customFields.campaignId`, `sourceListing.unitId`, `dedupeKeys`, `logs[]` |
| **Agent work** | `activities`, `appointments` (viewings) | native | 120k / 8k | lead/opportunity, unit |
| **Pipeline** | `opportunities`, `udl_opportunity_stage_events` | native + new | 4k / 14k | `convertedFromLead`, `property`, stage history (missing in the app today) |
| **Deals** | `salesorders`, `icmtransactions`, `kpitargets` | native | 1.5k / 3k / 9k | agent, unit, project, developer, and **a matching DLD transaction** |
| **Ground truth** | `udl_truth_agents`, `udl_truth_customers`, `udl_truth_areas`, `udl_truth_listings` | new | - | for validation only |

## 3. World model: the causal story the data follows

```
area: base price/sqft (real DLD level) × trend (monthly drift; regime shift for ~30% of areas from 2025-10) × seasonality
  ├─ DLD sales volume ~ Poisson(demand_a(t)) and rents ~ yield_a × value
  ├─ project absorption = f(area demand, launch price vs area value)
  └─ portal demand: sessions and searches skew toward rising areas
customer: persona (investor / end-user / tenant), budget, 1–3 preferred communities, latent intent ∈ [0,1]
  └─ sessions → searches → views (dwell) → favourite/share → enquiry  [probability rises with intent and listing fit]
listing: fair value from the area model × (1 + overpricing); overpricing lowers views and slows sale
ad channel: spend → clicks → leads; cost per lead and lead-intent distribution differ by channel
agent: skill, responsiveness (response-time distribution), home communities, logging compliance, churn
lead outcome: P(contact → viewing → offer → won) = σ(intent, agent skill, community fit, −log response time, price fairness, area heat)
won sale → sales order → commission lines → DLD transaction (so truestates deals appear in market data)
```

## 4. Pipeline (run order)

| Step | Script | Produces |
|---|---|---|
| M0 | `scripts/10_build_area_crosswalk.py` | **Real** crosswalk v0, DLD area ↔ community (`data/reference/area_crosswalk.csv`) |
| M1 | `mockgen/run.py --step clone` | `truestates_udl_mock` = copy of staging |
| M2 | `--step reference` | Area profiles anchored to real DLD prices, plus the crosswalk loaded into Mongo |
| M3 | `--step dld` | DLD registry (projects, units, brokers, offices), transactions, rents, government macro |
| M4 | `--step agents` | Agents for every org, plus the DLD broker registry (with imperfections) |
| M5 | `--step listings` | `units` linked to projects, DLD units and permits |
| M6 | `--step ads` | Campaigns and daily spend |
| M7 | `--step portal` | Visitors, users, sessions, searches, unit events, wishlists |
| M8 | `--step crm` | Leads, assignment, activities, viewings, opportunities and stage events, sales orders, ICM, targets, and the DLD transactions those deals produce |
| M9 | `--step validate` | Re-runs `02_join_coverage` and `04_declared_vs_populated` against the mock DB, plus integrity checks |

## 5. Exploration plan (after generation)

One notebook per audience. Each answers the PRD's questions on mock data and compares the result with ground truth.

| NB | Audience | Questions / analyses |
|---|---|---|
| NB02 | Unification | Build the hubs and crosswalks. Measure match rates and confidence. Load a Neo4j graph sample (optional) |
| NB03 | Agent | Ranked daily call list (rule-based, then ML) vs true intent. Time, spend and commission by segment. Funnel. Benchmarks |
| NB04 | Agency | Performance tiers. Spend → deal ROI by channel. Agent × community fit vs forecast demand. Runway vs target. Churn risk |
| NB05 | Customer | Price-fairness indicator vs true fair value. Community insights. Recommendations (co-view / content) |
| NB06 | Developer | Demand signals, absorption forecast, broker ranking, next-opportunity map |
| NB07 | Market and in-house | Demand forecast back-test. Market-shift detection vs the true regime shifts. Ecosystem KPIs |

## 6. Risks

- **Circularity:** the analytics can only find structure that the generator put in. The value is in **building and validating the methods and pipelines**, not in the numbers. The generator's assumptions are listed in §3 so they can be challenged.
- **Schema drift:** if the app schema changes, rerun the profiler and diff against it.
- **Privacy:** names, phones and emails are synthetic (`Faker`-style lists, `+97150…` numbers), so no real PII is created. The cloned staging PII stays local and git-ignored.

## 7. Actual v1 output (SCALE = 1.0)

| Domain | Volume |
|---|---|
| Areas / crosswalk | 36 modelled areas (30 anchored on real DLD medians), 11 with a regime shift. 164 crosswalk rows |
| DLD | 498 projects (159 real), 119,456 registry units, 80,475 sales (incl. 1,659 from our deals), 54,615 Ejari contracts (incl. 589 ours), 161 offices, 1,026 brokers, 180 macro points |
| Agents | 346 (72 real + 274 mock) across all 41 orgs. 75 churned |
| Listings | 8,541 (4,822 sale, 2,451 rental, 1,268 off-plan resale) |
| Ads | 5,245 campaigns, 156,158 daily spend rows, AED 4.43M spend (calibrated, D-020), 28k platform leads |
| Portal | 20,000 visitors, 7,989 registered, 57,284 sessions, 103,398 searches (38% zero-result), 102,004 unit events after cleanup (29% linked to a lead), 5,695 wishlists, 6,576 enquiries |
| CRM | 36,396 leads (6.6% won), 101,647 activities, 8,774 viewings, 12,747 opportunities, 39,801 stage events, 2,404 sales orders (1,659 secondary / 589 rental / 156 primary), 4,443 ICM lines, 6,365 KPI targets |
| Validation | 10/10 integrity checks at 100%. DLD price/anchor ratio 1.00 (p10–p90 0.98–1.01) |

**Known calibration items:**
- KPI targets run high (attainment about 30%).
- 23% of portal events were dropped because their listing had already sold.
- `suggestlogs` older than 90 days are purged by the real TTL index. This was kept deliberately (D-018).
- Most resale stock sits in synthetic buildings, so listing → app-project links reach only 13%.

## 8. CP-3 changes (2026-12-10)
- **The mock DB mirrors staging (D-022).**
  - `truestates_udl_mock` = staging's 263 collections, and mock docs carry only staging or declared fields.
  - The `udl_*` tables in §2 (reference, simulated DLD/government/ads, portal sessions and searches, stage events, ground truth) are now **local files** in `data/mock_world/world/`, written by the new `finalize` step.
  - Stripped app fields go to `data/mock_world/sidecar/`.
  - Mock vs real is told apart through `data/mock_world/manifest.parquet`.
  - Principles P1, P2 and P6 still hold, with "collection" read as "file" for non-app data and "tag" read as "manifest".
- **Rebuild check:** `clone` + `all` gave the same volumes and NB02 results as §7. All 10 integrity checks pass. Finalize asserts the collection set equals staging's (263).
- **Next (D-023):** DLD and government data come from R2. After the R2 sample and the UDL schema, the generator's `dld` step is to be replaced by real R2 entities, so mock listings and deals reference real projects, buildings and units. The simulated `udl_ext_dld_*` files are then retired.

## 9. CP-5 changes (2026-12-11): re-anchored on real DLD (D-029, M12)
- The `reference` step anchors area prices on real DLD medians (35/36 areas) and chooses areas by real volume, one node per place.
- The `dld` step uses real projects (357/487), units (89k/124k), area ids, master projects and office ORNs. Activity is still simulated.
- The `agents` step: mock agents carry real BRNs of their org's real office. The registry copy has no names.
- `crm` / `validate` link DLD rows to areas through `unit_ref` → truth (generator side). Notebook 02 resolves them with the real X1 crosswalk.
- **Rebuild:** `scripts/11` → `mockgen.run --step clone` → `--step all` (about 2.5 min).
- **NB02 after the re-anchoring:**
  - lead-score AUC 0.672 (0.678 before); top-20% lift 1.9×
  - fairness vs true overpricing 0.74 (0.71 before); days on market 40 → 54 from below-market to >15% above
  - prior local wins 4.8 / 6.9 / 9.7%
  - shift detection precision 0.90, recall 0.82
  - runway 0.12 / 0.12
  - new §8: agency ORN inferred from agents' real BRNs, correct for all 37 orgs where it could be inferred
