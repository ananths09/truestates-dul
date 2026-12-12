# Open items

One list of everything still open. Updated at every checkpoint. Last updated: 2026-12-12 (CP-8). Scope: **Dubai only** (D-032).
Each item says who it waits on. Closed items move to the bottom with the date.

## A. Waiting on you (the user) or the data team
| # | Item | Why it matters | Waits on |
|---|---|---|---|
| A1 | **Production data snapshot** (at least: agency users' licence numbers, agencies' ORNs). **No closed deals exist yet** (user, 2026-12-12), so deal matching waits for deals | Staging holds test values. Agent/agency matching can only be measured for real on production data | User, checking with the prod team |
| A7 | **In-house area coordinates file** (`dubai/data/ROI_data/Area_co_ordinates_rental_areas.csv`): 6 of 25 checkable points look wrong (e.g. Madinat Dubai Almelaheyah placed 22 km away at Dubai Marina); some rows pack 'lat,lon' into one field | `reference/area_points_check_v1.csv` | Data team |
| A2 | Is the R2 token read-only? | It has only been used for list and get. Safer if the key cannot delete | User / data team |
| A3 | R2 clean-up of old transaction snapshots, then tell me | I then re-run the bucket inventory (script 20) so our numbers match the bucket | User / data team |
| A4 | Does the DLD source offer an **English project name** for the project register? | The `projects` file on R2 has Arabic names only. English names currently come from the transaction/unit tables (96% of projects covered) | Data team |
| A5 | Where does `relationships.csv` come from? | One edge (`SalesOrder.opportunityId`) is ambiguous | User |
| A6 | OK to commit to git (on a branch)? | Nothing is committed yet (D-011) | User |

## B. Data-science review
| # | Item | File |
|---|---|---|
| B1 | Location matches to confirm: 61 rows, including the 7 groups of duplicate places in the app's location tree | `reference/location_crosswalk_v1_REVIEW.csv` |
| B2 | Project matches to confirm: 67 rows | `reference/project_crosswalk_v1_REVIEW.csv` |
| B3 | Developer → DLD company links to confirm: 162 rows | `reference/developer_crosswalk_v1_REVIEW.csv` |
| B5 | **Location checks (D-033):** 18 project matches whose names agree but the app pin is far from the DLD area; 22 name candidates contradicted by distance and 19 supported; 56 new nearby candidates (e.g. Arabian Ranches III phases) | `reference/project_geo_check_v1.csv` |
| B6 | **Building matches:** 111 candidates | `reference/building_crosswalk_v1_REVIEW.csv` |
| B4 | 3 staging agencies whose ORN came from a 6-digit trade licence matching a DLD office licence number (confidence 0.7) | `truestates_udl__staging.hub_agency` where `orn_method = trade_licence_to_office_licence` |
Instructions: `reference/README_crosswalk_review.md`. Decisions are re-applied on every rebuild.

## C. Product / data-quality asks (things the app could capture)
| # | Ask | Evidence |
|---|---|---|
| C1 | **(Strengthened by the lookalike test: even with perfect data, 45% of off-plan, 17% of resale and 26% of rental registrations have identical twins in DLD.)** At deal close, fill the existing fields `regulatoryReferences.dldReference` (DLD transaction number) / `titleDeedNumber`, and add an **Ejari contract number** for rentals | All empty in staging. With them, deal ↔ DLD matching is an exact lookup. Without them, messy rentals match only ~40% of the time (X5, D-030) |
| C2 | Always record **unit size** (and exact price) on deals | Missing size is the CRM gap that costs the most matching recall (−9 points) |
| C3 | Clean the **location tree**: 7 groups of duplicate places (e.g. "Al Barsha South Fourth" / "Jumeirah Village Circle"), plus tagging errors (Arjan projects under "Al Barsha", Silicon Oasis under "International City") | X1 twin groups, `location_crosswalk_v1.csv` |
| C4 | Staging data quality: 71% of leads soft-deleted; outliers (1.2e209, year 222222, KPI targets of AED 12bn); mixed types (`budget`, `bedrooms`) | `docs/01_STATUS.md` known issues |
| C6 | **App projects with only a city-level location:** 102 of the 272 DLD-linked projects are tagged just "Dubai"; DLD supplies the community (in `hub_project`). 32 more disagree with DLD on the community | `hub_project.app_location_too_coarse_dld_fills`, `place_agrees_with_dld` |
| C7 | **Agent licence numbers:** 0 of 79 staging agency users match the DLD broker register (47 empty, 32 test values) | `hub_agent.flag` |
| C8 | **App project pins:** some are wrong (e.g. 'Bayline' sits in the sea) | `project_geo_check_v1.csv` rows `far_strong_name_review` |
| C5 | DLD feed: sort rows before writing snapshots (low priority; the live check already ignores row order) | D-028 |

## D. Build backlog (in order; set by the user 2026-12-12, D-032)
| # | Item | Notes |
|---|---|---|
| D0 | ✅ **Dubai location layer** (D-033): consensus coordinates, distance checks, building names, location tree | `scripts/14` |
| D1 | ✅ **Hub builders** v1 done (D-031) | `scripts/13_build_hubs.py` |
| D2 | NB03–NB07: one notebook per stakeholder (agent, agency, buyer, developer, in-house) | `09_MOCK_DATA_PLAN.md` §5 |
| D2b | **Automatic refresh**: rebuild crosswalks, location layer and hubs when DLD updates (transactions every 15 min, the rest nightly), only reprocessing what changed | |
| D3 | X7 customer matching (users, leads, contacts, anonymous visitors) | Deterministic first, then probabilistic |
| D4 | Serving prototype: graph (Neo4j) and/or API; needs a decision | |
| D5 | Mock gaps: **too few identical-twin registrations** (2.7% of mock deals vs 17–45% real; add launch batches with identical list prices); off-plan mock deals carry no unit size/bedrooms; mock calibration (KPI targets, more listing → project links, Abu Dhabi areas) | |
| D6 | **X4 unit matching** (late, user decision): app listing → DLD unit | Long shot; reuse the in-house matcher (`property_id_u` in `latest_combined_data`) |
| D7 | **Campaign hub (last, user decision 2026-12-12)**: ads → campaigns → leads → deals | Needs a source of real ad spend |

## Closed
| Date | Item |
|---|---|
| 2026-12-11 | DLD brokers + offices on R2 and in Mongo (D-027) |
| 2026-12-11 | Tiered snapshot storage on R2 (D-028, data team) |
| 2026-12-11 | X1 location, X2 project, X3 developer crosswalks v1; mock re-anchored on real DLD (D-029) |
| 2026-12-11 | X5 deal ↔ registration matcher built and evaluated (D-030); lookalike handling added |
| 2026-12-11 | Hub builders v1: agency, agent, developer, project, customer (D-031) |
| 2026-12-12 | DS review of the schema: approved for Dubai only (D-032) |
| 2026-12-12 | Dubai location layer: coordinates, distance checks, building matching, location tree (D-033) |
