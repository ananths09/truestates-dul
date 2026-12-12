# Data dictionary (curated, PRD-oriented)

This file covers the about 45 collections that matter to the Unified Data Layer, and maps each to the PRD's graph entities.
- **Every field of all 263 collections:** [`data_dictionary/ALL_COLLECTIONS.md`](data_dictionary/ALL_COLLECTIONS.md) (generated).
- **Declared FKs and how well they're populated:** [`data_dictionary/RELATIONSHIPS_COVERAGE.md`](data_dictionary/RELATIONSHIPS_COVERAGE.md) (generated from `relationships.csv`).

Counts are from the staging dump on 2026-12-09. "Fill" is the share of documents with a non-empty value, taken from the profile.

## PRD graph entity → collections

| PRD group | PRD entity | Collection(s) | Notes |
|---|---|---|---|
| Supply | Developer | `developers` (74) | Linked from `projects.masterDeveloper` (100%), rarely from `units.developer` (0.5%) |
| Supply | Project | `projects` (453) | Has handover year/quarter, `totalUnits`, `units[]` (unit types and prices), `locationId`, payment plan |
| Supply | Unit / Listing | `units` (1,409; 1,296 live) | One collection for listings (resale and rental). The PRD's "Unit" and "Listing" are merged here |
| Supply | Transaction | `marketinsightsnapshots` where `domain = truintel-transactions` / `truintel-comparables` | DLD rows embedded in JSON payloads, not a collection of their own |
| Supply | Ownership | `units.propertyOwners[]`, `units.purchaserNames[]` | About 1% filled. Sensitive |
| Market | Area / community | `locationnodes` (421) | Tree: country → emirate → city → community (216) → subcommunity (196) |
| Market | Forecast / price band | `priceforecasts` (818), `areatrends` (194), `marketinsightsnapshots` (659) | Keyed by DLD area name or slug, **not** by `locationnodes._id` |
| Distribution | Agency | `organizations` (41), `agencypublicprofiles`, `publicdirectoryentries` (kind = agency) | |
| Distribution | Agent | `users` with agency roles, `publicdirectoryentries` (kind = agent) | Portal broker profile = `users.publicProfile` |
| Distribution | Ad campaign | `campaigns` (1, email only), `advertisements` (0), `marketingconnectorconfigs` (0) | **No ad data** |
| Demand | Customer | `users` (role `user`), `contacts`, `accounts` | |
| Demand | Search and engagement | `unitevents` (305), `wishlists` (96), `suggestlogs` (64), `listingappearanceevents` (4,264) | |
| Demand | Enquiry / viewing | `leads` (enquiries arrive as leads), `appointments` (type viewing), `offers` | |
| Demand | Lead | `leads` (473; 135 live) | |
| Demand | Deal | `opportunities` (138), `salesorders` (91), `commissions` (4), `icmtransactions` (56) | |

## Key collections

### `users` (204)
Everyone: agents, admins, internal staff and portal customers.

| Field | Meaning | Fill / notes |
|---|---|---|
| `roles[]` | `user`, `agency_agent`, `agency_admin`, `agency_owner`, `agency`, `admin`, `developer`… | 96% |
| `licenseKey` | `customer` / `partner` / `internal` (seat type) | 100% |
| `organizationId` | Agency → `organizations` | 50% overall, 100% for live agency users |
| `licenseNumber` | Agent BRN | 30/72 live agency users |
| `publicProfile.*` | Portal broker profile: slug, specialties, visibility | Slug on 69/72 live agency users |
| `managerId`, `hierarchyNodeId` | Team structure | 19% / 9% |
| `languages[]`, `nationality` | Agent attributes | 22% / 23% |
| `kyc.status` | Customer KYC (`unverified`/`pending`/`verified`) | 94% |
| `status`, `deletedAt` | `active`/`inactive`/`pending`. Soft delete | |
| Sensitive | `email`, `phone`, `whatsapp`, `emiratesId`, `passport`, `bankDetails`, `salaryStructure`, `password` | Never export |

### `leads` (473; 135 live)

| Field | Meaning | Fill (all docs) |
|---|---|---|
| `status` | New / New Lead / Qualified / Meeting / Prospect / Converted / Closed Won / Disqualified | 100% |
| `leadSource` | Make an Offer, TruEstates, Website, Property Finder, Bayut, Meta Ads, Google Ads, Referral… | 14% overall, 49% live |
| `userId` | Portal account → `users` | 90% of live |
| `assignee` | Agent → `users` | 56% of live |
| `organizationId` | Agency | 25% |
| `serviceType`, `propertyType`, `budget`/`budgetMin`, `bedrooms`, `preferredLocation(s)` | Requirement | 7–60%. `budget` mixes strings and ints |
| `intentLevel`, `clientType`, `residency`, `nationality` | Qualification | ≤ 8% |
| `associatedProperty` + `associatedPropertyType` | Unit, project or rental the enquiry was about | 42%. Mixed ObjectId and string |
| `convertedOpportunity` / `convertedDeal` / `convertedAccount` / `convertedContact` | Conversion links | about 6% |
| `logs[]` | Status/action history with timestamps | 100%. The only source of stage history |
| `dedupeKeys[]` | `e:`/`p:`/`d:` keys for deduplication | 17% overall, 59% live |
| `anonId` | Portal anonymous ID | 0.6% |

### `activities` (221) · `tasks` (77) · `appointments` (44)
- **`activities`**
  - `type`: note, task, meeting, email, whatsapp, call, phone…
  - The target record is `entity` + `entityId` (Lead / Opportunity / Contact / Unit).
  - Also `assignee`, `createdBy`, `completedAt` and `status`.
- **`appointments`**
  - `type`: viewing, meeting or valuation.
  - Also `startTime`/`endTime`, `status`, `relatedTo.{entity,entityId}`, `viewing.units[].unitId` and `viewing.formBOnFile`.

### `opportunities` (138)
- **Stage and outcome:** `stage` (New, Viewing, Offer, Transfer, Won, Lost…), `isClosed`, `isWon`, `wonAt`, `lossReason`.
- **Forecast inputs:** `amount`, `probability`, `closeDate`, `forecastCategory`.
- **Classification:** `recordTypeId` (re-sale / re-offplan / re-rental), `leadSource`.
- **Links:** `convertedFromLead`/`sourceLeads[]` (20%), `property` → unit (21%), `assignee`/`ownerId`.
- **Not available:** there is no stage-change history.
- **Outliers:** `amount` reaches 1.2e209, and `closeDate` goes back to the year 2000.

### `salesorders` (91)
- **Deal values:** `market` (primary / secondary / rental), `status` (draft / approved / confirmed / commission_eligible / cancelled), `price`/`totalPrice`.
- **Commission:** `commissionPct`, `sourceCommissionAmount`, `commissionPayer`, `transferFee.*`.
- **Links:**
  - `sellingAgentId` (75%), `listingAgentId` (3%), `listedByAgencyId` (92%), `unitId` (46%), `projectId` (18%), `developerId` (35%).
  - `opportunityId` is **polymorphic**: it points to `opportunities` when `opportunitySource = crm`, and to `offers` when it is `dealmatcher` (D-010).
- **Location:** `emirate` only. There is no community field.

### `icmtransactions` (56) · `kpitargets` (58) · `commissions` (4)
- **`icmtransactions`:** commission lines per payee.
  - Fields: `payeeId`, `participantRole`, `kind` (base / flat / manager_override / deduction / adjustment), `grossMinor`/`netMinor` (minor units, 2 dp), `period`, `salesOrderId`.
- **`kpitargets`:** targets per user.
  - Fields: `userId`, `period` (YYYY-MM), `recordTypeId`, `targetAmount`/`targetUnits`.
- **`commissions`:** the 4 docs have `dealId` values that don't resolve. Treat it as legacy.

### `units` (1,409; 1,296 live)
- **Classification:** `transactionType` (resale / rental), `resaleStatus` (Primary / Secondary), `propertyStatus` (Ready / Off Plan / Under Construction), `unitType`.
- **Status:** `publishStatus` (Draft / Published / Unpublished / Sold / Rented…), `status`.
- **Size and layout:** `counts.bedrooms`/`bathrooms`, `areas.totalArea` with `areaUnit`.
- **Price:** `price` for sale, `rentalPricing.rentAnnual` for rent. Together on 98% of live units.
- **Location:**
  - `locationId` (99%) and `locationPath[]`, both pointing to `locationnodes`.
  - `locationTag.confidence`/`via`: how the location was auto-tagged.
  - Also free-text `communityName`, `buildingName` and `city`/`emirate`.
- **Ownership:** `organizationId` (52%) for the agency, `createdBy` for the agent.
- **Sparse identifiers:** `project` (0.7%), `developer` (0.5%), `customDeveloperName` (5%), `customProjectName`, permit (3%), `titleDeedMeta.*` (1%), `unitNumber` (6%).
- **Quality:** `listingQualityScore`, `qualityTier`, `freshnessScore`, `duplicateGroup`.

### `projects` (453)
- **Classification:** `masterDeveloper` → `developers` (100%), `projectStatus` (Off Plan / Under Construction / Completed / Draft), `projectType`, `propertyType`.
- **Pipeline:** `handover.{year,quarter}` (2014–2031, 365 projects with handover 2026–2029), `totalUnits` (88%), `completionPercentage`.
- **Pricing and units:** `startingPrice`, `units[]` (unit types with size and price).
- **Location and plans:** `locationId` (98.5%), `paymentPlanDetails.milestones[]`.

### `locationnodes` (421)
- **Hierarchy:** `level` (country / emirate / city / community / subcommunity), `parentId`, `ancestors[]`.
- **Names:** `name`, `slug`, `aliases[]`, `emirateName`.
- `externalIds.{bayut,pf}` exist but are empty.
- **Crosswalk gap:** the node names are marketing/portal names. DLD area names match only for about 30% of forecast areas.

### `unitevents` (305) · `wishlists` (96) · `suggestlogs` (64) · `listingappearanceevents` (4,264)
- **`unitevents`:** `type` (view / favorite / unfavorite / share), `unit`, `user` (19%), `anonId` (95%), `referrer` (dev vs prod host), `ip`, `userAgent`, `createdAt`. `leadId` and `listingAgentId` are declared but empty.
- **`wishlists`:** `user`, plus saved `units[]`, `rentals[]` and `projects[]`.
- **`suggestlogs`:** `q`, `purpose` (buy / projects), `resultCount`. There is no user link.
- **`listingappearanceevents`:** `unitId`, `organizationId`, `surface` (buy / rent), `position`, `queryGroup`, `observedAt`. These are server-side impressions, Sep–Oct 2026.

### Intelligence: `priceforecasts` (818) · `areatrends` (194) · `marketinsightsnapshots` (659)
- **`priceforecasts`:** `location` (DLD area name, 28 areas), `bedroom` (2 or 3), `date` (monthly, 2019 to mid-2027), `price` (AED per sqft).
- **`areatrends`:** `area_name`, `rooms` ("2 B/R"), `instance_date` (2022–2025), `smoothed_price`.
- **`marketinsightsnapshots`:** `domain`, `scopeType` (world / country / emirate / area / property), `scopeId`, `asOfDate`, `payload.value`, `stale`. Domains include:
  - `truintel-transactions`: DLD rows with date, area, project, propertyType, unitType, regType, areaSqm, price and rateSqm (1,861 distinct rows, May–Nov 2026)
  - `truintel-tiles`: median sale price, volume, total value, median rate/sqm, median annual rent
  - `public-outlook`: history, projected and **news-adjusted** monthly series for each area slug
  - `truintel-forecast`: forecasts by area or by lat/lng point
  - `truintel-comparables`, `truintel-trends`, `truintel-segments`, `truintel-price-bands`, `ai-signals`, `economy`, `population`

### Agency analytics already computed in-app
- **`agencyareasnapshots` (340):** per area × range (7d / 30d / 90d / 365d / all), counts of agencies, leads, listings (live, sale, rent), views, offers received and rental interests.
- **`agencyinventorysnapshots` (39):** per org, live units, verified-complete units, an activity window and a visibility category.
- **`publicdirectoryentries` (117):** agent and agency directory entries with BRN or ORN, emirates, services (sale / rent / off-plan / commercial counts), `liveListingCount` and `rankScore`.

### Platform and commercial (in-house analytics)
- **`contracts` (53):** agency subscriptions with `planKey`, `monthlyAmount`, `licenseSeats`, `status`, start and end dates.
- **`creditledgers` (639):** listing-credit movements: grant, reserve, capture, release, refund, forfeit, adjust.
- **`productevents` (1,221):** CRM feature-usage telemetry (what's-new and spotlight events).
- **`apirequestlogs` (791):** partner and integration API calls.


## Mock world store (local files `data/mock_world/`, NOT in any DB: D-022)

`truestates_udl_mock` holds only staging's collections and fields. Everything below is a parquet file under `data/mock_world/world/<name>.parquet`, read with `mockgen.store.load("<name>")`. Mock and real docs in the DB are told apart only through `data/mock_world/manifest.parquet` (`store.mock_ids(coll, step)`). **Never read `udl_truth_*` in analytics.** The `udl_ext_dld_*` and `udl_ext_govt_*` files are placeholders until the real R2 data replaces them (D-023).

| File (`world/<name>.parquet`) | Kind | Grain | Key fields |
|---|---|---|---|
| `udl_area_crosswalk` | **real** reference | source key → node | `source_system`, `source_key`, `node_id`, `method`, `confidence`, `needs_review`, `alternatives` |
| `udl_area_profile` | mock reference | modelled area (36) | `nodeId`, `name`, `dldAreaName`, `dldNameSynthetic`, `villaShare`, `locationPath` |
| `udl_ext_dld_projects` | DLD shape | project | `project_number`, `project_name_en` (name variants), `developer_name_en`, `area_name_en`, `project_status`, `percent_completed`, start/end, `no_of_units` |
| `udl_ext_dld_units` | DLD shape | registry unit | `unit_ref`, `project_number`, `property_type_en`/`sub_type`, `rooms_en`, `actual_area` (sqm), `floor` |
| `udl_ext_dld_transactions` | DLD shape | sale registration | `transaction_id`, `instance_date`, `procedure_name_en`, `reg_type_en` (off-plan/existing), `area_name_en`, `project_number`, `actual_worth`, `meter_sale_price`, `unit_ref` |
| `udl_ext_dld_rent_contracts` | Ejari shape | rent contract | `contract_id`, `contract_reg_type_en` (New/Renew), start/end, `annual_amount`, `area_name_en`, `unit_ref` |
| `udl_ext_dld_offices` | DLD shape | broker office | `real_estate_number` (**ORN**), `office_name_en`, `license_number` (incl. 120 competitors) |
| `udl_ext_dld_brokers` | DLD shape | broker | `broker_number` (**BRN**), `broker_name_en` (variants), `real_estate_number` (5% stale), licence dates |
| `udl_ext_govt_macro` | government shape | series × month | `series` (CBUAE base rate, EIBOR, mortgage rate, population, visitors), `month`, `value`, `source` |
| `udl_ext_ad_campaigns` | ad-platform shape | campaign (monthly) | `campaign_id`, `platform`, `account_id`, `organizationId`, `target_location_id` |
| `udl_ext_ad_spend_daily` | ad-platform shape | campaign × day | `spend_aed`, `impressions`, `clicks`, `platform_leads` |
| `udl_portal_sessions` | portal (new) | session | `sessionId`, `anonId`, `userId`, `device`, `channel`, `nSearches`, `nViews`, `enquired` |
| `udl_portal_search_events` | portal (new) | search | filters (`purpose`, `locationIds`, beds, price band, `propertyTypes`), `resultCount` (0 = unmet demand) |
| `udl_opportunity_stage_events` | CRM (new) | stage change | `opportunityId`, `fromStage`, `toStage`, `at`, `by` |
| `udl_truth_*` | ground truth | - | areas (trend, shift), agents (skill, response, home areas), orgs (focus, budget, mix), customers and leads (intent), listings (fair value, overpricing), units, project map, deals |

**What mock docs carry in the DB:**
- **Declared, so kept** (in `relationships.csv`, empty in staging): `unitevents.leadId` / `listingAgentId` / `listingOrganizationId` and `leads.sourceListing.unitId`.
- **Nested inside existing objects:** `leads.customFields.{campaignId, channel}` and `units.creditCharge.permitNumber`.
- **Moved to sidecars** (`data/mock_world/sidecar/`, via `store.sidecar(coll)`), because the app schema doesn't have them:
  - `activities.durationMinutes` and `direction`
  - `unitevents.dwellMs` and `sessionId`

  In production these would come from telephony and clickstream tools.
- **Sold-listing date:** uses the staging field `unpublishedAt` together with `isSold` / `publishStatus`.

## R2 → Mongo DB `truestates_r2` (CP-4, D-025, D-026)
Size: 56 collections, 24.23M docs, ~4.5 GB on disk + 0.8 GB indexes. DLD `*date*` and `load_timestamp` columns are stored as real dates (they arrive as text; years such as 1416 and 2205 are kept as DQ findings). Null fields are omitted. Column-level profiles: `docs/data_dictionary/R2_SCHEMA.md`. Object inventory: `R2_INVENTORY.md`. Load bookkeeping: the `truestates_r2._load_log` collection. The schema built on these: `docs/10_UDL_SCHEMA.md`.

| Collection | Rows | `_id` (natural key) | Key join columns | Notes |
|---|---:|---|---|---|
| `dld_transactions` | 1,830,142 | `transaction_id` | `area_id`, `area_name_en`, `master_project_en`, `project_number` (74%), `building_name_en` (72%) | sales / mortgages / gifts; `reg_type_en` = off-plan vs existing; `actual_worth`, `procedure_area` (sqm), `meter_sale_price`; no unit id, no party identity |
| `dld_rent_contracts` | 4,743,886 | `contract_id` | `area_id`, `project_number` (18%), `master_project_en` (35%) | Ejari: `annual_amount`, start/end, New/Renew, property type/sub-type, `tenant_type` |
| `dld_units` | 2,409,469 | `property_id` | `parent_property_id` → building (85.6%), `project_id` (36%), `area_id`, `land_number`, `unit_number` | `rooms_en`, `actual_area`, `floor`, free-hold / lease-hold |
| `dld_buildings` | 259,637 | `property_id` | `project_id` (58%), `building_number`, `land_number`, `area_id` | floors, built-up area, amenities counts |
| `dld_projects` | 3,505 | `project_id` | `project_number`, `developer_number`, `master_developer_number`, `area_id`, `master_project_en` | status, % complete, start/end, escrow agent, unit counts |
| `dld_developers` | 2,382 | `developer_id` | `developer_number`, `license_number` | legal names (EN/AR), licence dates |
| `dld_brokers` | 8,112 | `broker_number` (BRN) | `real_estate_number` (ORN → offices, 100%), `real_estate_broker_id`, `participant_id` | name EN/AR, gender, licence start/end (121 expired), office webpage/phone. IDs arrive as floats (`88545.0`): cast to int when matching. PII-adjacent: do not export names or phones |
| `dld_offices` | 4,933 (2,561 ORNs) | ObjectId | `real_estate_number` (ORN), `license_number` (DED trade licence), `main_office_id` | **1–4 rows per office** (one per licence source/activity): dedupe to ORN for a hub. Licence source/issue/expiry, `is_branch`, activity type. **No office name column** |
| `dubai__processed__latest_combined_data` | 847,256 | ObjectId | `transaction_id`, `property_id_u`, `property_id_bld`, `project_number`, `developer_number` | in-house join of transaction × unit × building × project × developer, plus project/developer grades and tiers |
| `dubai__model_requirements__final_chronos_forecasts`, `dubai__validation__forecast_ledger` | 222 / 3,552 | ObjectId | `area_id` / `area_key` (= DLD area id) | monthly price forecasts with p10–p90; ledger of issued vs actual |
| `dubai__processed__all_area_metrics` | 38 | ObjectId | `area` (DLD area name) | per-area model quality |
| `prod__dubai__roi_data__*` | 2.58M rentals / 856k transactions / 2,330 yield rows | ObjectId | `area_name_en` | cleaned inputs and the yield report |
| `prod__dubai__insights_api__market_data` | 1,830,142 | ObjectId | `area` (name) | slim transaction table behind the insights API |
| `prod__abudhabi__*`, `dev__ajman__*`, `dev__rak__*`, `rak__raw__*` | 127k / 15k / 465 / 739 | ObjectId | district / community / project (text) | other emirates |
| `dubai__utils__*`, `dubai__model_requirements__*`, `dubai__validation__*`, `dubai__raw__*.xlsx` | small | ObjectId | - | forecast-pipeline config, macro caches (gold, oil, DFM), DLD classification, project/developer scorecards |

## Crosswalks v1 (`reference/`, tracked; D-029)
| File | Grain | Key columns |
|---|---|---|
| `location_crosswalk_v1.csv` | one row per DLD area (`level=area`) or master project (`level=master_project`) | `dld_area_id`, `dld_name`, `dld_sales_2025p`, `node_id`/`node_name`, `method`, `confidence`, `twin_node_id`/`twin_node_name` (duplicate place in the tree), `needs_review` |
| `project_crosswalk_v1.csv` | one row per live Dubai app project (404) | `app_project_id`, `dld_project_number`/`dld_project_id`, `dld_project_name_en`, `name_score`, `same_location`, `developer_agrees`, `method` (matched / candidate / unmatched / reviewed*), `alternatives` |
| `developer_crosswalk_v1.csv` | app developer × DLD legal entity (1-to-many) | `app_developer_id`, `dld_developer_number`, `method`, `confidence`, `is_primary`, `matched_app_projects` |
| `*_v1_REVIEW.csv` | rows to review, by DLD volume | `_key` + the row + `reviewer_decision (approve\|reject\|remap)`, `remap_to` (node id / project number / developer number), `reviewer`, `reviewed_on`, `notes` |

Also: `data/r2/dld_projects_en.parquet` (git-ignored) is the DLD project table with English names, resolved developer name, dates, units and 2025+ sales; `data/profile/crosswalks_v1.json` holds coverage.

## Mock world fields added by the re-anchoring (D-029)
- `udl_ext_dld_units`:
  - real `property_id`, `parent_property_id`, `unit_number`, `area_id`, `master_project_en` (sampled units)
  - `unit_ref` = `<project_number>-<seq>`
  - real project numbers are < 5,000; synthetic ones are ≥ 900,001
- `udl_ext_dld_transactions` / `_rent_contracts`:
  - added `area_id`, `master_project_en`
  - ids are `1-11-<year>-M<seq>` and `CNTM<year>…`, which cannot collide with real ids
- `udl_ext_dld_offices`: real office rows (ORN, licence); `udl_ext_dld_brokers`: real BRN/ORN/licence rows **without names**.
- Truth tables:
  - `udl_truth_units.realDldUnit`
  - `udl_truth_project_map.realDld`
  - `udl_truth_areas.placeNodeId`, `realDldSales2025p`, `anchorSource = real_dld_r2_median`
  - `udl_area_profile.dldAreaId`, `dldMasterProjects`
  - `udl_truth_orgs.orn` (real), `ornBrokers`, `crmOrn`
  - `udl_truth_agents.registryOrn`, `inRealRegistry`

## Hub DBs `truestates_udl__staging` / `truestates_udl__mock` (D-031, built by `scripts/13_build_hubs.py`)
| Collection | One row per | Key fields |
|---|---|---|
| `hub_agency` | organisation | `orn`, `orn_method`, `orn_confidence`, `crm_orn`, `crm_orn_in_dld_register`, `inferred_orn`, `inferred_share`, `agents`, `agents_in_dld_register`, `dld_brokers_at_office`, `office_licence_*` |
| `hub_agent` | user with an agency role | `agency_id`, `active`, `crm_brn`, `brn`, `in_dld_register`, `registered_orn`, `agency_orn`, `at_agency_office`, `licence_end_date`, `licence_expired`, `flag` |
| `hub_developer` | app developer | `dld_companies` (DLD developer numbers), `dld_primary_company`, `dld_projects`, `dld_sales_2025p`, `linked` |
| `hub_project` | app project | `place_node`, `app_location_level`, `dld_project_number`, `dld_match_confidence`, `dld_status`, `dld_end_date`, `dld_units`, `dld_units_registered`, `dld_sales_2025p`, `dld_median_price_per_sqm_2025p`, `dld_rent_contracts_2025p`, `place_agrees_with_dld`, `app_location_too_coarse_dld_fills`, `developer_agrees_with_dld` |
| `hub_customer` | person | `users`, `leads`, `contacts`, `accounts`, `anon_ids` (counts), `registered`, `first_seen`, `members` (record ids like `lead:<id>`; no email or phone) |
| `_build_log` | build | counts, coverage, scorecard (mock) |

**X5 outputs** (`data/profile/`): `x5_deal_matching__{mock,real,lookalike}.json`, `x5_matches__*.csv`. Match columns: `status` (unique / group / weak), `group_size`, `group_ids`.

## Location layer (D-033, `scripts/14`)
| Where | One row per | Key fields |
|---|---|---|
| `hub_location` (both hub DBs) / `data/udl/dubai_location_tree.parquet` | place in the Dubai tree: `emirate`, `dld_area`, `master_community`, `project`, `building` | `loc_id` (e.g. `area:441`, `mp:jumeirahvillagecircle`, `proj:2144`, `bld:2144:<name>`), `parent`, `display_name`, `dld_name`, `dld_area_id`, `dld_project_number`, `app_node_id`, `app_project_id`, `lat`, `lon`, `coord_source`, `coord_precision`, `dld_status`, `dld_sales_2025p`, `dld_tx_count` |
| `reference/project_geo_check_v1.csv` | app project | `x2_method`, `dist_to_area_km`, `area_radius_km`, `area_point_source`, `geo_check`, `geo_candidate_*` |
| `reference/building_crosswalk_v1.csv` (+ `_REVIEW`) | Dubai app building name | `app_listings`, `app_place`, `app_lat/lon`, `dld_building_name_en`, `dld_project_number`, `name_score`, `same_place`, `dist_km`, `confidence`, `method` |
| `reference/area_points_check_v1.csv` | DLD area | consensus vs in-house point, `inhouse_point_suspect` |
| `hub_project` (added) | app project | `geo_check`, `dist_to_dld_area_km` |
