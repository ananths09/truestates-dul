# HANDOFF: Unified Data Layer (truestates-dul)

> Paste or attach this file to start a new chat. It's updated at every checkpoint.
> **Last updated:** 2026-12-12, checkpoint **CP-8**: DS approved the schema for **Dubai only**; Dubai location layer (D-033). Before that, CP-7: lookalike handling in deal matching + hub builders v1 (D-031) in `truestates_udl__{staging,mock}`. Before that, CP-6: deal ↔ DLD registration matcher (X5, D-030) + single open-items list `docs/11_OPEN_ITEMS.md`. Before that, CP-5: real crosswalks v1 (X1 location, X2 project, X3 developer) and the mock re-anchored on real DLD (D-029). Before that, CP-4.1: R2 in Mongo `truestates_r2` incl. brokers and offices; UDL schema v0.1.

## 1. Context in 30 seconds
- **Goal:** build truestates' **Unified Data Layer**: one graph and scoring layer over the CRM, the customer portal and in-house intelligence (plus DLD, government and ads data), serving agents, agencies, customers, developers and internal teams.
- **PRD:** *Unified Data Layer PRD v2*, a Google Doc (`1iSNll0qOkumkaBuXis0iJp3vbqrFRBy6Wi33sU7dVAs`), read through the Google Drive connector.
- **Databases** (local Mongo `localhost:27017`):
  - `truestates_staging`: the real staging dump (263 collections). **Read-only** (D-001).
  - `truestates_udl_mock`: a clone of staging plus mock docs (300k), with **only staging's 263 collections and fields** (D-022). Rebuildable (D-013).
- **Local mock world store:** `data/mock_world/` (git-ignored) holds the world model, ground truth, simulated external feeds, sidecars and the mock/real manifest. Read it with `mockgen/store.py`.
- **Real DLD and government data:** on **Cloudflare R2**, bucket `truestates-re-analytics` (D-023). Credentials are in the git-ignored `.env`; the endpoint there includes the bucket path. Loaded into local Mongo **`truestates_r2`** (D-025):
  - eight full DLD tables from `dda/v1` (D-026), incl. brokers + offices (D-027)
  - prod in-house analytics
  - Abu Dhabi, Ajman and RAK data
- **Schema reference:** `relationships.csv` (906 declared FK edges, supplied by the user).
- **Repo:** `/Users/anant/Desktop/truestates-dul`, branch `main`, **no commits yet** (D-011).
- **Standing instruction from the user:** keep continuous tracking. Maintain decisions, methods, primers, status, data dictionary, scripts and notebooks, and keep this handoff current at every important checkpoint.

## 2. What the user has decided
- "The questions" means **the PRD's questions** (D-005).
- **All organisations** are in scope, demo included. Andstone Realty and XYZ Broker Agency are demo orgs (D-012).
- Generate **mock data in the required tables** to explore what can be done and how (CP-2).
- **CP-3 (2026-12-10):**
  - The mock DB must not hold anything beyond what staging has (D-022).
  - DLD and government data are on R2. The mock gets combined with them for the real picture.
  - Take a good sample from R2 and **create the schema first** (D-023).
  - A data scientist will review the crosswalk (D-024).

## 3. Where things stand
- **CP-1, feasibility on staging (`docs/04_FEASIBILITY.md`):**
  - The schema supports most PRD needs, but the substance is thin.
  - There is no ad spend data.
  - Intelligence outputs are keyed by DLD area names.
  - Behaviour data is coarse.
  - The data is test-heavy.
  - The CRM and the portal are one MongoDB.
- **CP-2, unification and mock:**
  - **`docs/08_UNIFICATION_MAP.md`:** nine sources and what's available today. In-house analytics come from an external **`intelligence-api`**, cached in Mongo. Raw DLD data is not in the dump.
    - Nine conformed hubs: location, project, developer, unit, agency (ORN), broker (BRN), customer, campaign, time.
    - Architecture: landing → conformed → graph and warehouse → API.
  - **Real crosswalk v0** (`reference/area_crosswalk_v0.csv`) maps 94.6% of DLD transaction rows to communities. Listings that can reach an area go from 12% to 35%.
  - **TTL finding (D-018):** search, impression, feature-usage and audit logs are purged after 1 day to 6 months. The UDL must capture them via CDC.
  - **Mock world v1** (`mockgen/`, plan in `docs/09_MOCK_DATA_PLAN.md`):
    - 36 Dubai areas anchored on real DLD prices, 11 regime shifts
    - DLD registry, transactions and Ejari, broker and office registries, macro series
    - 346 agents across all 41 orgs
    - 8.5k listings
    - ad campaigns and daily spend (5 platforms)
    - 20k portal visitors with sessions, searches, events and wishlists
    - 36k leads, 102k activities, 12.7k opportunities with stage history, 2.4k deals, each with a matching DLD or Ejari record, plus ICM and targets
    - latent ground truth stored in `udl_truth_*`
    - 10/10 integrity checks pass
  - **NB02** (`notebooks/02_mock_first_insights.ipynb`) answers 6 PRD questions on mock data and validates each against truth (results in `01_STATUS.md`):
    - lead score AUC 0.68 vs 0.50 arrival order
    - fairness correlation 0.71 with true overpricing
    - shift-detection precision 1.00 / recall 0.82
    - channel ROI
    - agent × community
    - runway

- **CP-3, cleanup and R2 prep:**
  - **Mock DB cleaned.** It now has exactly staging's 263 collections. Mock docs carry only staging fields or fields declared in `relationships.csv`.
    - 24 `udl_*` collections moved to `data/mock_world/world/*.parquet`.
    - The `_mock` / `_mock_step` tags were replaced by `data/mock_world/manifest.parquet`.
    - `durationMinutes`, `direction`, `dwellMs` and `sessionId` moved to sidecars.
    - `soldAt` was replaced by `unpublishedAt`.
    - The new pipeline step `finalize` does all of this and asserts it.
    - Rebuilt: 10/10 checks pass, and NB02 gives the same results.
  - **R2 tooling, tested offline:** `.env.example` and `scripts/20_r2_inventory.py` (read-only: inventory → sample → profile → `docs/data_dictionary/R2_*.md`).
  - **Crosswalk review sheet:** `reference/area_crosswalk_v0_REVIEW.csv` with `reference/README_crosswalk_review.md`.

- **CP-4, R2 and schema:**
  - **R2 inventory:** 3,794 objects, 213 GB, almost all of it 3,261 full snapshots of `dda/v1/transactions`.
  - **Loaded into `truestates_r2`:**
    - `dld_transactions` 1.83M, `dld_rent_contracts` 4.74M, `dld_units` 2.41M, `dld_buildings` 260k, `dld_projects` 3.5k, `dld_developers` 2.4k
    - in-house: forecasts p10–p90 keyed by DLD `area_id`, validation ledger, area metrics, the transaction × unit × building × project join with scores, yield, cleaned rentals and transactions
    - Abu Dhabi, Ajman and RAK data
  - **No DLD brokers/offices registry on R2**, so ORN/BRN matching is blocked.
  - **Measured joins:**
    - inside DLD: strong (99.5% / 85.6% / 96.1% / 99.8%)
    - DLD → app: weak (master-community names 26.5% exact; projects 0.2%; developers 1.4%), so crosswalks X1–X5 are needed
  - **UDL schema v0.1:** `docs/10_UDL_SCHEMA.md` (layers, 10 hubs, 10 facts, graph edges, crosswalk backlog, DQ rules, mock re-anchoring plan).

- **CP-4.1 (2026-12-11):**
  - DLD **brokers** (8,112, BRN unique) and **offices** (2,561 ORNs) landed and were loaded.
  - Staging BRN/ORN values are test data (0% match).
  - The data team implemented tiered snapshot storage (D-028).

- **CP-5, crosswalks + re-anchored mock (D-029, M11, M12):**
  - **Builder:** `scripts/11_build_dld_crosswalks.py` writes `reference/{location,project,developer}_crosswalk_v1.csv` and review sheets (decisions are kept across rebuilds).
    - **X1:** 90.6% of 2025+ DLD sales resolve to an app place (75.4% at confidence ≥ 0.75)
    - **X2:** 272 of 404 projects matched
    - **X3:** 62 of 74 developers matched
  - **Resolver:** `udl/crosswalk.py`, shared by the mock, NB02 and future hub builders.
  - **Findings:** `dld_projects` names are Arabic-only (English names come from transactions and units). The location tree has twin nodes (7 groups).
  - **Mock:**
    - real price anchors (35/36 areas), real projects (357/487), real units (89k/124k), real ORNs and BRNs (no names in the mock copy)
    - activity still simulated
    - rebuilt: 263 collections, all checks OK
  - **NB02:** results similar (AUC 0.672, fairness 0.74, shift precision 0.90 / recall 0.82). The new §8 infers the agency ORN from agents' real BRNs: correct for all 37 orgs where it could be inferred.

- **CP-6, deal ↔ registration (D-030, M13):**
  - **Matcher:** `scripts/12_match_deals_to_dld.py`.
  - **Mock results:** precision 99.7% / recall 92.7% with all real DLD registrations of the same place and dates as distractors; 93% / 62% when real field gaps and CRM noise are added (rentals hardest).
  - **Staging:** deals are test data (3 unverifiable matches).
  - **Recommendation:** capture the DLD transaction no. / Ejari no. at deal close.
  - **Bug fix:** colliding mock transaction ids (from CP-5).
  - **User decisions:** unit matching (X4) goes last; keep one list of open items (`docs/11_OPEN_ITEMS.md`).

- **CP-7, lookalikes + hubs (D-030 amendment, D-031, M14):**
  - **Lookalikes:** DLD sale and Ejari records have no unit number. Even with perfect data, 45% of off-plan, 17% of resale and 26% of rental registrations have identical twins. The matcher reports a twin group instead of picking.
  - **Hubs:** `scripts/13_build_hubs.py` builds agency, agent, developer, project and customer hubs into a DB per source.
    - Mock scorecard: agencies 31/31, agents 216/216, customer links 99.8% / 100%.
    - Staging: agents are test values; 102 projects have only a city-level location (DLD fills in the community).
  - **Mock fixes:** trade-licence → real office; BRN picker fallback. Mock rebuilt; NB02 re-run (lift 1.9×, fairness 0.73, shift precision 0.90 / recall 0.82).

- **CP-8, Dubai location layer (D-032, D-033, M15):**
  - **User decisions:** Dubai only; no closed deals in production yet; production data being checked with the prod team; campaign hub last.
  - **New:** `scripts/14_build_dubai_location_tree.py`:
    - consensus coordinates per DLD area, master community and project
    - a distance check on project matches (239/272 consistent)
    - nearby candidates (56)
    - building-name matching (191 matched, 313 listings)
    - one Dubai location tree `hub_location` with plausible names
  - **Findings:** the in-house area coordinate file and some app pins are wrong, so distance is used only as a cross-check.
  - **Build order now:**
    1. stakeholder notebooks
    2. automatic refresh
    3. mock realism fixes
    4. serving prototype
    5. unit matching
    6. campaign hub

## 4. Files (read in this order)

| File | What it is |
|---|---|
| `docs/00_HANDOFF.md` | This file |
| `docs/11_OPEN_ITEMS.md` | **Everything still open**, by who it waits on (user/data team, DS review, product asks, build backlog) |
| `docs/10_UDL_SCHEMA.md` | **UDL schema v0.1** (hubs, facts, crosswalks, DQ) |
| `docs/01_STATUS.md` | Checkpoints, workstreams, headline results, open questions, known issues |
| `docs/04_FEASIBILITY.md` | Staging feasibility. Ratings on two axes for every PRD question. H1–H9 |
| `docs/08_UNIFICATION_MAP.md` | Sources × availability, conformed hubs, architecture, how far each unification can go today |
| `docs/09_MOCK_DATA_PLAN.md` | Mock principles, world model, pipeline, exploration plan, actual volumes |
| `docs/02_DECISIONS.md` | D-001…D-026 |
| `docs/03_METHODS.md` | M1–M10 |
| `docs/05_DATA_DICTIONARY.md` | Curated dictionary, including the `udl_*` and mock collections and the mock schema extensions |
| `docs/data_dictionary/` | Generated: all collections. Declared-vs-populated FKs for staging and `__truestates_udl_mock` |
| `docs/06_PRIMER.md`, `docs/07_SCRIPTS.md` | Terms. Script index and rebuild commands |
| `reference/area_crosswalk_v0.csv` | **Real** artefact (tracked) |
| `mockgen/` | Generator: `config.py` (knobs, volumes, channels), `world.py`, `s_dld`, `s_agents`, `s_listings`, `s_ads`, `s_portal`, `s_crm`, `s_validate`, `s_finalize`, `store.py`, `run.py` |
| `scripts/20_r2_inventory.py`, `scripts/21_r2_to_mongo.py`, `.env.example` | R2 read-only sampler; R2 → Mongo `truestates_r2` loader; credentials template (`.env` is git-ignored) |
| `reference/area_crosswalk_v0_REVIEW.csv` | Crosswalk rows awaiting data-science review |
| `notebooks/01_…`, `notebooks/02_…` | Staging replication. Mock first insights (cells come from `scripts/build_notebook_0X.py`) |

## 5. How to resume
```bash
cd /Users/anant/Desktop/truestates-dul
mongosh --quiet --eval 'db.getMongo().getDBNames()'          # expect truestates_staging, truestates_udl_mock, truestates_r2
.venv/bin/python -c "from mockgen import store; print(len(store.mock_ids()))"   # ~299.6k mock docs in the manifest
# full rebuild of the mock world (about 2 min):
.venv/bin/python -m mockgen.run --step clone && .venv/bin/python -m mockgen.run --step all
```

## 6. Gotchas
- Open Mongo with `datetime_conversion="DATETIME_AUTO"` (a date in the year 222222).
- "Live" means `deletedAt` is null.
- `SalesOrder.opportunityId` is polymorphic: `crm` points to `opportunities`, `dealmatcher` to `offers` (D-010).
- **Mock DB (D-022):**
  - There are no tags on docs. Tell mock from real with `store.mock_ids(coll, step)` from the manifest.
  - Read world, truth and simulated feeds with `store.load(name)`.
  - **Never use `udl_truth_*` as analytics input.**
  - After `finalize`, single steps can't be re-run. Rebuild with `clone` + `all`.
  - `clone` drops the whole mock DB first.
- Unique indexes in the app schema: `users.email`, `kpitargets (org, user, period)`, `salesorders.opportunityId`, ICM `(org, runId, lineKey)`.
- **TTL:** `suggestlogs` expire after 90 days, even in the mock DB.
- Scripts 02 and 04 with `MONGO_DB=truestates_udl_mock` write `…__truestates_udl_mock` outputs. They never overwrite staging outputs.
- Every NB02 number is **mock**. Never quote it as a market fact (P7).

## 7. Pending from the user
0. **R2 follow-ups:**
   - confirm the token is read-only
   - DLD brokers + offices: ✅ loaded 2026-12-11 (D-027). Staging BRN/ORN don't match (test values), so X6 needs production data
   - snapshot storage: ✅ tiered approach implemented (D-028); clean-up after 00:55 IST 2026-12-11. Re-run script 20 after it to refresh the inventory. Suggest sorting rows before writing
1. Next focus after the schema: per-stakeholder notebooks (NB03–NB07), or hub builders?
2. Crosswalk review: handed to data science. **v1 sheets:** `reference/*_crosswalk_v1_REVIEW.csv`: location 61 rows, project 67 rows, developer 162 rows. They supersede the v0 sheet; v0 decisions are still honoured.
3. A production snapshot?
4. Where does `relationships.csv` come from?
5. Permission to commit?

## 8. Suggested next steps
0. **Next:**
   1. ✅ X1 / X2 / X3 v1 and the mock re-anchoring (CP-5)
   2. ✅ **X5 deal ↔ registration** (CP-6)
   3. **X4 unit / building: moved to LAST by the user** (long shot)
   4. ✅ **Hub builders v1** (CP-7). Next: campaign hub, NB03–NB07, graph/API serving (agent/BRN, agency/ORN, customer, unit) as code that runs on mock *and* staging/prod, using `udl/crosswalk.py`
   5. data-science review of the v1 sheets
1. **Hub builders** (`scripts/2x_*`), run on both the mock and staging DBs:
   - broker hub: BRN + registry + name/ORN fuzzy match, scored against truth
   - customer hub: userId, anonId, email/phone hash
   - unit and project hub: permit, unit no., name variants vs DLD
2. **NB03–NB07** deep dives per stakeholder (`09_MOCK_DATA_PLAN.md` §5).
3. **Graph prototype:** load the hubs and relationships into Neo4j. Run PRD questions as graph queries.
4. **Mock calibration:** KPI targets, more listing → project links, Abu Dhabi areas.
