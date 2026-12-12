# Methods

How each finding was produced, so it can be checked and rerun. Script details are in `07_SCRIPTS.md`.

## M1. Schema profiling (`scripts/01_profile_schema.py`)
- **What it does:** for each of the 263 collections, reads up to 2,000 documents. That covers every collection fully except `listingappearanceevents` (4,264) and `notifications` (2,809). It then walks each document recursively.
- **Field paths:** nested objects become `a.b.c`, and array elements become `a[]`. Only the first 20 elements of each array are walked.
- **What it records per field:**
  - **Types:** the BSON types seen. `date_out_of_range` marks dates the decoder couldn't represent.
  - **Fill rate:** the share of scanned documents where the field is present **and** not empty (not null, `""`, `[]` or `{}`).
  - **Distinct values in the sample:** capped at 200, so 200 means "200 or more".
  - **Top values:** masked by D-004.
  - **Min/max:** for dates and numbers.
  - **Average array length.**
- **Limits:**
  - Fill rate on the two largest collections is estimated from the first 2,000 documents in natural order, not a random sample.
  - Distinct counts are capped.
  - The profile is structural. It says nothing about meaning.

## M2. Join coverage (`scripts/02_join_coverage.py`)
- **What it does:** computes ratios of the form "numerator / denominator" for the links the PRD relies on, grouped as hygiene, agent/customer/unit identity, CRM funnel, market and behaviour.
- **Denominators** are live records (D-006) unless the label says otherwise.
- **FK resolution:** a value counts only if it exists as an `_id` in the target collection, not merely if it's present.
- **Area-name matching** (intelligence ↔ `locationnodes`):
  - Lowercase each name and strip non-alphanumerics, then compare against node `name`, `slug` and every alias.
  - This is an exact match after normalising. No fuzzy matching yet, which is deliberate: it gives a lower bound for the crosswalk.
- **Test-data heuristic:** a regex that matches `test|qa|demo|dummy|sandbox|sample|asdf|xyz|abc` as whole words, or "Demo data" in a description.
  - It catches real organisation names such as "XYZ Broker Agency", so treat it as an indicator, not a filter.
- **Other ad-hoc checks** behind specific numbers in `04_FEASIBILITY.md`:
  - activity types
  - leads by month
  - concentration per org
  - size and date span of the DLD transaction rows
  - public-outlook slug alignment
  - polymorphic `SalesOrder.opportunityId`

  These are all mongosh aggregations, reproduced in the notebook `notebooks/01_feasibility_replication.ipynb`, section 4.

## M3. Data dictionary generation (`scripts/03_build_data_dictionary.py`)
- Builds `docs/data_dictionary/ALL_COLLECTIONS.md` from the M1 profile, grouped by PRD domain.
- Fields deeper than 3 levels are omitted.
- Enum values are shown only for categorical, non-PII fields with 8 or fewer distinct values (D-004).
- The curated dictionary (`05_DATA_DICTIONARY.md`) is written by hand and maps collections to PRD entities.

## M4. Declared vs. populated relationships (`scripts/04_declared_vs_populated.py`)
- **Input:** the 906 edges in `relationships.csv`.
- **Model → collection mapping:**
  - Mongoose default pluralisation: lowercase, then `y → ies` after a consonant, `s/x/ch/sh → +es`, otherwise `+s`.
  - Override: `Location → locationnodes`.
  - Models that still don't map are listed rather than guessed.
- **For each edge:**
  - The source documents where the path holds at least one value (walking through arrays).
  - Of those, how many have at least one value that exists in the target collection's `_id` set.
  - Strings of 24 hex characters are treated as ObjectIds.
- **Status labels:** `ok`, `declared, never populated`, `populated, some dangling`, `source collection empty`, plus the unmapped cases.
- **Limit:** polymorphic edges are evaluated against the single declared target, so `SalesOrder.opportunityId` shows 11%. D-010 corrects it.

## M5. Feasibility rating (`docs/04_FEASIBILITY.md`)
- Each PRD item is broken into the data it needs, the collection and field that would supply it, and the coverage measured by M1–M4.
- It then gets a **Structure** and a **Substance** rating (D-007).
- **Substance thresholds** are judgement calls:
  - Anything that needs a trained model with fewer than ~100 labels → ❌.
  - Anything that needs a time series shorter than ~4 quarters → ❌ for forecasting, 🟡 for description.
  - Anything that relies on fewer than ~5 active organisations → 🟡 at best for benchmarking.

## M6. Area crosswalk v0 (`scripts/10_build_area_crosswalk.py`, D-016)
- **Source universe:**
  - DLD area names from transaction and comparables rows, `priceforecasts`, `areatrends`
  - intelligence area slugs (tiles, trends, forecast, comparables)
  - public-outlook slugs
- **Targets:** `locationnodes` at community or subcommunity level.
- **Cascade:**
  1. **Exact:** normalised name, slug or alias. Ties go to the community over the subcommunity, then to the node with the most listings. Duplicates are recorded under `alternatives`.
  2. **Project vote:** DLD rows whose `project` matches a `projects.name` vote for that project's `locationId`. The winner needs at least 3 votes and at least a 50% share. Confidence = min(0.85, 0.5 + 0.35·share·min(1, n/20)).
  3. **Seed knowledge:** a 16-entry list. Confidence 0.7, always `needs_review`.
  4. **Slug inherits:** an intelligence slug equal to a mapped DLD name gets that mapping at 0.95 × its confidence.
- **Reported:** mapped share per source system, DLD transaction rows covered, and live listings that can reach an area.

## M7. Mock data generation (`mockgen/`, `docs/09_MOCK_DATA_PLAN.md`)
- Every step is idempotent: it deletes its own `_mock_step` output first.
- Each step has a deterministic RNG: seed = (SEED, weighted ord-sum of the step name).
- The world model's equations are in the module docstrings:
  - `world.py`: area price index, regime shift, heat
  - `s_listings.py`: days on market rise with overpricing and fall with heat
  - `s_portal.py`: enquiry probability
  - `s_crm.py`: the five funnel logits
- **Unique indexes in the real schema are respected:**
  - `users.email`
  - `kpitargets (org, user, period)`, skipping periods where a real target exists
  - `salesorders.opportunityId`
  - `icmtransactions (org, runId, lineKey)`
  - `opportunities (org, leadPersonKey)` partial
  - `wishlists.user`
- **Validation (`--step validate`):** referential integrity checks (8, all must reach 100%); DLD realised price per sqft vs the latent anchor (ratio around 1.00); then reruns M2 and M4 against the mock DB (D-019).

## M8. First-insight methods on mock data (`notebooks/02_mock_first_insights.ipynb`)
| § | Method | Validation against truth |
|---|---|---|
| 2 | Spend joined to leads through `customFields.campaignId`, falling back to `leadSource`. Deals through opportunity → lead | Win-rate ranking vs channel intent priors |
| 3 | Logistic regression (numpy GD, L2 = 1e-3) on observable features: source, portal account, behaviour before the lead (views, dwell, favourites, sessions via `unitevents.leadId`), agent-entered intent. Trained on leads before 2026-03, tested after | AUC vs arrival order (0.5) and vs the true-intent oracle |
| 4 | Listing ask per sqft ÷ DLD median per sqft for "Existing Properties" in the same crosswalked area in the previous quarter | Pearson correlation with true overpricing. Days on market by band |
| 5 | The agent's prior won deals in the same community, measured at lead time (no look-ahead) | Win rate by latent community fit |
| 6 | Per DLD area: OLS slope of monthly log median price/sqm, before vs after 2025-10. Flag when the drop exceeds 0.08/yr | Precision and recall vs `regimeShift` |
| 7 | Open pipeline: amount × stage probability × commission %, vs KPI targets | Runs on mock records only. Real outliers shown separately |

## M9. R2 sampling and profiling (`scripts/20_r2_inventory.py`, D-023)
- **Access:** read-only. Only ListBuckets, ListObjectsV2 and GetObject are called, with ranged GETs for text files (default first 16 MB). Parquet is read through its footer and selected row groups. Credentials come from `.env` and are scrubbed from every message.
- **Datasets:** object keys are grouped by pattern. Partition values (`k=v`), dates, UUIDs and numbers become placeholders, so daily or monthly drops of one feed become a single dataset.
- **Sample:** the earliest, middle and latest file per dataset, by last-modified (up to 20k rows each). Comparing them exposes schema drift.
- **Profile:** CSV text is coerced to numbers and dates (day-first detected). Each column gets: type, null %, distinct count in the sample, range, top values (only when the column isn't PII-suspect and has ≤ 30 values), and candidate UDL hub keys matched by column-name patterns (location, project, developer, unit, ORN, BRN, time, transaction, price).

## M10. Schema conformance of the mock DB (`mockgen/s_finalize.py`, D-022)
- **Allowed fields per collection:** the fields present anywhere in that staging collection (`$objectToArray`), plus the top-level roots of edges `relationships.csv` declares for that model, plus `_id`.
- **Finalize:** any other top-level field on mock docs is exported to a sidecar and then unset.
- **Asserts:**
  - mock DB collection set == staging collection set
  - no mock doc (checked on up to 5k per collection) carries a non-allowed field

## M11. DLD crosswalks v1 (`scripts/11_build_dld_crosswalks.py`, D-029)
- **Normalisation:**
  - lower case; `&` → "and"; ordinals → digits ("Fourth" → 4)
  - place names also: bracket text, "community" / "phase 1" and a leading "dubai" are stripped
  - developer names: legal words (LLC, PJSC, FZE, "real estate development", properties, realty …) are stripped to a core name
- **X3 developer, pass 1 (by name):**
  - an exact core name → 0.95
  - a brand family, where the DLD core starts with the app core → 0.80
  - fuzzy token-sort ≥ 92 → 0.80
- **X2 project:**
  - English DLD names per `project_number` come from transactions, otherwise from units/buildings by `project_id`.
  - Names are compared with rapidfuzz token-sort over variants: full; the part before " by "; brand prefix removed; phase and bracket text removed.
  - Base score: name ≥ 95 → 0.75; ≥ 88 → 0.60; ≥ 80 → 0.45. A unique exact full name → 0.80.
  - Bonuses: +0.15 same place (DLD area of the app project from `localityForStats` / v0 / name, or the master project → the same node); +0.10 developer agrees (X3); +0.05 unit count within 2×; +0.05 handover year within 1.
  - Penalty: −0.10 with no place or developer support, unless the name is a unique exact match.
  - Outcome: ≥ 0.80 → matched; it skips review if ≥ 0.85 and the margin over the runner-up is ≥ 0.10. If one DLD project is claimed by several app projects, only the best stays matched.
  - Run twice: pass 2 uses X3 links learned from the pass-1 matches.
- **X3 pass 2:** the registered developer of matched projects votes for its entity (not the master developer, e.g. Nakheel for JVC). A single vote alone gives 0.55 and is sent to review.
- **X1 location:**
  - Matching order:
    1. a reviewer decision
    2. an exact name, slug or alias match to a community node (0.95)
    3. a spelling-tolerant match (ratio ≥ 90, identical digits; 0.80)
    4. project votes: app `localityForStats` + X2 pairs; ≥ 3 votes and ≥ 50% share
    5. the v0 mapping
    6. a weak vote
  - When an exact match and decisive votes (≥ 70%, ≥ 3) disagree, the vote winner is recorded as a **twin node** and sent to review.
  - Resolution rule (`udl/crosswalk.py`): use the master-project mapping if its confidence is ≥ 0.75, else the area mapping. Twin groups resolve to the node the app's projects are tagged to.
- **Coverage metric:** the share of 2025+ DLD sales rows that resolve (`data/profile/crosswalks_v1.json`).

## M12. Re-anchoring the mock on real DLD (`mockgen/dld_real.py`, D-029)
- **Area anchor:** the volume-weighted median of per-(area, master project) median AED/sqm for real sales, Mar–Sep 2026, by canonical place. It is used if there are ≥ 30 sales; otherwise the real listing median, then synthetic.
- **Area choice:** by real 2025+ volume, then listing counts; one node per place.
- **Projects:** app projects with an accepted X2 match take the real number, name, developer and dates. Resale stock is up to 6–14 real FINISHED projects of the same place completed before 2024, most traded first.
- **Units:** a seeded sample without replacement from real residential units of the project (apartments from `dld_units` with parseable rooms and 20–1,500 sqm; villas from `dld_buildings` with 80–3,000 sqm built-up). A synthetic mix is used only where none are registered.
- **Registry:**
  - each org gets a real office with ≥ 8 brokers
  - mock agents take unused real BRNs of that office; `registry_stale_orn` (5%) or a full office means one from another office
  - competitor brokers are the real brokers of 120 real competitor offices

## M13. Deal ↔ registration matching (`scripts/12_match_deals_to_dld.py`, D-030)
- **Deal features** (observable only):
  - kind from `market`
  - date: `salesOrderDate`, or `leaseStartDate` for rentals
  - price: `totalPrice`/`price`, ×12 for monthly rent
  - place: the listing's `locationId`, or the project's, → X1 canonical node
  - DLD project: the app project → X2
  - size: the listing's `areas.totalArea`, or `unitDetails.size` → sqm
  - bedrooms: listing counts, or the deal / `unitDetails`
- **Registration features:**
  - DLD sales: `instance_date`, `actual_worth`, `procedure_area`, `rooms_en`, `project_number`, X1 place from `area_id` + `master_project_en`
  - Ejari: `contract_start_date`, `annual_amount`, `actual_area`; bedrooms parsed from `ejari_property_sub_type_en`
- **Candidates:** same kind and (same place or same DLD project), date gap −10…+60 days, price within 5%.
- **Score** (0–1):
  - 0.40 price: linear to 0 at a 5% difference
  - 0.20 date: 1 for 0–14 days after, decaying to 0 at +60 or −10
  - 0.20 size: linear to 0 at a 10% difference; 0.5 if unknown
  - 0.10 bedrooms: equal 1 / unknown 0.5 / different 0
  - 0.10 location: same DLD project 1, otherwise 0.6
- **Assignment:** greedy one-to-one by score. Accepted at ≥ 0.75 with a margin of ≥ 0.05 over the deal's runner-up; otherwise `ambiguous`.
- **Evaluation:** against `udl_truth_deals` (the truth link `unit_ref` is dropped before matching). Scenarios:
  - `real_density` adds real `truestates_r2` registrations of the same places and dates
  - `real_messy` also applies 2025+ real fill rates to the mock registrations (Ejari project 24%, master project 37%, size 80%; sales bedrooms 87% …) and CRM noise (30% of prices rounded or off by about 1%, date ±7 days, size missing 40%, bedrooms missing 20%)

## M13 addendum: lookalike groups (D-030 amendment)
- A deal's **group** is every candidate scoring within 0.05 of its best.
- Status: `unique` (group size 1, best ≥ 0.75), `group` (size > 1, best ≥ 0.75), `weak` (best < 0.75).
- A `unique` registration already taken by a stronger unique deal turns the later deal into `group`.
- **Lookalike test** (`--mode lookalike`, real DLD only): sampled real registrations become pseudo-deals with exact price, date, size, rooms and project, and are matched against all real registrations of Apr–Jun 2026 ± the date window. The measure is the share singled out vs the share in twin groups.

## M14. Hub builders (`scripts/13_build_hubs.py`, D-031)
- **Agency ORN cascade:**
  1. CRM `rera.number` present in `dld_offices` → 0.95
  2. majority registered office of its agents (≥ 2 agents in the register, ≥ 50% share) → 0.6 + 0.35 × share × min(1, n/5)
  3. CRM trade-licence number (≥ 5 digits) equal to exactly one office `license_number` → 0.7
  4. unresolved
- **Agent:** `licenseNumber` cast to an integer and looked up in `dld_brokers`. The registered office is compared with the agency's ORN; licence expiry is compared with 2026-12-11.
- **Project:** X2 match → `dld_projects_en` facts plus aggregates from `dld_transactions` (sales since 2025: count, last date, median `meter_sale_price`), `dld_rent_contracts` (count since 2025) and `dld_units` (registered units by `project_id`). Place comparison: the app's `locationId` rolled up to community and twin group (`udl/crosswalk.py` `attach_tree` / `place`) vs the X1 resolution of the DLD project. If the app node sits above community level (city or emirate), the row is flagged "app location too coarse, DLD fills it in".
- **Customer:** union-find over records `user:`, `lead:`, `contact:`, `account:` and `anon:`.
  - Strong edges: normalised email (lower case, valid shape); normalised phone (digits; 00 prefix dropped; a 10-digit local number starting with 0 → 971…); lead.userId, lead.convertedContact / convertedAccount, contact.userId / accountId, account.personContactId.
  - Weak edges (visitor ids): applied only when at most one of the clusters they touch has an email or phone.
  - Staff roles are excluded. A cluster made only of visitor ids is not a customer.
- **Scorecard (mock only):**
  - agency ORN vs `udl_truth_orgs.orn`
  - agent BRN vs `udl_truth_agents.brnTrue`
  - lead pairs vs `udl_truth_leads.personKey` (pairwise precision and recall)

## M15. Dubai location layer (`scripts/14_build_dubai_location_tree.py`, D-033)
- **Dubai box:** lat 24.60–25.45, lon 54.85–55.70. Pins outside it are ignored.
- **Consensus points:**
  - DLD area = median lat/lon of app projects X2-matched into the area, plus app projects whose `localityForStats` names the area (≥ 2 points)
  - otherwise the in-house point (ROI_data file; rows with "lat,lon" in one field are split)
  - otherwise the centroid of the X1-mapped app node
  - master community = median of the app projects matched into it (≥ 2)
  - project = the matched app project's pin (unless flagged far), otherwise master community, otherwise area
  - building = its project's point
  - each point records `coord_source` and `coord_precision`
- **In-house point check:** flagged suspect when ≥ 3 app projects define the consensus and the distance between the two points is > max(4 km, 3 × spread).
- **Distance check:**
  - distance from the app pin to the area consensus *computed without that project*
  - the limit is the area radius = max(5 km, 90th percentile of leave-one-out distances of the area's projects)
  - verdicts: `ok`; `far_strong_name_review` (name score ≥ 95 on an accepted match); `far_match_suspect` (weaker name, or a candidate); `unknown`; `no_coords`
- **Nearby candidates:**
  - for app projects without an accepted match: DLD projects in areas whose point is within 4 km
  - rapidfuzz token-set ≥ 85
  - the app name must have a distinctive (non-generic) word
  - numbers in both names must agree
- **Building match:**
  - DLD side: building entity = (project_number, `building_name_en`) from transactions; place via X1 from the area and master project
  - app side: building entity = normalised `buildingName` of Dubai listings (+ the `buildings` register); place = listings' communities; pin = median of listing pins
  - score: token-sort ≥ 80 and identical number sets; base 0.75 / 0.60 / 0.45 for name ≥ 95 / 88 / else; +0.15 same place; +0.10 within 3 km; −0.15 beyond 8 km
  - outcome: ≥ 0.80 → matched; otherwise candidate
- **Display names (`udl/text.plausible`):** ALL-CAPS registry names become Title Case and known acronyms are kept. Areas show "Official name (main master community)" when the two differ.
