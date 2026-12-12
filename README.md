# truestates - Unified Data Layer (feasibility workspace)

Analysis workspace for the *Unified Data Layer PRD v2*. It checks the PRD's questions against a local MongoDB staging dump (`truestates_staging`).

- **Start here:** [docs/00_HANDOFF.md](docs/00_HANDOFF.md)
- **Main results:** [docs/04_FEASIBILITY.md](docs/04_FEASIBILITY.md) (staging), [docs/08_UNIFICATION_MAP.md](docs/08_UNIFICATION_MAP.md) (where the data unifies), [notebooks/02_mock_first_insights.ipynb](notebooks/02_mock_first_insights.ipynb) (PRD questions on mock data)
- **Mock world:** [docs/09_MOCK_DATA_PLAN.md](docs/09_MOCK_DATA_PLAN.md) and `python -m mockgen.run --step all` (DB `truestates_udl_mock` = staging's collections only; world and answer key in `data/mock_world/`)
- **R2 (DLD and government):** copy `.env.example` to `.env`, fill it in, run `scripts/20_r2_inventory.py --check`, then the script without flags
- **Rerun everything:** [docs/07_SCRIPTS.md](docs/07_SCRIPTS.md) and [notebooks/01_feasibility_replication.ipynb](notebooks/01_feasibility_replication.ipynb)

```
docs/            handoff, status, decisions, methods, feasibility, data dictionary, primer, scripts index
docs/data_dictionary/  generated: all collections, declared-vs-populated relationships
scripts/         01 profile -> 02 join coverage -> 03 data dictionary -> 04 relationships check; 10 area crosswalk; notebook builders
mockgen/         mock-data generator (world model + steps + validation)
reference/       real reference artefacts (area crosswalk v0)
notebooks/       replication notebooks
relationships.csv  declared FK map (supplied)
data/            derived outputs (git-ignored; may contain PII)
```

The work is read-only against MongoDB. Set `MONGO_URI` and `MONGO_DB` to point the scripts at another database.
