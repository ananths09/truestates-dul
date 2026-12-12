# Feasibility assessment: can the PRD's questions be answered from the staging dump?

| | |
|---|---|
| PRD | *Unified Data Layer PRD v2* (Google Doc `1iSNll0qOkumkaBuXis0iJp3vbqrFRBy6Wi33sU7dVAs`) |
| Data | MongoDB `truestates_staging` on `localhost:27017`, 263 collections, ~25.8k documents. Data runs to 2026-12-08 |
| Schema reference | `relationships.csv` (repo root, supplied by the user): 906 declared model-level FK edges |
| Evidence | `scripts/01`–`04`, outputs in `data/profile/`, replayable in `notebooks/01_feasibility_replication.ipynb` |
| Last updated | 2026-12-09 (CP-2: crosswalk v0 and TTL finding added. Mock-data results are in `notebooks/02_mock_first_insights.ipynb`) |

"The questions" here means every question in the PRD: the 4 illustrative questions, the 7 intelligence scores, the 10 bird's-eye capabilities, the analytics for each stakeholder, the identity-resolution rules and the 6 open questions (decision D-005).

## Rating scale

Each item gets two ratings, because staging data is thin by nature (decision D-007).

- **Structure:** does the database capture the needed data, and can it be linked?
- **Substance:** is there enough real data in this dump to give a meaningful answer?

| Symbol | Meaning |
|---|---|
| ✅ | Yes |
| 🟡 | Partly: captured but sparse, unlinked, or needs a crosswalk or more history |
| ❌ | No: not captured anywhere in this database, so it needs a new source or new instrumentation |

---

## 1. Headline findings

**H1. The CRM and the portal are one database, not two sources.**
- Agents, agency admins and portal customers are all documents in the same `users` collection. Role decides which is which: `agency_agent`, `agency_admin`, `user` and so on.
- Portal enquiries land directly in `leads`, with `leadSource` values such as "Make an Offer" and "Property Showcase".
- The agent's portal broker profile is embedded in the user record (`users.publicProfile`). 69 of the 72 live agency users have one.
- For the PRD this means:
  - Most of the agent and customer identity resolution the PRD plans is already handled by internal foreign keys.
  - Ingestion for the CRM and the portal can be a single change-data-capture stream from MongoDB.

**H2. Customer identity is mostly a solved join, except for anonymous visitors.**
- 90% of live leads (122/135) carry `leads.userId`, which links to a portal account.
- Those 122 leads belong to only **24 distinct users**, and one user alone has 49 leads (almost certainly QA). Real customer coverage is far smaller than the 90% suggests.
- The real gap is anonymous browsing:
  - 81% of `unitevents` have no user attached.
  - Only 3 leads carry an `anonId`.
  - `UnitEvent.leadId` is declared in `relationships.csv` but never populated.

**H3. In-house intelligence is in the dump, but as islands keyed by area-name strings.**
- The outputs are present as cached results:
  - `priceforecasts`: 28 Dubai areas, 2BR and 3BR, 2019 to mid-2027
  - `areatrends`
  - `marketinsightsnapshots`: DLD transactions, tiles, area and property forecasts, and the "public-outlook" series with news-adjusted forecasts
- DLD transaction history comes in two parts:
  - `truintel-transactions`: 1,862 distinct rows, 81 areas, May–Nov 2026
  - `truintel-comparables`: 16,836 distinct rows, 13 areas, Sep 2024–Dec 2026, about 27 months
- They are keyed by **DLD official area names** ("Marsa Dubai", "Al Barshaa South Third") or by their own slugs, not by `locationnodes`.
- Match rates against the location tree are low:

  | Source | Matching areas |
  |---|---|
  | `priceforecasts` | 9/28 |
  | `areatrends` | 8/28 |
  | Transaction areas | 15/81 |
  | public-outlook slugs | 11/41 |

- As a result, only **12% of live listings (156/1,296)** can be paired with a forecast today.
- **A DLD-area ↔ community crosswalk is the single highest-leverage piece of work.**
- *Update CP-2:* crosswalk v0 (`reference/area_crosswalk_v0.csv`, D-016) maps 33/82 DLD areas, which cover **94.6% of DLD transaction rows**. Listings that can reach an intelligence or DLD area go from **12% to 35%**. 18 of the mappings need review.

**H4. There is no ad spend data anywhere.**
- `advertisements` and `marketingconnectorconfigs` are both empty.
- `campaigns` holds one draft *email* campaign.
- `Lead.connectorInstanceId` is declared but never populated.
- Every spend-based metric in the PRD is therefore ❌ until an ads source is connected: cost per lead, cost per deal, ROI, spend-to-revenue ratio and channel reallocation.

**H5. Portal behaviour data is thin and coarse.**
- `unitevents` has 305 events (view, favourite, share). There are no sessions, filters, dwell time or comparisons.
- `suggestlogs` has 64 typeahead queries. `savedsearches` is empty.
- `listingappearanceevents` (4,264 server-side impressions) gives an impression → view funnel.
- `productevents` is about CRM feature usage, not portal behaviour.
- The PRD's intent model needs search-filter, dwell-time and session events that are not instrumented.

**H6. Listings are well located but almost never linked to a project or developer.**
- 99% of live `units` have a `locationId`.
- Only 0.7% link to a `project` and 0.5% to a `developer`.
- 3% have a permit number, 1% a title deed and 6% a unit number.
- So:
  - Unit-level matching to DLD transactions isn't feasible today.
  - The developer "own projects" view can't be built from listings.
- `projects` itself is rich: 453 projects, all linked to a developer, with handover year, total units and a payment plan. That gives a supply pipeline.

**H7. The CRM chain from lead to commission exists but is sparsely linked.**

| Link | Coverage |
|---|---|
| Opportunity → lead | 19% |
| Opportunity → unit | 21% |
| Sales order → opportunity | 76% |
| Sales order → selling agent | 75% |
| Sales order → unit | 46% |
| Sales order → commission amount | 95% |

- `icmtransactions` gives per-agent commission lines, and `kpitargets` gives monthly targets.
- `SalesOrder.opportunityId` is **polymorphic**: `crm` points to `opportunities`, and `dealmatcher` points to `offers`. `relationships.csv` lists only `Offer`, so decision D-010 records the correction.

**H8. Staging is dominated by test data and needs hygiene filters before any number is reported.**
- 71% of leads are soft-deleted.
- About half of opportunity names or descriptions look like test or demo records.
- CRM activity is concentrated in **2 organisations**: Andstone Realty and XYZ Broker Agency.
- There are outliers:
  - An opportunity amount of 1.2e209
  - A date in the year 222222 (the profiler crashed on it)
  - `closeDate` values in the year 2000
  - `expectedMoveInDate` in 2100

**H9. Behavioural and operational history is purged by TTL indexes (found at CP-2).**
- `suggestlogs` are deleted after 90 days, `productevents` after 180.
- `listingappearanceevents`, `listingappearanceobservations` and `listingfairnesstelemetries` expire via `expiresAt`.
- `apirequestlogs` and `webhookevents` go after 30 days, and `auditlogs` after 1 day.
- Mongo is therefore structurally unable to hold the history that intent, demand and funnel analytics need. The UDL must capture these collections via CDC before they expire (D-018).

---

## 2. The four illustrative questions

| # | Question | Structure | Substance | What exists | What's missing |
|---|---|---|---|---|---|
| Q1 | **Agency:** which agents should cover a given community next quarter? | 🟡 | ❌ | **Agent supply footprint** by community: `units.createdBy`/`organizationId` × `locationId` (99%). **Deals per agent:** `salesorders.sellingAgentId` (75%) and `icmtransactions`. **Area demand counts:** `agencyareasnapshots` (leads, views, listings by area × range) and `requirements.criteria.community` | Deals by community: sales order → unit is only 46%, and sales orders carry emirate, not community. The probe found **24 non-cancelled orders with an agent and a community, covering 5 agents**. The listing footprint (709 listings, 14 agents, 79 communities) is dominated by one bulk-importing account. The community demand forecast needs the crosswalk (H3) and demand history longer than ~6 months |
| Q2 | **Agent:** which of today's new leads should I contact first? | 🟡 | 🟡 | Lead attributes: source, budget, requirement, `intentLevel`, `clientType`. Status history in `leads.logs[]`. Portal behaviour per lead via `leads.userId` → `unitevents.user`/`wishlists`. Activity history. Outcome labels: 31 converted leads, 10 won opportunities traced to a lead | Behaviour exists for only 16 logged-in users (12 of them have leads). Live leads map to just 24 distinct users, and one has 49 leads. About 30 labels, too few to train a model. A **rule-based score is feasible now; a trained one is not.** `UnitEvent.leadId` and `Lead.sourceListing.unitId` are declared but never written |
| Q3 | **Developer:** will a planned launch absorb in a community, and which brokers should sell it? | 🟡 | 🟡 | **Supply pipeline:** `projects` (453, handover 2026–2029 ≈ 200k units, developer 100%, location 98.5%). **DLD transactions:** 1,862 rows, 81 areas (May–Nov 2026), plus 16,836 comparables rows, 13 areas (Sep 2024–Dec 2026), split off-plan vs existing. **Broker listing footprint:** `publicdirectoryentries` (services, live listings, rank score) | Absorption needs the project inventory matched to DLD transaction project names. There's no key, and an exact name match after normalising links only **104 of 1,241** DLD projects to `projects`. Deep history covers just 13 areas. Broker *sales* performance by property type and area is thin (sales order `projectId` 18%, `developerId` 35%) |
| Q4 | **Buyer:** is this asking price fair, and is the area likely to appreciate? | ✅ | 🟡 | Price on 98% of live listings, plus size and bedrooms. DLD comparables (rate/sqm by area and unit type). Price forecasts and news-adjusted outlook series. Area tiles (median sale price, rate/sqm, rent) | Coverage is the limit: forecasts cover Dubai, mostly 2–3BR, and connect to only 12% of listings until the crosswalk exists. **Probe:** 475 live resale listings have price and size, and 69 match a DLD area without a crosswalk. Their median asking price/sqft is 8% below the DLD median for the area, so the method works. Per-unit predictions with confidence bands exist for only 23 property-scope snapshots |

**Q4 is the one closest to answerable today.** Once the crosswalk exists, it becomes ✅ for Dubai.

---

## 3. Intelligence layer: the seven scores

| Score | Structure | Substance | Notes |
|---|---|---|---|
| Behaviour and intent | 🟡 | ❌ | Only view, favourite and share events. Needs search, filter, dwell-time and session instrumentation (H5) |
| Lead score | 🟡 | 🟡 | Heuristic version now; a trained version needs labels and the lead ↔ behaviour join (Q2) |
| Opportunity score (listing × segment × agent) | 🟡 | ❌ | Needs behaviour segments, agent × community outcomes and the crosswalk |
| Flipping and resale | 🟡 | ❌ | About 27 months of transactions, but in only 13 areas. No per-unit registry key, so resale history per unit can't be followed |
| Demand forecast (community × type × quarter) | 🟡 | ❌ | Portal demand history is about 6 months and thin. DLD volume by area is the better near-term proxy |
| Runway and pipeline | ✅ | 🟡 | `opportunities` has amount, probability, `closeDate` and `forecastCategory`, and `kpitargets` has monthly targets. Works for 2 orgs. Needs outlier filters |
| Price and adjusted forecast | ✅ | ✅ | Already produced. `public-outlook` carries `projected` and news-`adjusted` series. Joining to listings is the issue (H3), not producing the forecast |

## 4. Bird's-eye capabilities

| Capability | Structure | Substance | Notes |
|---|---|---|---|
| End-to-end funnel, ad spend → commission | ❌ | ❌ | No spend (H4). The lead → opportunity → sales order → commission part is 🟡 (H7) |
| Intent-based lead prioritisation | 🟡 | 🟡 | See Q2 |
| Agent performance vs local demand | 🟡 | ❌ | See Q1 |
| Demand forecasting by community and type | 🟡 | ❌ | See the scores table |
| Revenue outlook and runway | ✅ | 🟡 | Pipeline-weighted revenue vs `kpitargets`. Cash runway ❌: there is no fixed-cost field |
| Personalised recommendations with price guidance | 🟡 | ❌ | Event data is thin. The Qdrant embeddings are not in this dump |
| Investment and resale analytics | 🟡 | 🟡 | Yields from tiles (median rent and price by area). Resale per unit ❌ |
| Development opportunity identification | 🟡 | 🟡 | Supply pipeline ✅. The demand side is thin |
| Broker network ranking by type and area | 🟡 | 🟡 | Ranking by listings ✅ (`publicdirectoryentries`). Ranking by deals is thin |
| Ecosystem-wide market intelligence | ✅ | ✅ | `marketinsightsnapshots`: transactions, tiles, trends, segments, economy, population, AI signals |

## 5. Stakeholder analytics, area by area

### Agent

| Area | Str. | Sub. | Basis |
|---|---|---|---|
| Activity | ✅ | 🟡 | `activities`: note 89, task 43, meeting 39, email 21, WhatsApp 11, call 10, phone 5. Plus `appointments` (24 viewings). Response time = lead `createdAt` → first activity |
| Time allocation | 🟡 | ❌ | No durations are logged. Activity counts by segment are only a proxy |
| Spend | ❌ | ❌ | H4 |
| Performance and profitability | ✅ | 🟡 | `salesorders` + `icmtransactions` (commission per payee, by market). By community 🟡 (H7) |
| Conversion by stage | 🟡 | 🟡 | Lead status history in `leads.logs[]`. Opportunities hold the current stage only, with no stage timestamps |
| Pipeline (age in stage, stalled) | 🟡 | 🟡 | Age in stage works for leads. Opportunities need stage-change history |
| Benchmarking | ✅ | 🟡 | Within an agency ✅. Against market peers needs more active agencies (only 2 now) |
| Outlook | 🟡 | ❌ | Depends on the demand forecast and the crosswalk |

### Agency

| Area | Str. | Sub. | Basis |
|---|---|---|---|
| Team overview | ✅ | ✅ | `users` (roles, org, manager, hierarchy), specialisation from listings by community and type |
| Performance tiers | ✅ | 🟡 | Computable. Too few agents and deals to be meaningful |
| Per-agent performance | ✅ | 🟡 | Spend part ❌ |
| Expenses | 🟡 | 🟡 | Listing and portal costs ✅ via `creditledgers` (639 entries: reserve, capture, refund…). Ad spend ❌ |
| Outcomes and ratios | 🟡 | 🟡 | Revenue per agent and listings per agent ✅. Spend ratios ❌. Days listing → sale 🟡 (`publishedAt` → Sold status, no sale timestamp) |
| Market position | ✅ | 🟡 | Units by org × location. `agencyareasnapshots` and `agencyinventorysnapshots` already exist |
| Outlook (1–2 quarters) | 🟡 | ❌ | Demand forecast gap |
| Runway | ✅ | 🟡 | Pipeline coverage vs target ✅. Cash runway ❌ (no fixed-cost data, which is PRD open question 5) |
| Recommendations (territory, hiring, churn, coaching) | 🟡 | ❌ | Churn risk could use `users.status`/`deletedAt` trends plus activity decay. Too little history |

### Customer

| Area | Str. | Sub. | Basis |
|---|---|---|---|
| Personalised recommendations | 🟡 | ❌ | H5 |
| Price-fairness indicator | ✅ | 🟡 | Q4 |
| Community insights (trends, yields, supply, forecast) | ✅ | 🟡 | Tiles, transactions, `projects` pipeline, outlook, `landingpages.stats` (median/p5/p95 asking price) |
| Investment metrics (yield, resale upside, holding period) | 🟡 | ❌ | Yields from tiles ✅. Resale and holding period ❌ |
| Alerts | ✅ | 🟡 | `requirements.notifyOnNewMatch` and the deal-match engine exist. `savedsearches` is empty |
| Viewing with a community-specialist agent | 🟡 | 🟡 | Specialist from agent listings by community. `appointments` with `viewing.units` |

### Property developer

| Area | Str. | Sub. | Basis |
|---|---|---|---|
| Ecosystem view | ✅ | 🟡 | DLD transactions (off-plan/existing), tiles, `projects` pipeline. Absorption 🟡 |
| Demand signals | 🟡 | ❌ | Enquiries by community are thin. Buyer profiles are mostly empty (`clientType` 6%, `nationality` 7%) |
| Next opportunity | 🟡 | 🟡 | Pipeline by area vs transaction velocity. The demand side is thin |
| Own projects (velocity, enquiries per unit) | ❌ | ❌ | Listings → project 0.7%. Sales orders → project 18% |
| Broker network | 🟡 | 🟡 | See the capability table |
| Launch planning | 🟡 | ❌ | Needs absorption and demand forecasts |
| After handover | 🟡 | 🟡 | DLD "Existing Properties" transactions by project name. Only 6 months |

### truestates in-house teams

| Area | Str. | Sub. | Basis |
|---|---|---|---|
| Management KPIs | ✅ | 🟡 | Orgs, contracts (plan, MRR), listings, leads, deals |
| Sales and BD (upgrade-ready agencies, developer prospects) | ✅ | 🟡 | `contracts.planKey`, `creditledgers` burn, `productevents` usage, listing volume. Developer prospects from `projects` (top: Emaar 163, Binghatti 27, Sobha 21, Aldar 17, Ellington 13) |
| Product (portal funnel, features, recommendations) | 🟡 | 🟡 | Impressions (`listingappearanceevents`) → views (`unitevents`) → favourite → enquiry. Feature usage ✅ (`productevents`) |
| Marketing attribution | ❌ | ❌ | H4. `leadSource` is filled on only 49% of live leads |
| Data science (versioned features, monitoring) | 🟡 | 🟡 | No point-in-time snapshots in Mongo. Needs the PRD's warehouse |
| Market research | ✅ | ✅ | `marketinsightsnapshots` |

---

## 6. The PRD's identity-resolution rules against reality

| Entity | PRD rule | What the data shows | Recommendation |
|---|---|---|---|
| Agent | Match the CRM agent record and the portal broker profile on licence number | **Already the same record** (`users` + embedded `publicProfile`). BRN is filled for 30/72 live agency users (23 look numeric). 2 BRNs are shared by more than one user. User BRNs match `publicdirectoryentries.brn` 26/29 and `contacts.licenseNumber` 18/20 | Internal key = `users._id`. Use BRN only to join **external** data (DLD/RERA broker registry), with a review queue for missing or duplicate BRNs |
| Customer | Hashed phone, then hashed email | `leads.userId` covers 90% of live leads. `dedupeKeys` already exist (59%). Phone 55%, email 93% | Use the `userId` FK first, then dedupe keys and email/phone hashes. The real work is **anonymous → known** stitching via `unitevents.anonId` (95% filled), backfilled at enquiry time |
| Unit | Project/unit code, permit, transaction reference | Permit 3.4%, unit number 6%, title deed 1%, project link 0.7% | Unit-level matching to the registry isn't feasible yet. Phase 0 should match **at area level** (`locationId` 99% → DLD area via the crosswalk) and push for permit capture at listing creation |

## 7. The PRD's open questions: what the data says

| Open question | Evidence from the dump |
|---|---|
| Authoritative agent identifier when the licence is missing | `users._id`. Licence is an external attribute (see section 6) |
| Kinesis or Kafka | Not a data question. Volumes are tiny. The source is a single MongoDB, so **MongoDB change streams / the Debezium MongoDB connector** is the natural CDC path |
| Who owns the graph schema | `relationships.csv` is the de facto schema map today. It has gaps: the polymorphic `SalesOrder.opportunityId`, `Location` vs `LocationNode`, and 159 declared-but-never-populated edges |
| Which developer pilots | No signal in the data on willingness. By pipeline size: Emaar, Binghatti, Sobha, Aldar, Ellington |
| Will agencies share fixed-cost data | No field exists for it, so it's needed for cash runway |
| Device identity for anonymous users in Phase 1 | Technically possible: `unitevents` already stores `anonId`, IP and user agent. Privacy and consent are the open part |

## 8. What would turn the 🟡/❌ items green, in order of leverage

1. **DLD-area ↔ community crosswalk.** Unlocks Q4, community outlook, absorption and agent-vs-demand. Seed it from `locationnodes.aliases`, transaction area names and the `public-outlook` slugs, then review by hand.
2. **Hygiene layer.** Exclude soft-deleted and test orgs/records, and cap outliers. Every metric depends on it.
3. **Write the declared-but-empty links.** `UnitEvent.leadId`, `Lead.sourceListing.unitId`, `Unit.project`/`developer` (match on `customProjectName`/`customDeveloperName`) and opportunity stage history.
4. **Portal instrumentation.** Search and filter events, sessions and dwell time (Phase 1 of the PRD).
5. **Ads connector.** Meta and Google spend feeding `marketingconnectorconfigs`.
6. **Production-scale data.** Staging volume answers "can we build it", not "what is the answer". Confirm whether a production snapshot can be profiled with the same scripts.
