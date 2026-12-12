# Status

**Phase:** UDL schema v0.1 drafted from real R2 + app data; next is building the crosswalks (X1–X5) and re-anchoring the mock on real DLD entities.
**Last checkpoint:** CP-4 (2026-12-10): R2 connected (read-only), inventoried, sampled, loaded into local Mongo `truestates_r2`; `docs/10_UDL_SCHEMA.md` v0.1.

## Checkpoint log

| CP | Date | What was done | Key outputs |
|---|---|---|---|
| CP-0 | 2026-12-09 | Read the PRD (Google Doc, through the Drive connector). The repo was empty | Summary of the PRD in the chat |
| CP-1 | 2026-12-09 | Env setup. Profiled 263 collections. Join coverage. `relationships.csv` checked against the data. Every PRD question rated. Doc set and NB01 | `docs/04_FEASIBILITY.md`, data dictionary, `scripts/01–04`, NB01 |
| CP-8 | 2026-12-12 | **DS review: schema approved for Dubai only** (D-032); no closed deals in production yet; campaign hub last. **Dubai location layer** (D-033, M15): consensus coordinates (both the in-house area file and app pins contain errors, so distance is a cross-check, not sole evidence); 239/272 project matches location-consistent; 56 new nearby candidates (e.g. Arabian Ranches III phases); 191 app building names matched to DLD (313 listings); one Dubai tree `hub_location` (259 areas → 171 master communities → 3,505 projects → 5,126 buildings) with plausible names | `scripts/14_build_dubai_location_tree.py`, `udl/text.py` |
| CP-7 | 2026-12-11 | **Lookalikes** (user question): on real DLD, even perfect deal data cannot single out 45% of off-plan / 17% of resale / 26% of rental registrations (identical twins; DLD has no unit number). The matcher now reports a twin *group* instead of guessing; "confirmed" 99.2% (real density) / 81% (messy). **Hub builders** (D-031, M14): agency, agent, developer, project, customer into `truestates_udl__{staging,mock}`. Mock scorecard: agencies 31/31 correct, agents 216/216, customer links 99.8% precise / 100% found. Staging: 0/79 agents in the DLD register, 102 projects with only a city-level location | `scripts/12` (lookalike mode), `scripts/13_build_hubs.py` |
| CP-6 | 2026-12-11 | **X5 deal ↔ DLD registration** (D-030, M13): on the mock, precision 99.7% / recall 92.7% even with all real DLD registrations as distractors; 93% / 62% with messy data (rentals hardest). Staging deals are test data (3 unverifiable matches). Fixed a CP-5 bug (colliding mock transaction ids) and added a validate check. **Single open-items list:** `docs/11_OPEN_ITEMS.md`. Unit matching (X4) moved to last (user) | `scripts/12_match_deals_to_dld.py`, `docs/11_OPEN_ITEMS.md` |
| CP-5 | 2026-12-11 | **Real crosswalks v1** (D-029, M11): X1 location 90.6% of 2025+ DLD sales resolve (75.4% at conf ≥ 0.75; was 11.6% / 26.5% exact); X2 projects 272/404 matched (was 0.2%); X3 developers 62/74 (245 DLD entities). Review sheets keep decisions across rebuilds. **Mock re-anchored on real DLD** (M12): real price anchors 35/36, projects 357/487, units 89k/124k, real ORNs/BRNs (no names). NB02 re-run (AUC 0.672, fairness 0.74, shift P 0.90 / R 0.82) + new §8 (agency ORN inferred from BRNs, all 37 correct) | `scripts/11_build_dld_crosswalks.py`, `udl/crosswalk.py`, `mockgen/dld_real.py`, `reference/*_v1*.csv` |
| CP-4.1 | 2026-12-11 | **DLD brokers (8,112) + offices (2,561 ORNs) landed** in R2 and loaded (`dld_brokers`, `dld_offices`; D-027 ✅). X6 measured on staging ≈ 0%: staging BRN/ORN are test values. **D-028 implemented** by the data team (tiered); clean-up after 00:55 IST. Found: same-day ETag "changes" are only row-order differences (0 changed values), so sort before writing | `scripts/21_r2_to_mongo.py --tables` |
| CP-4 | 2026-12-10 | **R2 connected** (bucket `truestates-re-analytics`, 3,794 objects, 213 GB; the credentials had been placed in the tracked `.env.example`, so they were moved to the ignored `.env` and the template restored). Inventory + profile (`R2_INVENTORY.md`, `R2_SCHEMA.md`). **User: put it in Mongo** → `truestates_r2` (D-025): 6 full DLD tables (`dda/v1` latest snapshot, D-026) + prod in-house analytics + other emirates. Key coverage measured. **UDL schema v0.1** | `scripts/21_r2_to_mongo.py`, `docs/10_UDL_SCHEMA.md`, DB `truestates_r2` |
| CP-3 | 2026-12-10 | The user: no extras in the mock DB; DLD and government data are on R2; take a sample and design the schema first; a data scientist will review the crosswalk. **Mock DB cleaned (D-022)**: 24 `udl_*` collections and 11 non-schema fields removed. The world, truth and simulated feeds now live in `data/mock_world/` (parquet + manifest + sidecars). Rebuilt and checked (263 collections, 10/10 checks, same NB02 results). **R2 tooling (D-023)**: `.env.example`, `scripts/20_r2_inventory.py` (read-only), tested offline. **Crosswalk review sheet (D-024)** | `mockgen/s_finalize.py`, `mockgen/store.py`, `scripts/20_r2_inventory.py`, `reference/area_crosswalk_v0_REVIEW.csv` |
| CP-2 | 2026-12-09 | The user confirmed scope (PRD questions) and all orgs (D-005, D-012). Audited availability per source. **Unification map.** **Real crosswalk v0** (DLD transaction rows mapped 94.6%; listings that can reach an area 12% → 35%). **TTL finding** (D-018). **Mock world v1** in `truestates_udl_mock` (about 1M docs, 10/10 integrity checks). **NB02 first insights** validated against ground truth | `docs/08_UNIFICATION_MAP.md`, `docs/09_MOCK_DATA_PLAN.md`, `reference/area_crosswalk_v0.csv`, `mockgen/`, NB02 |

## Workstreams

| Workstream | State | Notes |
|---|---|---|
| Feasibility on staging | ✅ v1 + CP-2 updates (H3, H9) | |
| Unification map (sources, hubs, architecture) | ✅ v1 | `08_UNIFICATION_MAP.md` |
| Area crosswalk (real) | ✅ v1 (X1), 🔎 DS review | `reference/location_crosswalk_v1_REVIEW.csv` (61 rows). v0 decisions still honoured |
| **R2 DLD and government sample → schema** | ✅ v0.1 | `docs/10_UDL_SCHEMA.md`. Data in `truestates_r2` |
| Crosswalks X1–X5 (location v1, project, developer, unit, deal ↔ registration) | ✅ X1–X3 v1, ✅ X5 · ⏳ X4 last (user) | `10_UDL_SCHEMA.md` §5; X6 broker/agency: registry in, staging values are test data |
| Re-anchor mock on real DLD entities | ✅ CP-5 | D-029, M12. Activity is still simulated (ground truth) |
| Mock DB = staging schema only | ✅ | D-022. Finalize asserts it on every build |
| Mock world v1 | ✅ generated + validated | Rebuild: `python -m mockgen.run --step clone` then `--step all` (about 2 min) |
| NB02 first insights (mock) | ✅ | 6 PRD questions answered and checked against truth |
| NB03–NB07 per stakeholder | ⏳ next | Plan in `09_MOCK_DATA_PLAN.md` §5 |
| Hub builders (agency, agent, developer, project, customer) running on mock *and* real | ✅ v1 (CP-7) | `truestates_udl__{staging,mock}`; unit hub waits on X4 (last) |
| Graph load (Neo4j) | ⏳ later | |
| Git tracking | ⏸ waiting for the user (D-011) | |

## Headline results (MOCK: they validate methods, not the market). CP-2 numbers; CP-5 re-run after re-anchoring in brackets

| Question | Method | Result vs ground truth |
|---|---|---|
| Ad spend → commission by channel | campaign id on lead (86.5% attributed) plus a `leadSource` fallback | Win rate recovers channel quality (PF 8.4% > Bayut 7.4% > Google 6.1% > Meta 3.3% > TikTok 1.9%). Cost per deal is lowest on Meta (AED 3.1k) |
| Which leads first? | Logistic score on observable features | AUC **0.68** vs 0.50 for arrival order (oracle 0.75). Top 20% of leads win at **2.0×** the base rate [0.672, 1.9×] |
| Is the price fair? | Ask/sqft vs DLD comparables via the crosswalk | Correlation with true overpricing **0.71**. Median days on market 35 → 63 from "below market" to ">15% above" [0.74; 40 → 54] |
| Which agents per community? | Prior local wins at lead time | Win rate 4.5% → 7.3% → 9.8% for 0 / 1–2 / 3+ prior local wins [4.8 / 6.9 / 9.7%] |
| Market shift | Slope break in DLD price/sqm | Precision **1.00**, recall 0.82 (9 of 11 true shifts) [0.90 / 0.82] |
| Runway (demo orgs) | Weighted pipeline vs targets | Works on mock records. Real staging targets reach AED 12bn, so hygiene is required |

## Open items and questions for the user
**The full, maintained list is `docs/11_OPEN_ITEMS.md`.** Summary:
0. **R2:** ✅ connected. Is the token read-only? It was only used for list and get. **DLD brokers + offices:** ✅ loaded (D-027). **Snapshot storage:** tiered approach implemented by the data team (D-028); post-clean-up listing to verify. Follow-up: sort rows before hashing/writing (row order alone changes the ETag).
1. **Next exploration focus** after the schema: per-stakeholder notebooks (NB03–NB07) or hub builders? (From CP-2.)
2. **Crosswalk review:** handed to data science via `reference/area_crosswalk_v0_REVIEW.csv` (D-024).
3. **Production snapshot:** still the best way to turn the staging 🟡/❌ items into real answers.
4. **`relationships.csv` provenance** (polymorphic `SalesOrder.opportunityId`).
5. **Git:** OK to commit on a branch? Nothing is committed yet.

## Known issues
- **Staging data quality:**
  - 71% of leads soft-deleted
  - outliers: a 1.2e209 amount, the year 222222, KPI targets of AED 12bn, a draft sales order of AED 326M
  - mixed types (`budget`, `bedrooms`)
  - `commissions.dealId` dangling
  - 122 leads belong to 24 users
- **Location tree:** duplicate communities (JVC ×2, Jabal/Jebel Ali First, Dubai Land Residence ×2). DLD names also exist as separate nodes (e.g. "Al Barsha South Fourth" alongside JVC).
- **TTL purging** of behaviour and audit data (D-018).
- **Mock calibration:**
  - KPI targets too high (attainment about 30%)
  - ad budgets scaled to 11% (D-020)
  - 23% of portal events dropped after their listing sold
  - listing → project links only 13%
