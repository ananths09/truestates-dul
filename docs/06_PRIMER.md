# Primer

Background a new reader needs to follow this project.

## 1. The project in one paragraph
truestates wants a **Unified Data Layer (UDL)** that combines three things: CRM data (agencies, agents, leads, deals), customer-portal behaviour (truestates.ai) and in-house intelligence (price predictions, forecasts, market signals). Once combined, these feed one graph and one scoring/API layer, which serves analytics to agents, agencies, customers, developers and internal teams. The PRD is *Unified Data Layer PRD v2* (Google Doc). This repo currently holds the **feasibility work**: it checks the PRD against a local MongoDB staging dump.

## 2. How the platform's data is actually laid out (as found)
- **One MongoDB database** (`truestates_staging`, 263 collections) backs both the CRM ("TruX Connect", `connect.truestates.ai`) and the customer portal (`truestates.ai`). The PRD treats them as separate sources, but in the data they aren't.
- **People:**
  - `users` holds everyone. Agents, agency admins and owners, internal staff and portal customers are told apart by `roles[]` and `licenseKey`.
  - Agencies are `organizations`.
  - The CRM's customer records are `contacts` and `accounts`, Salesforce-style, including "person accounts".
- **Pipeline:** `leads` → `opportunities` (stage, amount, probability) → `salesorders` (the closed deal, with price and commission) → `icmtransactions` (incentive compensation lines per payee).
  - Agent activity is logged in `activities`, `tasks` and `appointments`.
  - Monthly targets live in `kpitargets`.
- **Inventory:**
  - `units` are listings, both resale and rental.
  - `projects` are developer projects (off-plan or primary), each with `masterDeveloper` pointing to `developers`.
  - Location is a tree in `locationnodes`: country → emirate → city → community → subcommunity.
- **Co-broking exchange:** buyer needs (`requirements`) are matched to `exchangelistings` by `dealmatches`. Splits are agreed in `cobrokeagreements`.
- **Portal behaviour:**
  - `unitevents`: view, favourite, share
  - `wishlists`
  - `suggestlogs`: search typeahead
  - `listingappearanceevents`: server-side impressions
- **Intelligence (cached outputs):**
  - `priceforecasts` and `areatrends`: monthly price per sqft by DLD area and bedroom count
  - `marketinsightsnapshots`: JSON payloads by `domain` × `scopeType` × `scopeId`, covering DLD transactions, tiles, forecasts, outlooks, segments, economy and population

## 3. Domain terms (UAE real estate)

| Term | Meaning |
|---|---|
| **DLD** | Dubai Land Department, the registry for property transactions. Its area names ("Marsa Dubai", "Al Barsha South Fourth") are official and often differ from marketing names ("Dubai Marina", "JVC") |
| **RERA** | Real Estate Regulatory Agency (part of DLD). Licenses brokers and agencies |
| **BRN** | Broker Registration Number, an individual agent's licence. Stored in `users.licenseNumber` |
| **ORN** | Office Registration Number, the agency's licence. Stored in `publicdirectoryentries.orn` and `organizations.rera.number` |
| **Permit / Trakheesi** | Advertising permit required to list a property in Dubai. It would be the best listing-level key, but it's rarely captured here |
| **Title deed / land registration no.** | Registry identifiers for a unit. They would join listings to DLD transactions |
| **Off-plan vs ready** | Sold before completion (primary market, from the developer) vs completed stock. DLD tags these `regType`: "Off-Plan Properties" / "Existing Properties" |
| **Primary / secondary / rental** | Developer sale / resale / lease. Used as `market` and `recordTypeId` on sales orders and opportunities |
| **Ejari** | Dubai's tenancy-contract registration |
| **Form B** | Seller–agent listing agreement in Dubai. Appears as `viewing.formBOnFile` |
| **Absorption** | The rate at which new supply sells. For example, units sold per quarter divided by units launched |
| **Co-broke** | Two agencies split a commission. One brings the buyer, the other holds the listing |

## 4. Data and architecture terms

| Term | Meaning here |
|---|---|
| **Identity resolution** | Deciding that records in different places refer to the same real agent, customer or unit |
| **Crosswalk** | A mapping table between two naming systems. The critical one here is DLD area ↔ `locationnodes` community |
| **CDC (change data capture)** | Streaming row or document changes out of the operational DB. For Mongo that means change streams or the Debezium MongoDB connector |
| **Soft delete** | The record stays but carries `deletedAt`. Excluded as "not live" (D-006) |
| **Declared vs populated edge** | A foreign key that exists in the model (`relationships.csv`) vs one that actually holds values in the data |
| **Polymorphic reference** | One field whose target collection depends on another field, e.g. `SalesOrder.opportunityId` (D-010) |
| **Structure / Substance** | The two feasibility axes (D-007): can it be captured and linked / is there enough real data |
| **Ground truth (mock)** | Latent variables the generator used, such as customer intent, agent skill and true fair value. Stored as `udl_truth_*` files in `data/mock_world/world/` (not in the DB, D-022) and used only to score methods |
| **TTL index** | A Mongo index that auto-deletes documents after a period. Here it purges search, impression and audit logs (D-018) |
| **Crosswalk confidence** | 0.95 exact, 0.6–0.85 project vote, 0.7 seed knowledge (`needs_review`) |
| **Point-in-time snapshot** | Data as it was on a given date, needed to train models without leaking the future. Mongo here holds current state only |

## 5. Mock world in one paragraph
`truestates_udl_mock` is a copy of staging plus a simulated market, Jan 2024 – Dec 2026, over 36 Dubai areas. Area prices are anchored on real DLD medians and follow latent trends, and 11 areas shift regime in October 2025. Customers have hidden intent, which drives their portal behaviour and enquiries. Agents have hidden skill, responsiveness and home communities, which drive lead conversion. Listings are priced against a hidden fair value. Won deals show up as DLD transactions or Ejari contracts. Because the truth is known, every analytics method can be scored before it meets real data.

## 6. Where to start reading
1. `00_HANDOFF.md`: current state and next steps
2. `04_FEASIBILITY.md`: the answer to "can the questions be answered"
3. `05_DATA_DICTIONARY.md`: which collection holds what
4. `notebooks/01_feasibility_replication.ipynb`: rerun everything

## R2 (CP-3)
Cloudflare R2 is S3-compatible object storage. It is where truestates keeps the raw DLD and government data (D-023). We read it with a read-only token, inventory the objects, sample a few files per dataset, and profile the columns before designing the UDL schema.

## DLD data on R2 (CP-4)
- **`dda/v1/<table>/`** holds data.dubai snapshots of the DLD tables, written by prod: transactions every 15 minutes, the others nightly. A `state.json` in each folder points to the latest snapshot.
- **The tables:**
  - **transactions:** sales, mortgages and gifts, one row per registration
  - **rent_contracts:** Ejari
  - **units:** registered properties
  - **buildings**
  - **projects**
  - **developers**
- **Local copy:** these are loaded into local Mongo **`truestates_r2`** as `dld_*`, each with `_id` set to the table's own id.
- **DLD location levels:** `area_id` / `area_name_en` is the land-registry district (e.g. "Al Thanyah Fifth"). `master_project_en` is the master community (e.g. "DMCC Master Community"), closer to how buyers name places.
- **The in-house forecasts** are keyed by DLD `area_id`.
