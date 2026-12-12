# Scripts and notebooks index

Run everything from the repo root with `.venv/bin/python`. Every script only reads from MongoDB (D-001).
Connection: the env vars `MONGO_URI` (default `mongodb://localhost:27017`) and `MONGO_DB` (default `truestates_staging`).

| # | File | Purpose | Inputs | Outputs | Runtime |
|---|---|---|---|---|---|
| 01 | `scripts/01_profile_schema.py` | Profiles every collection: field paths, types, fill rate, masked samples, min/max (M1) | Mongo | `data/profile/schema_profile.json`, `data/profile/collections_summary.csv` | ~30 s |
| 02 | `scripts/02_join_coverage.py` | Coverage of the joins the PRD needs: hygiene, identity, funnel, market, behaviour (M2) | Mongo | `data/profile/join_coverage.json` + printed table | ~5 s |
| 03 | `scripts/03_build_data_dictionary.py` | Generates the full data dictionary (M3) | output of 01 | `docs/data_dictionary/ALL_COLLECTIONS.md` | <1 s |
| 04 | `scripts/04_declared_vs_populated.py` | Checks each declared edge in `relationships.csv` against the data (M4) | Mongo, `relationships.csv` | `data/profile/declared_vs_populated.csv`, `docs/data_dictionary/RELATIONSHIPS_COVERAGE.md` | ~10 s |
| - | `scripts/build_notebook_01.py` | Source of truth for notebook 01's cells. Edit here, then regenerate | - | `notebooks/01_feasibility_replication.ipynb` | <1 s |
| NB01 | `notebooks/01_feasibility_replication.ipynb` | Replays every number in `04_FEASIBILITY.md`: runs 01–04, the ad-hoc checks, and probes for Q1–Q4 | Mongo | Inline | ~1 min |
| 10 | `scripts/10_build_area_crosswalk.py` | **Real** DLD-area/slug ↔ `locationnodes` crosswalk v0 (M6) | staging | `reference/area_crosswalk_v0.csv` (tracked) | ~3 s |
| MG | `mockgen/run.py` (`python -m mockgen.run --step …`) | Mock-data pipeline: clone, reference, dld, agents, listings, ads, portal, crm, validate, **finalize** (M7, D-022). Finalize leaves the DB with staging's collections and fields only; the world goes to `data/mock_world/` | staging (clone), crosswalk | DB `truestates_udl_mock`, `data/profile/mock_validation__*.json`, coverage `…__truestates_udl_mock.*` | ~2.5 min all |
| - | `mockgen/store.py` | Reader/writer for `data/mock_world/` (world parquet, sidecars, manifest): `load`, `sidecar`, `mock_ids` | - | - | - |
| 11 | `scripts/11_build_dld_crosswalks.py` | **Real** crosswalks v1 against `truestates_r2`: X3 developer, X2 project, X1 location; applies and keeps reviewer decisions (M11, D-029) | staging + `truestates_r2` | `reference/{location,project,developer}_crosswalk_v1[_REVIEW].csv`, `data/r2/dld_projects_en.parquet`, `data/profile/crosswalks_v1.json` | ~15 s |
| - | `udl/crosswalk.py` | `Locations().resolve(area_id, master_project_en)` → canonical app node (X1 rule + twin groups); used by mockgen, NB02 and hub builders | X1 CSV | - | - |
| - | `mockgen/dld_real.py` | Real DLD anchors for the mock: place market stats, projects, unit samples, offices, nameless broker registry (M12) | `truestates_r2`, X1/X2 | - | - |
| 12 | `scripts/12_match_deals_to_dld.py` | X5: deals → DLD sale / Ejari registration (M13, D-030). `--mode mock` evaluates in 3 scenarios against truth; `--mode real` runs staging deals against `truestates_r2` | mock DB + world store, or staging; `truestates_r2`; X1/X2 | `data/profile/x5_deal_matching__<mode>.json`, `x5_matches__*.csv` | ~45 s mock |
| 13 | `scripts/13_build_hubs.py` | Hub builders: agency, agent, developer, project, customer (M14, D-031). `--app staging\|mock`; mock prints a scorecard against truth | app DB + `truestates_r2` + v1 crosswalks | DB `truestates_udl__<app>` (`hub_*`, `_build_log`) | ~10 s |
| 14 | `scripts/14_build_dubai_location_tree.py` | Dubai location layer (M15, D-033): consensus coordinates, distance check of project matches, nearby candidates, building-name matching, location tree `hub_location` | staging, `truestates_r2`, v1 crosswalks | `reference/{project_geo_check,building_crosswalk,area_points_check}_v1.csv`, `building_crosswalk_v1_REVIEW.csv`, `data/udl/dubai_location_tree.parquet`, `hub_location` in both hub DBs, `data/profile/location_tree_v1.json` | ~10 s |
| - | `udl/text.py` | Shared name normalisation: `nn`, `key`, `digits`, `plausible` | - | - | - |
| 20 | `scripts/20_r2_inventory.py` | **Read-only** R2 inventory, sample (earliest, middle, latest file per dataset) and column profile, with candidate hub keys (M9, D-023). `--check` tests access only | R2 via `.env` | `data/r2/inventory.parquet`, `data/r2/samples/`, `data/r2/schema_r2.json`, `docs/data_dictionary/R2_INVENTORY.md`, `R2_SCHEMA.md` | depends on bucket |
| 21 | `scripts/21_r2_to_mongo.py` | Load R2 into the separate Mongo DB `truestates_r2`: eight DLD tables (`dld_*` incl. brokers/offices, latest dda snapshot) plus prod analytics, Abu Dhabi, Ajman and RAK (D-025, D-026, D-027). `--only dld|other`; `--tables brokers,offices` loads just those dda tables | R2 via `.env`, `data/r2/full/` cache | DB `truestates_r2`, `_load_log` | ~10–15 min |
| - | `scripts/build_notebook_02.py` | Source of notebook 02's cells | - | `notebooks/02_mock_first_insights.ipynb` | <1 s |
| NB02 | `notebooks/02_mock_first_insights.ipynb` | PRD questions answered on mock data and validated against ground truth (M8) | mock DB + `data/mock_world/` | Inline | ~30 s |

Scripts 02 and 04 accept `MONGO_DB=truestates_udl_mock` and then write outputs suffixed `__truestates_udl_mock` (D-019).

## Rebuild everything

```bash
cd /Users/anant/Desktop/truestates-dul
/opt/miniconda3/bin/python -m venv .venv && .venv/bin/pip install -r requirements.txt   # first time only
.venv/bin/python scripts/01_profile_schema.py
.venv/bin/python scripts/02_join_coverage.py
.venv/bin/python scripts/03_build_data_dictionary.py
.venv/bin/python scripts/04_declared_vs_populated.py
.venv/bin/python scripts/build_notebook_01.py
(cd notebooks && ../.venv/bin/jupyter nbconvert --to notebook --execute --inplace 01_feasibility_replication.ipynb)

# real crosswalks + mock world (needs truestates_r2 loaded: scripts 20 + 21 below)
.venv/bin/python scripts/10_build_area_crosswalk.py      # v0 (still read as a fallback by script 11)
.venv/bin/python scripts/11_build_dld_crosswalks.py      # v1 X1/X2/X3 against real DLD
.venv/bin/python -m mockgen.run --step clone        # drops and re-clones truestates_udl_mock from staging
.venv/bin/python -m mockgen.run --step all          # reference -> finalize (MOCK_SCALE=0.2 for a quick run)
.venv/bin/python scripts/build_notebook_02.py
(cd notebooks && ../.venv/bin/jupyter nbconvert --to notebook --execute --inplace 02_mock_first_insights.ipynb)

.venv/bin/python scripts/12_match_deals_to_dld.py --mode mock   # X5 evaluation (after the mock is built)
.venv/bin/python scripts/12_match_deals_to_dld.py --mode real
.venv/bin/python scripts/12_match_deals_to_dld.py --mode lookalike   # real-DLD twin test
.venv/bin/python scripts/14_build_dubai_location_tree.py   # before 13, so hub_project gets the distance check
.venv/bin/python scripts/13_build_hubs.py --app mock && .venv/bin/python scripts/13_build_hubs.py --app staging

# R2 (after filling .env from .env.example)
.venv/bin/python scripts/20_r2_inventory.py --check
.venv/bin/python scripts/20_r2_inventory.py
.venv/bin/python scripts/21_r2_to_mongo.py           # -> DB truestates_r2
```

## Ad-hoc mongosh queries used during exploration
These one-off queries were run interactively. Each one is reproduced as a cell in NB01, section 4:
- distributions of `marketinsightsnapshots` domain × scopeType
- area coverage of `priceforecasts` and `areatrends`
- users by role, with deleted and licensed counts
- leads by status × deleted, and by `leadSource`
- opportunities by stage
- distinct orgs per CRM collection
- `unitevents` by type × logged-in, and by referrer host
- payloads of the location tree and the snapshots
- activity types, leads by month, org concentration
- units by role × publish status
- projects by handover year
- polymorphic `SalesOrder.opportunityId`
- public-outlook slug alignment
- top developers, `creditledgers` types
