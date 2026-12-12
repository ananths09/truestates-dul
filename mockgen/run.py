"""
Mock data pipeline runner (docs/09_MOCK_DATA_PLAN.md).

  .venv/bin/python -m mockgen.run --step clone        # re-clone staging -> truestates_udl_mock (drops mock DB)
  .venv/bin/python -m mockgen.run --step reference
  .venv/bin/python -m mockgen.run --step all          # reference..finalize (not clone)
Until finalize, any step can be re-run (re-run its downstream steps too). finalize exports the world to data/mock_world/,
strips non-staging fields and drops the scratch DB, so after it the only way to change anything is: clone + all (~2 min).
"""
import argparse
import subprocess
import time

from . import config as C

ORDER = ["reference", "dld", "agents", "listings", "ads", "portal", "crm", "validate", "finalize"]


def run_step(step):
    t = time.time()
    print(f"\n=== step: {step} (scale={C.SCALE}, db={C.MOCK_DB}) ===")
    if step == "clone":
        from .common import _client
        _client.drop_database(C.MOCK_DB)          # mongorestore --drop only replaces restored collections; leftovers must go
        cmd = (f"mongodump --quiet --uri='{C.MONGO_URI}' --db={C.SRC_DB} --archive | "
               f"mongorestore --quiet --uri='{C.MONGO_URI}' --archive --nsFrom='{C.SRC_DB}.*' --nsTo='{C.MOCK_DB}.*' --drop")
        subprocess.run(cmd, shell=True, check=True)
        from .common import _client
        _client.drop_database(C.WORLD_DB)
    elif step == "reference":
        from .world import build_reference
        build_reference()
    elif step == "dld":
        from .s_dld import run
        run()
    elif step == "agents":
        from .s_agents import run
        run()
    elif step == "listings":
        from .s_listings import run
        run()
    elif step == "ads":
        from .s_ads import run
        run()
    elif step == "portal":
        from .s_portal import run
        run()
    elif step == "crm":
        from .s_crm import run
        run()
    elif step == "validate":
        from .s_validate import run
        run()
    elif step == "finalize":
        from .s_finalize import run
        run()
    else:
        raise SystemExit(f"unknown step {step}")
    print(f"=== {step} done in {time.time() - t:.1f}s ===")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--step", required=True, help="clone | " + " | ".join(ORDER) + " | all | from:<step>")
    a = ap.parse_args()
    if a.step == "all":
        steps = ORDER
    elif a.step.startswith("from:"):
        steps = ORDER[ORDER.index(a.step[5:]):]
    else:
        steps = [a.step]
    for s in steps:
        run_step(s)


if __name__ == "__main__":
    main()
