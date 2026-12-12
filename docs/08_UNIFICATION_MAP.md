# Unification map: how and where the data can be unified, and what's available today

Status as of 2026-12-09, checkpoint CP-2. Crosswalk v0 and the TTL finding are included. Availability is measured on `truestates_staging` (all orgs, demo orgs included, per D-012).

## 1. Sources and availability today

| # | Source | Where it lives today | What's there (staging) | Native keys | Available? |
|---|---|---|---|---|---|
| S1 | **Agencies** | Mongo: `organizations`, `agencypublicprofiles`, `publicdirectoryentries` (kind = agency), `contracts`, `creditledgers` | 41 orgs (incl. demo and sandbox). RERA/ORN on 34/41, trade licence on 36/41. Directory: 39 agencies, 34 with ORN. Subscriptions (53 contracts) and credit burn (639 ledger rows) | `organizations._id`, **ORN**, trade licence no., `publicSlug` | ✅ Internal. External registry ❌ |
| S2 | **Brokers / agents** | Mongo: `users` (agency roles) with embedded `publicProfile`, `publicdirectoryentries` (kind = agent), `contacts.licenseNumber`, `brokerregistrations` | 72 live agency users. BRN on 30. Directory: 78 agents, 28 with BRN, 50 with their agency's ORN. 4 onboarding registrations | `users._id`, **BRN**, profile slug | ✅ Internal. External registry ❌ |
| S3 | **DLD (registry)** | **✅ CP-4: full DLD tables on R2 (`dda/v1`, prod refresh), loaded into local Mongo `truestates_r2`:** transactions 1.83M, Ejari 4.74M, units 2.41M, buildings 260k, projects 3.5k, developers 2.4k (D-025, D-026, `10_UDL_SCHEMA.md`). **No brokers/offices registry.** *Staging-only view, kept for history:* **Not in Mongo as raw data.** Cached outputs of `intelligence-api` in `marketinsightsnapshots`. Raw data sits in the intelligence-api's own store and in DLD open data | Sales transactions: 1,862 rows / 81 areas / May–Nov 2026, plus comparables 16,836 rows / 13 areas / Sep 2024–Dec 2026. "developers" domain sourced from DLD transactions. Units carry title-deed meta (1%) and permit (3%). Transfer fees by authority on sales orders (DLD 76, SLGD 4, ADM 2, FUJ 1) | DLD **area name**, project name (string), *registry unit ref, project number, permit*: mostly absent | 🟡 Thin cached slice. Raw ❌ |
| S4 | **Other government / macro** | **On R2 (CP-4):** gold, oil and DFM macro caches; Abu Dhabi sales (127k), Ajman quarterly stats (dev), RAK monthly figures (from PDFs). No CBUAE/EIBOR series on R2. Also cached in `marketinsightsnapshots` (domains economy, population, markets, news) | CBUAE base rate, EIBOR, mortgage-rate estimate ("historical approximation"). FCSC 2023 population baseline (static). World Bank. Al Jazeera news headlines. Several are "fallback" baselines, not live | scope strings (country / emirate) | 🟡 Thin, partly static |
| S5 | **In-house analytics** | External **`intelligence-api`** (628 snapshots), "Area Price Predictor API", "TruEstates Core API". Cached in `priceforecasts`, `areatrends`, `marketinsightsnapshots`. Plus scores computed inside the app | Forecasts (area and point), news-adjusted outlook, tiles (median price, rate/sqm, rent, volume), trends, comparables, price bands, segments, size curve, feature prices. In-app: `agencyareasnapshots`, `agencyinventorysnapshots`, directory `rankScore`, `listingQualityScore`, `freshnessScore`, `dealmatches.score`, `landingpages.stats` | DLD area name, slug, `lat,lng` string, scope strings. **Never `locationnodes._id`** | ✅ Outputs. 🟡 Joinable (12% of listings) |
| S6 | **Portal behaviour** | Mongo: `unitevents`, `wishlists`, `suggestlogs`, `listingappearanceevents`, `chatmessages` | 305 events (81% anonymous), 96 wishlists, 64 typeahead queries, 4,264 impressions | `users._id`, `anonId`, unit `_id` | 🟡 Coarse |
| S7 | **CRM operations** | Mongo: `leads`, `activities`, `tasks`, `appointments`, `opportunities`, `offers`, `salesorders`, `icmtransactions`, `kpitargets` | See `04_FEASIBILITY.md` H7. Concentrated in the 2 demo orgs | internal `_id`s | ✅ Structure. 🟡 Volume |
| S8 | **Marketing / ads** | Nothing. `advertisements` and `marketingconnectorconfigs` are empty. The schema declares `MarketingConnectorConfig` with sync logs and webhooks | none | campaign id (future) | ❌ |
| S9 | **External portals** (Bayut, Property Finder, dubizzle) | Indirect only: `listingimportjobs` (file names such as "Bayut - Exported…", "dubizzle…"), `leadSource` values Bayut / Property Finder, `locationnodes.externalIds.{bayut,pf}` (all empty), `projects.externalRefs.bayutProjectId` (1%) | Import history only | portal listing ID, location ID | 🟡 Hooks exist, data empty |

**What DLD publishes as open data:** transactions, rentals (Ejari), projects, valuations, land, buildings, units, brokers, developers ([DLD open data](https://dubailand.gov.ae/en/open-data/research/dubai-real-estate-market-annual-data-review-2025); scope per [dp.ae](https://dp.ae/blog/post/198/what-dld-data-reveals-about-dubais-property-market/). Access terms still need checking). Scale: about 270k transactions and over 1M rental contracts in 2025.

## 2. Where it unifies: the conformed hubs

Unification means agreeing a canonical key per entity and keeping a **crosswalk** from every source key to it. Nine hubs carry everything in the PRD:

| Hub | Canonical key | Source keys to crosswalk | Status today | Who owns the crosswalk |
|---|---|---|---|---|
| **Location** | `locationnodes._id` (community / subcommunity) | DLD `area_name_en`; intelligence slugs; `lat,lng` scope strings; Bayut/PF location IDs; free-text `communityName` | 🟡 **Crosswalk v0 built (CP-2):** 33/82 DLD areas, 94.6% of DLD transaction rows, 28/82 intelligence slugs. Listings that can reach an area go 12% → 35%. The location tree has duplicate communities (JVC ×2, Jebel/Jabal Ali First, Dubai Land Residence ×2) | Data science + product |
| **Project** | `projects._id` | DLD `project_number`, DLD project name, `bayutProjectId`, `units.customProjectName` | ❌ Name match 104/1,241 | Data science |
| **Developer** | `developers._id` (`developerId` DV-…) | DLD developer number/name, `units.customDeveloperName` | 🟡 Projects are linked (100%). Listings are not (0.5%) | Product |
| **Unit** | `units._id` (listing) → *registry unit* | DLD unit / registry ref, title-deed no., permit / Trakheesi, `listingexternalrefs.externalId`, portal listing IDs | ❌ permit 3%, title deed 1%, unit no. 6% | Product (capture at listing) |
| **Agency** | `organizations._id` | **ORN** (DLD offices), trade licence, directory slug | ✅ ORN 34/41 | Sales ops |
| **Broker** | `users._id` | **BRN** (DLD brokers), directory entry, `contacts.licenseNumber` | 🟡 BRN 30/72 | Sales ops |
| **Customer** | `users._id` (portal account) | `anonId`, hashed phone/email (`dedupeKeys`), `contacts`/`accounts`, `leads.userId` | 🟡 Known users are linked. Anonymous → known ❌ | Product + CRM |
| **Campaign** | campaign id (new) | ad platform campaign/adset IDs, `leadSource`, UTM | ❌ | Marketing |
| **Time** | calendar date → month → quarter | event timestamps, `period` strings (YYYY-MM), DLD `instance_date` | ✅ | - |

## 3. Where in the architecture

```
 SOURCES                        LANDING (raw, per source)        CONFORMED (hubs + crosswalks)       SERVING
 ───────                        ──────────────────────────       ─────────────────────────────       ───────
 Mongo app DB (S1,S2,S6,S7) ──► CDC: change streams / Debezium ─┐
 intelligence-api (S5,S3*)  ──► versioned output tables ────────┤   location/project/unit/developer  ─► Neo4j graph (entities+relations)
 DLD open data (S3)         ──► daily/weekly batch ─────────────┼─► agency/broker/customer/campaign  ─► warehouse facts (history, PIT)
 Govt macro (S4)            ──► monthly batch ──────────────────┤   hubs + match confidence          ─► scores (lead, opportunity,
 Ad platforms (S8)          ──► daily connector ────────────────┤   + review queues                      demand, runway, fairness)
 Portals (S9)               ──► import / feed ──────────────────┘                                     ─► one intelligence API
```

- **The unification point is the conformed layer.** The PRD calls it "identity resolution", but here it is literally the hubs above, each with a crosswalk table that records match method, confidence and review status.
- **The graph** (Neo4j, already in use) holds hub entities and their relationships: agent–community performance, listing–project–developer, customer–lead–deal.
- **The warehouse** holds the facts at full history and grain: transactions, events, activities, spend. Mongo holds current state only, so point-in-time history has to be built in the warehouse.
- **In-house analytics should read from the conformed layer and write back keyed by hub IDs,** not by area-name strings. That one change makes S5 joinable to everything else.

## 4. How far each unification can go today

| Unification | Feasible today? | Blocker | Fix |
|---|---|---|---|
| Agency ↔ DLD offices | Yes, once the registry is loaded (ORN on 83% of orgs) | No registry data | Load DLD brokers/offices open data |
| Broker ↔ DLD broker registry | Partly (BRN on 42% of agency users) | Missing BRNs | Make BRN mandatory at onboarding, plus a review queue |
| Listing ↔ DLD unit / transaction | No | Permit/unit-ref capture 1–6% | Mandatory permit field (Dubai law requires a permit to advertise anyway) |
| Listing ↔ project ↔ developer | No (0.7%) | Free-text project and developer names | Fuzzy match on `customProjectName` and `customDeveloperName` plus geo, then review |
| Community ↔ DLD area ↔ intelligence | 🟡 v0 done: 94.6% of DLD transaction rows mapped | 18 rows need review; Abu Dhabi areas are unmapped; duplicate nodes in the tree | Review queue, then fold `locationnodes` duplicates |
| Behaviour history (searches, impressions, feature use) | ❌ in Mongo by design | **TTL indexes purge it** (30 days – 6 months, D-018) | CDC into the warehouse before expiry |
| Customer (anonymous → known) | No | `leadId`/`anonId` not stitched | Write `anonId` at enquiry, and backfill `UnitEvent.leadId` |
| Lead ↔ campaign ↔ spend | No | No ads source | Ads connector, with campaign id on the lead |
| Deal ↔ commission ↔ agent | Yes (75–95%) | - | - |
| Intelligence ↔ everything | 12% of listings | Keyed by strings | Crosswalk now. Hub-keyed outputs later |

The mock data (`09_MOCK_DATA_PLAN.md`) generates each source **in its native shape, with realistic imperfections**. That way the hub and crosswalk logic gets built and tested against the same mess it will meet in production.

## 5. CP-4 update: what R2 changed (2026-12-10)
- **DLD (S3):** goes from 🟡 to ✅ for market data. The full registry and activity tables are on R2 and in local Mongo `truestates_r2`.
  - Internal DLD joins are strong:

    | Join | Match rate |
    |---|---:|
    | Transaction project number → projects | 99.5% |
    | Unit → building | 85.6% |
    | Unit → project | 96.1% |
    | Project → developer | 99.8% |

  - Joins *to the app* are weak and need crosswalks X1–X5 (`10_UDL_SCHEMA.md` §5).
  - Transactions and Ejari rows carry no unit id.
- **Agency / broker registries (S1/S2 external):** still ❌. They aren't on R2, so the dda feed should add DLD brokers and offices.
- **In-house analytics (S5):** the raw outputs are on R2 and in `truestates_r2`:
  - forecasts with p10–p90 bands and a validation ledger, keyed by **DLD `area_id`**
  - per-area model metrics (38 areas)
  - a transaction × unit × building × project × developer join with scores (`latest_combined_data`, 847k)
  - yield report
  - cleaned rentals and transactions

  The location hub must carry DLD `area_id` so these join to listings and agents.

## 6. CP-5 update (2026-12-11): crosswalks v1
- **DLD → app** joins are now built:
  - X1 location: 90.6% of 2025+ DLD sales rows resolve
  - X2 project: 272/404
  - X3 developer: 62/74
  - Files are in `reference/`; the resolver is `udl/crosswalk.py`; the method is M11.
- **Agency / broker (X6):**
  - The DLD registries are in `truestates_r2`.
  - Production recipe: exact BRN join, then infer the agency ORN from the majority of its agents, then flag agents registered elsewhere. Shown in NB02 §8 on mock data.
  - Staging values are test data, so the real rate needs production data.
- **Still open:** X4 unit/building, X5 deal ↔ registration, X7 customer.
