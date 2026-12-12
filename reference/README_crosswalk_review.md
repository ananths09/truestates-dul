# DLD crosswalks v1: data-science review

**Files to fill in** (sorted by DLD volume, highest first; stop where volume stops mattering):

| File | Rows | What a row is | `remap_to` takes |
|---|---:|---|---|
| `location_crosswalk_v1_REVIEW.csv` | 61 | a DLD area or master project → app community | a `locationnodes` id |
| `project_crosswalk_v1_REVIEW.csv` | 67 | an app project → DLD project (candidates and low-margin matches) | a DLD `project_number` |
| `developer_crosswalk_v1_REVIEW.csv` | 162 | an app developer → DLD legal entity (one brand has many SPVs) | a DLD `developer_number` |

Builder: `scripts/11_build_dld_crosswalks.py`. Method: `docs/03_METHODS.md` M11. Decision: D-029.

## For each row
- **Location:**
  - DLD areas are land-registry districts ("Al Barsha South Fourth"); app communities are marketing names ("Jumeirah Village Circle").
  - `twin_node_*` means the app tree has two nodes for what looks like one place. Confirm it is a duplicate, or reject the mapping if it is an app tagging error (e.g. Arjan vs Al Barsha).
  - Master-project rows win over area rows when both are confident.
- **Project:**
  - Check the DLD English name, area and developer against the app project.
  - `alternatives` lists the runner-up candidates as `number:name:score`.
  - "possible app duplicate" means two app records point at one DLD project.
- **Developer:**
  - `brand_family` rows (e.g. every "DAMAC … L.L.C") need a yes or no: is this entity really the brand?
  - Single-vote `project_vote` rows (0.55) are the weakest.
- **Decide:** fill `reviewer_decision (approve|reject|remap)`.
  - For `remap`, put the target id in `remap_to`.
  - Then fill `reviewer`, `reviewed_on` and `notes`.
- **Do not edit** the `_key` column. It is how decisions are matched on rebuild.

Decisions are applied on every rebuild (`method` becomes `reviewed` / `reviewed_reject` / `reviewed_remap`) and kept in the review sheets, so the crosswalk stays reproducible. The older v0 sheet (`area_crosswalk_v0_REVIEW.csv`) is still honoured for DLD areas.
