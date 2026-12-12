# Decision log

Append-only. Each entry records the decision, why it was made, what it affects, and who made it.
Status is one of: **Active**, **Superseded by D-xxx**, or **Pending confirmation** (proposed by Claude, waiting on the user).

| ID | Date | Decision | Status |
|---|---|---|---|
| D-001 | 2026-12-09 | The staging dump is read-only: no writes to MongoDB | Active |
| D-002 | 2026-12-09 | Python virtualenv in the repo (`.venv`, Python 3.14) with dependencies pinned in `requirements.txt` | Active |
| D-003 | 2026-12-09 | Read Mongo with `datetime_conversion=DATETIME_AUTO` | Active |
| D-004 | 2026-12-09 | Handle PII by masking in profiles, keeping `data/` out of git, and putting no raw PII in docs | Active |
| D-005 | 2026-12-09 | "The questions" means every question in the PRD | Active (confirmed by the user 2026-12-09) |
| D-006 | 2026-12-09 | A "live" record is one where `deletedAt` is null | Active |
| D-007 | 2026-12-09 | Rate feasibility on two axes, Structure and Substance | Active |
| D-008 | 2026-12-09 | Documentation set and update cadence | Active |
| D-009 | 2026-12-09 | `relationships.csv` is the authoritative declared schema, checked against the data | Active |
| D-010 | 2026-12-09 | `SalesOrder.opportunityId` is polymorphic | Active |
| D-011 | 2026-12-09 | No git commits without the user's go-ahead | Active |
| D-012 | 2026-12-09 | Include all 41 orgs, demo and sandbox included | Active (user) |
| D-013 | 2026-12-09 | Mock data goes in a separate DB `truestates_udl_mock`, cloned from staging | Active |
| D-014 | 2026-12-09 | Naming for non-app data: `udl_ext_*`, `udl_*`, `udl_truth_*` (now local files, not collections: D-022) | Amended by D-022 |
| D-015 | 2026-12-09 | Mock docs are tagged `_mock: "v1"`, use a fixed seed, and have a SCALE knob | Amended by D-022 (tags stripped at finalize; manifest instead) |
| D-016 | 2026-12-09 | Area crosswalk v0 cascade: exact name, then project vote, then seed knowledge | Active (seed mappings need review) |
| D-017 | 2026-12-09 | A latent world model with stored ground truth drives the mock data | Active |
| D-018 | 2026-12-09 | TTL-purged collections must be captured by CDC before they expire | Active (finding) |
| D-019 | 2026-12-09 | Coverage scripts write outputs suffixed with the DB name when not run on staging | Active |
| D-020 | 2026-12-09 | Mock ad budgets are calibrated to the lead volume; the factor is stored | Active |
| D-021 | 2026-12-09 | Mock schema extensions: `durationMinutes`, `sessionId`, `dwellMs`, `soldAt`; permit in `creditCharge.permitNumber` | Amended by D-022 |
| D-022 | 2026-12-10 | Mock DB holds **only staging's collections and fields**. World/truth/simulated external feeds → local `data/mock_world/` | Active |
| D-023 | 2026-12-10 | DLD and government data come from **Cloudflare R2**: read-only token in git-ignored `.env`, sample and profile first, then the UDL schema | Active |
| D-024 | 2026-12-10 | Crosswalk `needs_review` rows go to a data scientist via `reference/area_crosswalk_v0_REVIEW.csv` | Active |
| D-025 | 2026-12-10 | R2 data is loaded into a **separate** local Mongo DB `truestates_r2` (not the mock DB) | Active |
| D-026 | 2026-12-10 | The DLD source of record is `dda/v1/*` (latest full snapshot via `state.json`), not `dubai/data/raw/*` | Active |
| D-027 | 2026-12-10 | DLD **brokers + offices** will be added to the `dda` feed (user). The loader picks them up as `dld_brokers` / `dld_offices` | ✅ Done 2026-12-11: both in R2 and `truestates_r2` |
| D-033 | 2026-12-12 | **Location layer for Dubai** (`scripts/14`): consensus coordinates, distance check on project matches, nearby candidates, building-name matching, one Dubai location tree with plausible names (`hub_location`) | Active |
| D-032 | 2026-12-12 | **Scope and priorities (user + data-science review):** DS approved the schema for **Dubai data only**; DS asked for a location-tree / similarity / lat-lon method for buildings, projects, developers; **no closed deals exist yet** in production; production data is being checked with the prod team; **campaign hub moves to last**; work proceeds on the mock and available data | Active |
| D-031 | 2026-12-11 | **Hub builders** (`scripts/13`): one master record per agency, agent, developer, project, customer; same code on staging and mock; output DBs `truestates_udl__staging` / `truestates_udl__mock`; ids only, no raw email/phone/broker names | Active |
| D-030 | 2026-12-11 | **X5 deal ↔ registration matcher** (`scripts/12`): place + DLD project + date + price + size + bedrooms, one-to-one; evaluated on the mock in 3 scenarios incl. real-DLD density | Active |
| D-029 | 2026-12-11 | **Crosswalks v1 (X1 location, X2 project, X3 developer) built against real DLD; mock re-anchored on real DLD entities** (real price levels, projects, units, ORNs, BRNs; activity still simulated). Mock registry copies carry no broker names | Active |
| D-028 | 2026-12-10 | Recommendation: snapshots of `dda/v1/transactions` are written only when the content changes, plus a retention policy | ✅ Tiered approach implemented by the data team (2026-12-10); clean-up of old objects after 00:55 IST 2026-12-11. Follow-up: sort rows before writing |

---

### D-001: The staging dump is read-only
- **Decision:** every script and notebook only reads from `mongodb://localhost:27017/truestates_staging`.
- **Why:** it's the user's local copy and may be the only one. Analysis has to be repeatable against an unchanged source.
- **Affects:** all scripts. Derived outputs go to `data/` (local files), never back into Mongo.

### D-002: Python virtualenv in the repo
- **Decision:** a `.venv` built from `/opt/miniconda3/bin/python` (3.14.7) with pymongo, pandas, jupyter, nbformat, nbconvert, ipykernel and tabulate. Versions are pinned in `requirements.txt`.
- **Why:** the system Python is 3.9 and has no pymongo or pandas. `uv` isn't installed. A venv keeps the project self-contained and reproducible.
- **Affects:** run everything with `.venv/bin/python`.

### D-003: Read Mongo with `datetime_conversion=DATETIME_AUTO`
- **Decision:** open every client with `MongoClient(uri, datetime_conversion="DATETIME_AUTO")`.
- **Why:** at least one document has a date in the year 222222, and the default decoder crashes on it (`InvalidBSON`). `DATETIME_AUTO` returns such values as `DatetimeMS`, and the profiler reports them as type `date_out_of_range`.
- **Affects:** all readers. Out-of-range dates are a data-quality finding (see `04_FEASIBILITY.md` H8).

### D-004: PII handling
- **Decision:**
  1. The profiler masks values of PII-like fields and any value that looks like an email or phone number.
  2. `data/` (raw profiles and CSVs) is git-ignored, because sample values can still contain names.
  3. Docs contain only counts, field names and enum values.
- **Why:** the dump holds personal data: names, phones, emails, Emirates ID, passport, IBAN, salaries and title-deed owners. The PRD also requires that customer-identifying data isn't exposed.
- **Affects:** `scripts/01`, `scripts/03`, `.gitignore`.

### D-005: Scope of "the questions" (pending confirmation)
- **Decision:** the user said "check if the qns can be answered". That's read as every question the PRD poses:
  - the 4 illustrative questions
  - the 7 intelligence scores
  - the 10 bird's-eye capabilities
  - the analytics for each stakeholder
  - the identity-resolution rules
  - the 6 open questions
- **Why:** no separate question list was given, and the PRD's questions are what the data layer must answer.
- **Action:** the user confirmed on 2026-12-09: "its the qns on the PRD".

### D-006: Definition of a "live" record
- **Decision:** a record is live when `deletedAt` is null or missing. Soft-deleted records are excluded from feasibility counts unless stated otherwise.
- **Why:** 71% of leads and 8% of units are soft-deleted. Counting them would overstate coverage.
- **Affects:** `scripts/02` and every downstream metric. Detecting test data (by regex) is reported but **not yet** used as a filter. It needs a proper org-level allow/deny list (see the open items in `01_STATUS.md`).

### D-007: Two-axis rating, Structure and Substance
- **Decision:** rate each PRD item twice:
  - **Structure:** is the data captured and linkable?
  - **Substance:** is there enough real data in the dump?
- **Why:** staging data is thin and test-heavy by nature. A single rating would mix up "we can build this" with "the answer is meaningful".
- **Affects:** `04_FEASIBILITY.md`.

### D-008: Documentation set and update cadence
- **Decision:** keep the documents in `docs/`, numbered: handoff, status, decisions, methods, feasibility, data dictionary, primer and scripts index. `notebooks/` holds replication notebooks.
  - Update **status** and **handoff** at every checkpoint.
  - Append to **decisions** whenever a choice is made.
  - Regenerate the **data dictionary** whenever the profile is rerun.
- **Why:** the user asked for continuous tracking and a handoff doc good enough to move the work to a new chat at any checkpoint.

### D-009: `relationships.csv` is the authoritative declared schema
- **Decision:** treat the user-supplied `relationships.csv` (906 edges, from/field/to/cardinality) as the declared FK map. `scripts/04` checks every edge against the data: populated? resolves to the target?
- **Why:** inferring links from ObjectId types misses polymorphic and string references. Declared edges show intent, such as `UnitEvent.leadId`, which tells us the app was designed to link behaviour to leads.
- **Affects:** `docs/data_dictionary/RELATIONSHIPS_COVERAGE.md`. The model → collection mapping uses Mongoose pluralisation, with the override `Location → locationnodes`.

### D-010: `SalesOrder.opportunityId` is polymorphic
- **Decision:** resolve `salesorders.opportunityId` against **`opportunities`** when `opportunitySource = "crm"`, and against **`offers`** when it is `"dealmatcher"` or missing.
- **Why:** `relationships.csv` declares the target as `Offer` only, but the data shows:
  - `crm`: 69 of 81 resolve to `opportunities` (12 dangling), 0 to `offers`
  - `dealmatcher`/none: 10 of 10 resolve to `offers`
- **Affects:** every join from lead to commission. Report the gap in `relationships.csv` to whoever owns the schema.

### D-011: No git commits without the user's go-ahead
- **Decision:** files are written to the working tree but not committed until the user agrees. The repo had no commits when the work began.
- **Why:** committing is visible to others and the user hasn't asked for it yet. Commits at checkpoints are recommended for tracking.

### D-012: Include all organisations
- **Decision:** every analysis and every mock generator covers all 41 `organizations`, demo and sandbox ones included (Andstone Realty and XYZ Broker Agency are demo orgs, confirmed by the user). Test orgs are tagged, not excluded.
- **Why:** the user's instruction. The goal is to explore what can be done, not to report production numbers.
- **Supersedes:** the org allow/deny-list item in `01_STATUS.md`.

### D-013: Separate mock database
- **Decision:** clone `truestates_staging` into `truestates_udl_mock` (mongodump → mongorestore with a namespace rename) and add mock data only there.
- **Why:** keeps D-001 (staging is read-only). The mock DB can be dropped and rebuilt at any time. Code can point at either DB through `MONGO_DB`.

### D-014: Naming for collections that aren't part of the app
- **Decision:**
  - `udl_ext_*` = external sources in their native shape (DLD, government, ad platforms)
  - `udl_*` = UDL reference and derived tables (crosswalks, portal sessions, opportunity stage events)
  - `udl_truth_*` = mock ground truth, never read by analytics
- **Why:** the origin of every table is obvious at a glance. None of these collide with app collections.

### D-015: Mock tagging, seed and scale
- **Decision:**
  - Every generated document carries `_mock: "v1"`.
  - The RNG seed is fixed (20261209).
  - One `SCALE` knob multiplies volumes.
  - Mock app documents use real field names from the profile.
- **Why:** removable in one query, and the same code runs on real data. Rebuilds reproduce **statistically**: values come from seeded RNGs, but fresh ObjectIds change iteration order, so counts can move by about 1% (seen at CP-2: 2,394 vs 2,404 deals).

### D-016: Area crosswalk v0 method
- **Decision:** map each DLD area name, and each intelligence slug, to a `locationnodes` community or subcommunity with this cascade:
  1. Exact match after normalising (name, slug, alias). Confidence 0.95.
  2. Project vote: DLD transactions whose project name matches `projects.name` vote for that project's `locationId`. Only community or subcommunity nodes count, and the winner needs at least 3 votes and at least a 50% share. Confidence 0.6–0.85.
  3. Seed knowledge: a short list of widely known DLD ↔ marketing equivalents (e.g. Marsa Dubai → Dubai Marina). Confidence 0.7, `needs_review = true`.
  4. Otherwise unmatched.
- **Why:** this crosswalk is the biggest blocker (H3). It's built only from evidence that exists, and every row records how it was matched. **Data science must review the seed-knowledge rows before any production use.**
- **Output:** `reference/area_crosswalk_v0.csv`. This is a real artefact (no PII) and is tracked in git.

### D-017: Latent world model with ground truth
- **Decision:** a hidden causal model drives the mock data: area trends and regime shifts, customer intent, agent skill and community fit, listing fair value, channel quality. It is stored in `udl_truth_*`.
- **Why:** without ground truth, mock analytics prove nothing. With it, every method (lead score, fairness, forecast, shift detection) can be validated. The obvious risk is circularity, and `09_MOCK_DATA_PLAN.md` §6 records it.

### D-018: TTL-purged collections must be captured before expiry (finding)
- **Finding:** the app schema has TTL indexes that delete analytics-relevant data:

  | Collection | Deleted after |
  |---|---|
  | `suggestlogs` | 90 days |
  | `productevents` | 180 days |
  | `listingappearanceevents` / `listingappearanceobservations` / `listingfairnesstelemetries` | via `expiresAt` |
  | `apirequestlogs` | 30 days |
  | `webhookevents` | 30 days |
  | `auditlogs` | 1 day |

  It came to light when 15k of the 17k mock `suggestlogs` vanished. That was MongoDB's TTL monitor running in the cloned DB.
- **Decision:** the UDL ingestion layer must stream these collections (change streams or CDC) into the warehouse **before** they expire. Mongo can't serve as the history store for behaviour.
- **Why:** this is part of why staging behaviour data is so thin, and it blocks any demand forecast or intent model that needs history.

### D-019: Coverage outputs suffixed by DB
- **Decision:** `scripts/02` and `04` write `…__<db>.json/.csv/.md` when `MONGO_DB` isn't `truestates_staging`.
- **Why:** the same scripts now run on staging and on the mock DB. The staging baseline must never be overwritten.

### D-020: Ad budget calibration
- **Decision:** the generator scales nominal org ad budgets by one global factor (0.112 at SCALE = 1) so platform leads come to about 30k. The factor is stored in `udl_truth_orgs.adBudgetCalibration`.
- **Why:** realistic budgets would produce about 270k leads. Simulating each journey at that volume is expensive and adds no insight. Ratios such as CPL, win rate and cost per deal are unaffected; absolute AED totals are not realistic.

### D-021: Mock schema extensions and conventions
- **Decision:** a few fields that the PRD needs but the app doesn't capture are added to mock documents:
  - `activities.durationMinutes` (time allocation)
  - `unitevents.sessionId`, `unitevents.dwellMs` (sessions and dwell time)
  - `units.soldAt` (days on market)
  - opportunity stage history in a separate collection, `udl_opportunity_stage_events`

  The listing permit goes in `creditCharge.permitNumber`, the only place staging stores one.
- **Why:** each extension stands for a product instrumentation request. They're listed in `08_UNIFICATION_MAP.md` §4 and `05_DATA_DICTIONARY.md`, so engineering can see exactly what to add.

### D-022: The mock DB mirrors staging exactly (2026-12-10, user instruction)
- **User instruction:** "do not keep anything unwantedly extra than the ones present on the db".
- **Decision:**
  - `truestates_udl_mock` ends every build with exactly staging's 263 collections.
  - Mock documents carry only top-level fields that staging has, or that `relationships.csv` declares for that model. Example: `unitevents.leadId` / `listingAgentId` / `listingOrganizationId` and `leads.sourceListing` are declared, so they stay.
- **How:**
  - During a run, `udl_*` collections go to a scratch DB (`truestates_udl_mock__world_scratch`) through a router in `mockgen/common.py`.
  - The new last step, `finalize`:
    1. exports the scratch DB to `data/mock_world/world/*.parquet`
    2. writes `data/mock_world/manifest.parquet` (collection, _id, step) for every mock doc
    3. saves stripped non-schema values to `data/mock_world/sidecar/<coll>.parquet`
    4. `$unset`s them, together with `_mock` / `_mock_step`
    5. drops the scratch DB
    6. asserts the result
- **What got stripped:**
  - `activities.durationMinutes` and `direction`, moved to the sidecar
  - `unitevents.dwellMs` and `sessionId`, moved to the sidecar
  - `units.soldAt`, replaced at source by the staging field `unpublishedAt` (with `isSold` / `publishStatus`)
- **Nested fields:** inside allowed objects, such as `leads.customFields.campaignId` and `units.creditCharge.permitNumber`, nested fields are kept. `customFields` is free-form by design, and staging stores permits there.
- **Consequences:**
  - Mock and real docs can only be told apart through the manifest (`mockgen/store.mock_ids`).
  - Once finalised, a build can't be partially re-run. Rebuild with `clone` + `all` (~2.5 min).
  - The rebuild reproduced every NB02 result.
- **Why:** the mock DB should look exactly like the real app DB, so that combining it with the real R2 data (D-023) shows the true picture. The answer key and simulated external feeds are still needed to score methods, so they live in files beside the DB, not in it.

### D-023: DLD and government data source is Cloudflare R2 (2026-12-10, user)
- **Fact (user):** DLD and other government data live on Cloudflare R2. The mock app data will be combined with the R2 data to give the full real picture.
- **Decision:**
  - Access uses a **read-only** R2 API token: Object Read only, scoped to the bucket(s).
  - The token goes in the git-ignored `.env` (template `.env.example`). It is never pasted in chat or committed.
  - `scripts/20_r2_inventory.py` only lists and gets: inventory, then a sample of the earliest, middle and latest file per dataset, then a column profile, written to `docs/data_dictionary/R2_*.md`.
  - The **UDL schema is designed next, from that sample** ("lets create a schema first").
  - The mock world will then be **re-anchored on real R2 entities** (areas, projects, buildings, units, offices/brokers), so that mock listings and deals join to real DLD records. The simulated DLD feed in `data/mock_world/world/udl_ext_dld_*` is a placeholder until then.
- **Why:**
  - A read-only, scoped token limits the blast radius.
  - Sampling before design avoids building the schema on guessed column names.

### D-024: Crosswalk review by data science (2026-12-10, user)
- **Decision:**
  - The 18 mapped-but-unconfirmed rows go to a data scientist as `reference/area_crosswalk_v0_REVIEW.csv`, sorted by DLD volume, with decision columns. Instructions are in `reference/README_crosswalk_review.md`.
  - Approved decisions are folded into the builder's seed list, so the crosswalk stays reproducible.
  - The 103 unmatched keys wait for crosswalk v1, built after the R2 sample.
- **Why:** these rows decide which DLD prices attach to which communities. That is judgement, not string matching.

### D-025: R2 data goes into a separate Mongo DB `truestates_r2` (2026-12-10, user: "see if it can be put in the mongo for better access")
- **Decision:**
  - `scripts/21_r2_to_mongo.py` loads R2 into `truestates_r2` on the local Mongo:
    - the six DLD tables as `dld_*`, with `_id` = natural key and indexes on the join keys
    - prod in-house analytics outputs, plus Abu Dhabi, Ajman and RAK data, one collection per file, named from the key path
    - a `_load_log`
  - Docs keep the source column names. Null fields are omitted.
  - Each collection loads into `<name>__loading` and is renamed into place.
- **Why separate:**
  - D-022 keeps the mock DB identical to staging.
  - `truestates_r2` is real external data, the "landing" layer of `08_UNIFICATION_MAP.md` §3.
  - All three DBs sit on the same server, so they can be queried side by side, including cross-DB `$lookup` within one server.
- **Cost:** a few GB on local disk. R2 is read only.

### D-026: DLD source of record = `dda/v1/*` (2026-12-10)
- **Fact:** `dda/v1/<table>/` holds data.dubai snapshots written only by prod (transactions every 15 min, the rest nightly). `state.json` points to the latest snapshot. `dubai/data/raw/*` holds older manual exports of the same tables (same columns).
- **Decision:** load and model from the latest `dda/v1` snapshot. Don't load `dubai/data/raw` or `dubai/Dubai` duplicates, except the `.xlsx` classification and scorecards.
- **Why:**
  - `dda/v1` is the freshest copy and is what prod and the forecast pipeline read.
  - One source of record avoids double counting.

### D-027: DLD brokers and offices join the dda feed (2026-12-10, user)
- **Decision:** the data team adds DLD `brokers` (BRN, ORN, licence dates) and `offices` (ORN, licence) to `dda/v1/` in the same snapshot + `state.json` format.
- **Loader:** `scripts/21_r2_to_mongo.py` is ready for them:
  - known keys: `broker_number`, `real_estate_number`
  - each key is checked for uniqueness at load, with ObjectIds as the fallback
  - any other new `dda/v1/<table>` loads as `dld_<table>`
  - re-run `20_r2_inventory.py` first so the inventory sees them
- **Why:** this unblocks crosswalk X6 (agents → BRN, agencies → ORN) and the market-share and broker-performance questions.
- **Landed (2026-12-10 18:58 UTC):**
  - `dda/v1/brokers`: 8,112 rows. `broker_number` (BRN) is unique, so it is `_id`. Every broker's `real_estate_number` (ORN) is in offices (100%). 121 licences are already expired.
  - `dda/v1/offices`: 4,933 rows but only 2,561 ORNs (1–4 rows per office: one per licence/activity), so it is loaded with ObjectIds. **There is no office name column.**
  - Loaded with `21_r2_to_mongo.py --only dld --tables brokers,offices`. The loader now also checks known tables' `state.json` directly, so a stale inventory doesn't hide them.
- **First X6 measurement on staging:** effectively **0%**:
  - BRN 0/34 users and 0/28 directory entries
  - ORN 0/33 organisations
  - names 0/203 users and 0/78 directory agents
  - Staging "ORN" values (`organizations.rera.number`, directory `orn`) are 6–7 digits, while real DLD ORNs are at most 5 digits (max 52,024). They look like trade-licence numbers; 3/33 equal an office `license_number`.
  - **Conclusion:** staging holds test values. The real X6 rate needs production data. The registry side is clean and ready.

### D-028: Transaction snapshot storage, recommendation (2026-12-10)
- **Measured:**
  - `dda/v1/transactions` holds 3,264 full snapshots (~61 MB each, 198.9 GB) from 2026-11-01 to 2026-12-10, one every ~16 min, growing ~4.9 GB/day.
  - On 2026-12-08, the 80 snapshots had **4 distinct contents** (by ETag). Over the last 14 days there were ~4 distinct contents a day. So **~95% of snapshots are byte-identical copies**.
  - The DLD source itself changes a few times a day: `max_date` lags about 2 days.
- **Proposal:**
  1. **Write on change only:** hash the new snapshot (or compare row count + max `load_timestamp`) and skip the upload when it is unchanged. Keep polling every 15 min for freshness.
  2. **Retention:** keep the latest snapshot, every distinct snapshot from the last 7 days, the last snapshot of each day for 90 days, and the last of each month beyond that.
  3. **One-off clean-up:** apply rule 2 to the existing objects. It needs a delete-capable key, so the data team runs it after a dry-run list. Not done here, because our token is used read-only.
  4. **Optional, later:** a monthly-partitioned history (`year=/month=`) so readers fetch only changed months instead of 61 MB.
- **Outcome (2026-12-11):**
  - The data team implemented a tiered approach. `state.json` now carries `changed_at` and a `history` list.
  - Clean-up of the existing objects runs after 00:55 IST on 2026-12-11.
- **Follow-up finding (2026-12-11):**
  - The "distinct" ETags within a day are mostly **the same data in a different row order**. On 2026-12-10, three snapshots with different ETags, two sizes and the same `state.rows` had identical schemas, identical transaction ids (1,830,996) and **zero changed values**. Only the row order differed.
  - So a byte or ETag hash still sees a "change" whenever the API returns rows in another order.
  - **Fix:** sort by `transaction_id` (or `contract_id` …) before writing, or fingerprint the sorted key + `load_timestamp`. That would cut the ~10 writes a day down to the real DLD updates.
  - **Update, 19:45 UTC:** the new logic already skips unchanged polls. At 19:08, 19:24 and 19:40 only `state.json` was refreshed (`last_success` moves, `changed_at` stays at 18:52) and no new parquet was written. So the live check is not fooled by row order, and this fix is now low priority.
  - **Clean-up status:** not yet run at 01:15 or 02:00 IST (3,310 objects, 201.7 GB; 2 new snapshots between 19:40 and 20:13 UTC). Re-check, then re-run script 20 once it is done.
- **Why:**
  - Unbounded growth: ~1.8 TB a year at today's rate.
  - Listing and reading thousands of identical files.
  - The money cost is small at R2 list prices (about USD 0.015/GB-month, so ~USD 3/month now and ~USD 27/month after a year, before discounts), so this is about hygiene and growth more than cost.

### D-029: Crosswalks v1 and mock re-anchored on real DLD (2026-12-11, user: "go ahead")
- **Crosswalks** (`scripts/11_build_dld_crosswalks.py`, tracked CSVs in `reference/`, method M11):
  - **X1 location:** DLD `area_id` + `master_project_en` → app community.
    - **90.6%** of 2025+ DLD sales rows resolve to a node, **75.4%** with confidence ≥ 0.75.
    - Before (v0): 11.6% of DLD area names and 26.5% of master-project names matched exactly.
  - **X2 project:** 404 Dubai app projects → `dld_projects`.
    - **272 matched** (248 without review), 43 candidates, 89 unmatched.
    - A random sample of 30 matched pairs: all plausible; 1 uncertain, and that one is already flagged.
    - Before: 0.2% matched by exact name.
  - **X3 developer:** 62 of 74 app developers linked to 245 DLD legal entities (one brand → many SPVs).
    - The 12 unmatched are mostly not developers (brokers, managers, TruEstates itself).
  - **Review loop:** data-science review via `*_v1_REVIEW.csv`. Decisions are re-applied and kept on every rebuild.
- **Findings:**
  - `dld_projects` carries **Arabic names only** in the dda feed. English names come from transactions, units and buildings, which covers 96% of projects.
  - The app's location tree has **twin nodes** (a DLD-named node next to a marketing node for one place). Projects are tagged to either one.
  - 7 twin groups are recorded in X1 (`twin_node_id`) for review and for the tree dedupe.
  - Some twins look like app tagging errors rather than duplicates (Arjan ↔ Al Barsha, Silicon Oasis ↔ International City).
- **Mock re-anchoring** (`mockgen/dld_real.py`, `world.py`, `s_dld.py`, `s_agents.py`):
  - **Real:**
    - 35 of 36 area price anchors are the median real DLD AED/sqm for Mar–Sep 2026
    - DLD area ids, names and master projects
    - 357 of 487 mock DLD projects are real (app-matched or real finished resale stock), with real numbers, names and dates
    - 89k of 124k units are sampled from the real `dld_units` / `dld_buildings`
    - org ORNs come from real offices
    - mock agents' BRNs come from real brokers of that office
  - **Still simulated:** every transaction, rent contract, price path, listing, lead, deal and performance figure. This keeps a known ground truth for validating methods.
    - This amends schema §7, which had planned to drop the simulated DLD feed. Real market analytics read `truestates_r2` directly.
- **Guard rails:**
  - The mock's broker registry copy (`udl_ext_dld_brokers`) holds **no names**; real names stay in `truestates_r2`.
  - Mock agent performance is fabricated and must **never** be presented as the performance of the real broker behind a BRN.
  - The world store stays local and git-ignored.
  - Staging docs are not modified: real orgs and users keep their staging (test) ORN and BRN values.
- **Validation:**
  - 99.7% of mock DLD rows resolve back to an app place through X1, and 97.9% of those land in the place that generated them. The misses are real app-vs-DLD project location conflicts.
  - Notebook 02 now resolves DLD rows with `udl/crosswalk.py`, as production would.
  - Its §8 recovers each agency's ORN from its agents' real BRNs: correct for all 37 orgs where it could be inferred.

### D-030: Deal ↔ DLD registration matching (X5) (2026-12-11, user: "proceed next")
- **What:** `scripts/12_match_deals_to_dld.py` links each closed deal (`salesorders`) to its official registration:
  - a secondary sale → a DLD sale of an existing property
  - a primary sale → an off-plan sale
  - a rental → an Ejari contract
- **How:**
  - DLD rows have no unit id and no names, so matching uses: place (X1), DLD project (X2), date (registration 10 days before to 60 after), price (within 5%), size and bedrooms.
  - A registration can belong to one deal only.
  - A match is accepted at score ≥ 0.75 with a lead of ≥ 0.05 over the runner-up (method M13).
- **Results on the mock** (2,406 deals with a known answer):

  | Scenario | Precision | Recall | Rentals P / R |
  |---|---:|---:|---:|
  | As generated (mock registrations only) | 99.9% | 96.4% | 100 / 98.2% |
  | + every real DLD registration of the same kind, place and dates (988k rows) | 99.7% | 92.7% | 99.8 / 88.0% |
  | + real field gaps on registrations and CRM-style noise on deals | 93.0% | 62.1% | 80.9 / 40.2% |

  - Threshold tuning does not help in the messy case. The right registration is the top candidate only ~74% of the time (rentals ~50%), so it is an information limit.
  - One noise type at a time: the DLD-side gaps (Ejari often lacks project and size) hurt most. On the CRM side, missing size costs −9 points of recall, inexact price −5, date off by up to 7 days −3, missing bedrooms ~0.
- **Real staging deals:**
  - 91 deals; 51 have enough to search; 60,677 real registrations searched
  - 3 matched, 14 ambiguous
  - The 3 are unverifiable and probably coincidences (staging deals are test data, e.g. a round AED 1,000,000 price)
- **Recommendation (open item C1):** capture the DLD transaction number / title-deed number (the fields already exist in `regulatoryReferences` and are empty) and the Ejari number at deal close.
- **Bug found and fixed on the way:** mock DLD transaction ids from the `dld` step and the `crm` step had the same format and collided (introduced in CP-5). The `crm` step now uses `D…`, and validate checks that ids are unique.

### D-030 amendment: lookalike registrations (2026-12-11, user question)
- **The user's point:** in one building many units share project, size, price and date (A201, A301, A401 …). Only the unit number differs, and **DLD's published sale and Ejari records carry no unit number at all**. Such registrations cannot be told apart from open data.
- **Measured on real DLD data** (Apr–Jun 2026; 1,500 real registrations per type, each treated as a deal with *perfect* information):

  | Type | Can be singled out | Have indistinguishable twins | Typical twins | True record inside the twin group |
  |---|---:|---:|---:|---:|
  | Off-plan sale | 55.0% | 45.0% | 4 | 99.5% |
  | Resale | 83.2% | 16.8% | 3 | 100% |
  | Rental (Ejari) | 73.8% | 26.2% | 2 | 100% |
- **How the matcher handles it now:** it never picks arbitrarily among twins. Each deal gets one status:
  - `unique`: one registration clearly fits best
  - `group`: several fit equally well (within 0.05 score), so the group is reported and no pick is made
  - `weak`: the best fit scores below 0.75
  - (absent): no candidate
- **What a group still tells you:** the deal was registered, with that price, date and project. **What it cannot tell you:** which exact unit. Exact identity needs the DLD transaction number captured at deal close (open item C1).
- **Mock caveat:** the mock under-produces twins (2.7% of deals end in a group vs 17–45% in real data), because mock prices vary per unit, while real off-plan launches sell identical units at identical prices. This is open item D5.
- **Mock results with the new statuses** (rebuilt mock, 2,508 deals); "confirmed" = the right registration is the unique match or inside the reported group:

  | Scenario | Unique: precision / recall | Confirmed |
  |---|---:|---:|
  | Mock registrations only | 99.9% / 96.6% | 99.2% |
  | + real DLD registrations as decoys | 99.9% / 92.5% | 99.2% |
  | + real field gaps and CRM noise | 92.9% / 60.7% | 81.0% |

### D-031: Hub builders (2026-12-11, user: "proceed with next step")
- **What:** `scripts/13_build_hubs.py --app staging|mock` writes one master record per real-world thing to a separate DB per source (`truestates_udl__staging`, `truestates_udl__mock`). The app DBs are never written to.
- **Hubs:**
  - `hub_agency`: ORN from the CRM if it is in the DLD office register, else inferred from where its agents are registered (≥ 2 agents, ≥ 50%), else trade licence → office licence number (6-digit numbers only; confidence 0.7)
  - `hub_agent`: CRM licence number checked against the DLD broker register; registered office; licence expiry. Flags: `no_brn`, `brn_not_in_dld_register`, `registered_at_other_office`, `licence_expired`, `ok`
  - `hub_developer`: the DLD legal companies behind each brand (X3) and their DLD activity
  - `hub_project`: DLD project (X2), status, completion, registered units, DLD sales, median price/sqm and Ejari count since 2025, and whether the app's location agrees with DLD's
  - `hub_customer`: one person across users, leads, contacts and person accounts, joined by email, phone, user id and explicit links; ids only
- **Customer rule:** anonymous visitor ids are weak evidence (shared browsers and family devices). One may join records only if it does not merge two people who each have their own email or phone. Without this rule, 4.5% of the links made on the mock were wrong; with it, 0.2%.
- **Scorecard on the mock** (answer key used only for grading): agencies 31 of 41 resolved, all 31 correct; agents 216 of 216 links correct; customer pair-links 99.8% correct with 100% found.
- **On staging (real app data):**
  - agents: 0 of 79 match the DLD broker register (47 have no licence number, 32 have test values)
  - agencies: 3 of 41 resolved via a 6-digit trade licence, to review
  - customers: 755 records → 260 people (92 with more than one record)
  - projects: 272 of 453 linked to DLD. Location: 109 agree with DLD, 32 disagree, and for 102 the app has only "Dubai" while DLD supplies the community
- **Mock fix:** an org whose staging trade licence equals a real office's licence number now gets that office in the mock. The BRN picker falls back to other offices when an office has no free brokers.

### D-032: Scope and priorities after the data-science review (2026-12-12, user)
- **Scope:** Dubai only. The data-science team approved `docs/10_UDL_SCHEMA.md` for Dubai data and nothing else (Abu Dhabi, Ajman and RAK are out for now).
- **Method request from data science:** match buildings, projects and developers with a location tree that has plausible names, plus similarity matching and lat/lon. This is answered by D-033.
- **No closed deals yet** in production, so deal ↔ registration matching (D-030) stays a tested method until deals exist.
- **Production data:** the user is checking with the prod team. Meanwhile, work proceeds on the mock and on available data.
- **Order:**
  1. location layer (this)
  2. stakeholder notebooks
  3. automatic refresh
  4. mock realism fixes
  5. serving prototype
  6. unit matching
  7. campaign hub (last)

### D-033: Dubai location layer: coordinates, distance checks, buildings, tree (2026-12-12)
- **Script:** `scripts/14_build_dubai_location_tree.py`. Method M15.
- **Coordinates found:**
  - app projects: 441 with a pin, 399 inside Dubai
  - app listings: 853 Dubai pins
  - an in-house file on R2 with one point for 77 DLD areas
  - the app tree: 73 node centroids
  - DLD itself has none
- **Both coordinate sources contain errors.**
  - The in-house file puts "Madinat Dubai Almelaheyah" (Dubai Maritime City) about 22 km away, at Dubai Marina. 6 of the 25 points that can be compared look wrong.
  - Some app pins are wrong too, e.g. "Bayline" sits in the sea west of Jebel Ali.
  - So coordinates are used as a **cross-check and a candidate generator**, never as the sole evidence.
- **Consensus point:**
  - each DLD area / master community sits at the median position of the app projects matched into it; a median is robust to single bad pins
  - fallbacks: the in-house point, then the app node centroid
  - 96 of 259 DLD areas get a point, and those areas hold **88.8% of DLD sales since 2025**
- **Distance check on the 272 project matches** (leave-one-out, so a project cannot confirm itself; per-area radius = 90th percentile of normal distances, minimum 5 km):
  - **239 consistent** (median 0.8 km)
  - 18 "names agree but far": either the app pin is wrong or it is a different project with the same name; these go to review
  - 15 cannot be checked (no pin or no area point)
- **Weaker name candidates** (43): distance supports 19 and contradicts 22.
- **New candidates for unmatched app projects:** 56, found by similar names in DLD areas within 4 km. Names made only of generic words ("The Residences") are skipped.
  - Example: the app projects "Anya", "Sun", "May", "Bliss", "Ruba", "Caya" and "Elie Saab" are DLD's "Arabian Ranches III - …" phases, which the name-only matching missed.
- **Developers:** 50 of the 62 linked app developers are backed by at least one location-confirmed project.
- **Buildings:**
  - 538 Dubai app building names (from 845 listings, plus the app `buildings` register) compared with 5,133 DLD building names (from DLD transactions, per project)
  - names must carry identical numbers ("Tower 2" ≠ "Tower 3")
  - **191 matched, covering 313 listings**; 111 candidates for review; 236 unmatched
  - each match also gives the listing its DLD project, which only 9 listings had before
- **Dubai location tree (`hub_location`, in both hub DBs, and `data/udl/dubai_location_tree.parquet`):**
  - levels: 1 emirate → 259 DLD areas → 171 master communities → 3,505 projects → 5,126 buildings
  - **display names:** the app name where linked, otherwise a readable form of the DLD name, e.g. "Al Barsha South Fourth (Jumeirah Village Circle)", "Marsa Dubai (Dubai Marina)", "Burj Khalifa" → "Downtown Dubai"
  - coordinates on 3,195 projects and 4,867 buildings, each labelled with its source and precision
