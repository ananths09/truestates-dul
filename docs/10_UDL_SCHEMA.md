# UDL schema v0.1: built from the real R2 sample and the app DB (CP-4)

> **Status:** v0.1, **approved by data science for Dubai data only (2026-12-12, D-032)**. Owner: this repo.
>
> **Sources:**
> - `truestates_staging` (app: CRM + portal)
> - `truestates_r2` (DLD + government + in-house analytics, loaded from R2, D-025/D-026)
> - `relationships.csv`
>
> **Coverage figures:** every % below is measured on the full latest DLD snapshot (2026-12-10) or on staging. Generated profiles: `docs/data_dictionary/R2_SCHEMA.md`, `R2_INVENTORY.md`.

## 1. Layers

| Layer | What | Where today | Rule |
|---|---|---|---|
| **L0 landing** | Raw copies, source column names, no business logic | App: Mongo (`truestates_staging` / prod). External: `truestates_r2` (`dld_*`, analytics outputs) | Never edited. TTL'd app streams must be captured before they expire (D-018) |
| **L1 conformed** | **Hubs** (one row per real-world thing, with a UDL surrogate key) + **crosswalks** (source key → hub key, with method, confidence and review state) | New (`udl` schema) | Every fact joins only through hub keys |
| **L2 facts and marts** | Event and transaction facts keyed to hubs; area × month and agent × month marts | New | Facts keep their source id for lineage |
| **L3 serving** | Neo4j graph (hubs = nodes, facts and relationships = edges) + scoring API | Later | |

## 2. Hubs (conformed dimensions)

| Hub | UDL key | Grain | App source (staging) | R2 / DLD source | Natural keys and how they link | Status |
|---|---|---|---|---|---|---|
| **H1 Location** | `loc_id` | Node in one tree: emirate → **DLD area** → **master community** → community → sub-community | `locationnodes` (421, tree, `externalIds` empty) | `area_id` / `area_name_en` (259 areas in transactions), `master_project_en` (162), Abu Dhabi `district` / `community`, Ajman `district` | DLD `area_id` is the backbone: in-house forecasts are keyed by it (`forecast_ledger.area_key`, `final_chronos_forecasts.area_id`). `master_project_en` ("Jumeirah Village Circle", "Dubai Marina", "DMCC Master Community") is the closest match to portal communities | Crosswalk v0 = DLD area name → node (§5). **v1 must add `area_id` and `master_project_en`** |
| **H2 Developer** | `dev_id` | Legal developer | `developers` (74, marketing names, e.g. "Aldar Properties") | `dld_developers` (2,382; `developer_number`, licence, legal names) | Exact normalised name match only 1.4%, so an alias table is needed | ❌ crosswalk to build |
| **H3 Project** | `proj_id` | DLD project (master or sub) | `projects` (453, marketing names, `localityForStats` = a DLD area name on 434, `offPlanRegistrationNumber` empty) | `dld_projects` (3,505; `project_id` + `project_number` bridge; `developer_number` → developers 99.8%; `area_id`; `master_project_en`; status / % complete) | Transaction `project_number` → projects 99.5% (where filled; 74% of transactions have it). Ejari `project_number` 99.1% (only 18% filled). Exact name match from the app 0.2%, so use fuzzy name matching within the same DLD area (`localityForStats`) | ❌ crosswalk to build |
| **H4 Building** | `bldg_id` | Registered building / land parcel | `units.buildingName`, `normalizedBuilding`, `building` ref (`buildings`) | `dld_buildings` (259,637; `property_id`, `building_number`, `land_number`, `project_id` → projects 99.0%) | Transactions carry only `building_name_en` (text, 72% filled). Match on name within project/area | ❌ |
| **H5 Unit (property)** | `unit_id` | Registered unit: the physical asset, *not* the listing | `units` = **listings** (`unitNumber`, `normalizedUnit`, `project`, `building`, `titleDeedMeta` ~1%, permit ~3%) | `dld_units` (2,409,469; `property_id`; `parent_property_id` → building 85.6%; `project_id` → project 96.1%; `unit_number`, `floor`, `rooms_en`, `actual_area`) | **DLD transactions and Ejari rows carry no unit id.** Matching is probabilistic (project + building + size ± + rooms). The in-house pipeline already does this: `latest_combined_data` carries `property_id_u` / `property_id_bld`, so reuse its matcher | ❌. Reuse the in-house matcher |
| **H6 Agency** | `agency_id` | Licensed brokerage office | `organizations` (41; ORN on 34), directory | `dld_offices` (2,561 ORNs, 1–4 rows each; no name column) | ORN (DLD ≤5 digits); fallback trade licence → `license_number` | 🟡 registry in; staging ORNs are test values (0/33 match) |
| **H7 Broker** | `broker_id` | Licensed agent | `users` (agency roles; BRN on 30/72), directory | `dld_brokers` (8,112; BRN unique; ORN → offices 100%) | BRN (+ name + ORN) | 🟡 registry in; staging BRNs are test values (0/34 match) |
| **H8 Customer** | `cust_id` | Person (buyer, tenant, enquirer) | `users` (role `user`), `leads`, `contacts`, `anonId` | **None.** DLD and Ejari have no party identity (only `no_of_parties_role_*`, `tenant_type`) | userId, anonId, hash(email), hash(phone) | ❌ resolver to build (internal only by design) |
| **H9 Campaign** | `camp_id` | Ad campaign | `leads.leadSource` (+ `customFields`) | None in R2 | Platform campaign id | ❌ no ad data anywhere (H4 in `04_FEASIBILITY.md`) |
| **H10 Time** | date | Day → month → quarter | all `createdAt`s | `instance_date`, `contract_start_date`, forecast months | | ✅ trivial. DQ: transaction dates back to year 1416, Ejari dates up to 2205 |

**Other emirates:** Abu Dhabi (`prod__abudhabi__analytics__sales`, 127k sales, district / community / project as text), Ajman (`dev__ajman__analytics__stats`, district × quarter aggregates, dev only) and RAK (`rak__raw__figures`, monthly figures from PDFs) feed H1, H3 and the market facts at whatever grain they have. They join by name only.

## 3. Facts

| Fact | Grain | Source | Hub keys (and how they're obtained) | Measures / attributes |
|---|---|---|---|---|
| **F1 `f_dld_transaction`** | Registration | `truestates_r2.dld_transactions` (1,830,142; 76% Sales; refreshed every 15 min) | loc (`area_id`, `master_project_en`), proj (`project_number`, 74%), bldg (name match), unit (matcher), time | `actual_worth`, `procedure_area`, `meter_sale_price`, `trans_group_en`, `procedure_name_en`, `reg_type_en` (off-plan / ready), `rooms_en`, `has_parking`, parties |
| **F2 `f_rent_contract`** | Ejari contract | `dld_rent_contracts` (4,743,886) | loc (`area_id`; master project 35%), proj (`project_number`, 18%), time | `annual_amount`, `contract_amount`, start/end, New/Renew, property type/sub-type, usage, `tenant_type`, `no_of_prop` |
| **F3 `f_listing`** + `f_listing_event` | Listing; view / favourite / share / impression | `units`, `unitevents`, `listingappearance*` | unit (H5 via matcher), bldg, proj, loc (`locationId` → H1), agent, agency, customer (`user` / `anonId`) | ask price, size, beds, status history, published / unpublished, quality scores |
| **F4 `f_lead`**, `f_activity`, `f_appointment` | Lead / touch / viewing | `leads`, `activities`, `appointments` | customer, broker, agency, campaign, listing / unit | source, intent, response time, outcome |
| **F5 `f_opportunity`** + `f_opportunity_stage` | Deal pipeline (+ stage changes) | `opportunities` (stage history **not captured by the app**: an instrumentation request) | customer, broker, agency, unit | amount, probability, stage, close date |
| **F6 `f_deal`** | Closed deal (sales order) | `salesorders` (+ `icmtransactions`, `commissions`) | broker, agency, unit, customer, **`dld_transaction_id` / `ejari_contract_id`** (match on project / building + date window + price ± + size ±) | price, commission, fees (transfer fee by authority is already on sales orders) |
| **F7 `f_area_month`** (mart) | DLD area × month | F1 + F2 + forecasts + F3/F4 | loc, time | median price/sqm, volume, rent, yield (`dubai_market_yield_report`), forecast p10–p90 (`final_chronos_forecasts`, `forecast_ledger`), supply (listings), demand (searches, views, leads), our share of registrations |
| **F8 `f_forecast`** | Area × issue month × target month | `dubai__validation__forecast_ledger`, `dubai__model_requirements__final_chronos_forecasts`, `dubai__processed__all_area_metrics` (38 modelled areas) | loc (`area_key` = DLD `area_id`), time | predicted, p10 / p90, horizon, error once actuals arrive |
| **F9 `f_macro_month`** | Series × month | R2 macro cache (gold, oil, DFM); `marketinsightsnapshots` (CBUAE rate, EIBOR, population) | time | value |
| **F10 `f_scorecard`** | Project / developer score | `dubai__raw__project_scorecard`, `developer_scorecard`, `dubai_re_classification_dld`, plus the scores already in `latest_combined_data` (Grade, Developer Tier, Composite Score) | proj, dev | grades, tiers, composite scores |

## 4. The edges that unify (graph view)
```
(Customer)-[ENQUIRED {lead}]->(Listing)-[OF]->(Unit)-[IN]->(Building)-[IN]->(Project)-[BY]->(Developer)
(Broker)-[WORKS_AT]->(Agency)            (Listing)-[LISTED_BY]->(Broker)
(Deal)-[CLOSED_BY]->(Broker)  (Deal)-[REGISTERED_AS]->(DLDTransaction|EjariContract)-[ON]->(Unit)
(Unit|Building|Project)-[LOCATED_IN]->(Community)-[IN]->(MasterCommunity)-[IN]->(DLDArea)-[IN]->(Emirate)
(DLDArea)-[HAS_FORECAST {month, p10..p90}]->(Forecast)     (Lead)-[FROM]->(Campaign)
```
- **Load-bearing edges:**
  - `Listing → Unit`
  - `Deal → DLDTransaction`
  - `Community → DLDArea`
  - `Broker → Agency` (via BRN/ORN)
- These four are what connect *our* activity to *market* truth. Each one depends on a crosswalk in §5.

## 5. Crosswalks to build (priority order)

| # | Crosswalk | From → to | Signal | Measured today | Method |
|---|---|---|---|---|---|
| X1 | **Location v1** ✅ | DLD `area_id` + `master_project_en` → `locationnodes` | Names, project votes, twins | **v1 (2026-12-11): 90.6% of 2025+ DLD sales rows resolve (75.4% at conf ≥ 0.75)**; 7 twin-node groups. Was 11.6% / 26.5% exact | `reference/location_crosswalk_v1.csv`, resolver `udl/crosswalk.py` (M11) |
| X2 | **Project** ✅ | app `projects` → `dld_projects` | name (fuzzy), place, developer, unit count, handover | **272/404 Dubai projects matched (248 auto), 43 candidates**. Was 0.2% exact | `reference/project_crosswalk_v1.csv` (M11) |
| X3 | **Developer** ✅ | app `developers` → `dld_developers` | core name, brand family, X2 votes | **62/74 developers → 245 DLD entities**. Was 1.4% exact | `reference/developer_crosswalk_v1.csv` (M11) |
| X4a | **Building name** ✅ (D-033) | app listing building names → DLD building names (per project) | name + identical numbers, same place, distance | **191 of 538 Dubai app buildings matched (313 listings), 111 candidates** | `reference/building_crosswalk_v1.csv` (M15) |
| X4 | **Unit / building** | app listing → `dld_units` / `dld_buildings` | project (X2) + building name + `unitNumber` / `normalizedUnit` + size | not measured yet | Reuse the in-house matcher (`property_id_u` in `latest_combined_data`) |
| X5 | **Deal ↔ registration** ✅ (lookalike groups, D-030 amendment) | `salesorders` → `dld_transactions` / `dld_rent_contracts` | place, DLD project, date, price, size, bedrooms | **Mock: precision 99.7% / recall 92.7% at real DLD density; 93% / 62% with messy data (rentals hardest)**. Staging: test data | `scripts/12_match_deals_to_dld.py` (M13, D-030). Exact once `dldReference` / Ejari no. is captured |
| X6 | **Broker / agency** | users / orgs → DLD brokers / offices | BRN / ORN + name; trade licence → `license_number` | Registries in (2026-12-11). Staging: BRN 0/34, ORN 0/33, names 0/203: staging values are test data | Exact BRN/ORN, then name + ORN check; measure on production. Mock: give mock agents real BRNs |
| X7 | **Customer** | users, leads, contacts, anonId | ids, hashed email / phone | 24 users hold the 122 linked leads (staging) | Deterministic first, then probabilistic |

## 6. Data-quality rules (from the profile)
- **Transactions:** `instance_date` has values back to year **1416**. Clamp them or quarantine dates before 2000.
- **Ejari:** `contract_end_date` / `contract_start_date` reach year **2205**. Clamp them.
- **Snapshot storage:** `dda/v1/transactions` keeps **3,261 full snapshots (~199 GB)**, a full copy every 15 minutes. That's a storage cost and not a data issue, but it's worth a retention policy, for example keeping one snapshot per day after 7 days.
- **In-house processed files** store numbers as strings in places (e.g. `project_number: "399.0"`). Cast them at L1.
- **Identifiers are numeric with float artefacts** (e.g. `area_id_u: "350.0"`). Normalise them to integers at L1.

## 7. What changes for the mock (D-023 follow-up)
- ✅ **Done (D-029, 2026-12-11):** the `dld` step is re-anchored on real entities: real price levels, projects, units, ORNs and BRNs.
- **Amended:** the simulated DLD *activity* is kept in the world store because methods are validated against its ground truth. It sits on real entities and is never mixed into `truestates_r2`.
- **Analytics then read market truth from `truestates_r2`** and app behaviour from the mock DB, which is exactly how production will work.

## 9. Hubs built (D-031, 2026-12-11)
- `scripts/13_build_hubs.py` builds **H6 Agency, H7 Broker/agent, H2 Developer, H3 Project and H8 Customer** into `truestates_udl__<app>`.
- **H1 Location** ✅ as `hub_location` (D-033): the Dubai tree with plausible names and labelled coordinates; H4 Building partly (DLD building names, matched to app names).
- **Still to build:** H5 Unit (X4, late), H10 Time (trivial), H9 Campaign (last, D-032).
