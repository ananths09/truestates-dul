"""
11_build_dld_crosswalks.py
--------------------------
REAL crosswalks between the app (staging) and the DLD registry in `truestates_r2` (D-029, schema §5 X1-X3).
Read-only on both DBs. Writes tracked CSVs to reference/ (no PII: company / project / place names only).

  X3 developer : app developers      -> dld_developers   (1-to-many: one brand = many legal entities)
  X2 project   : app projects (Dubai) -> dld_projects     (English names come from transactions / units / buildings,
                                                           because dld_projects only carries Arabic names)
  X1 location  : DLD area_id + master_project_en -> locationnodes (community level)

Order: X3 by name -> X2 (uses X3 + location blocks) -> X3 again with X2 project votes -> X1 (uses X2 votes).
Reviewer decisions in reference/area_crosswalk_v0_REVIEW.csv (approve|reject|remap) are honoured for DLD areas.

Outputs: reference/developer_crosswalk_v1.csv, project_crosswalk_v1.csv, location_crosswalk_v1.csv
         + *_REVIEW.csv (rows needing review, by DLD volume) and data/profile/crosswalks_v1.json (coverage)
Usage:   .venv/bin/python scripts/11_build_dld_crosswalks.py
"""
import csv
import json
import os
import re
from collections import Counter, defaultdict
from datetime import datetime

import numpy as np
from pymongo import MongoClient
from rapidfuzz import fuzz, process

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REF = os.path.join(ROOT, "reference")
URI = os.environ.get("MONGO_URI", "mongodb://localhost:27017")
SINCE = datetime(2025, 1, 1)          # "recent volume" window used for ranking and coverage

ORD = {"first": "1", "second": "2", "third": "3", "fourth": "4", "fifth": "5", "sixth": "6", "seventh": "7", "eighth": "8",
       "ninth": "9", "tenth": "10", "1st": "1", "2nd": "2", "3rd": "3", "4th": "4", "5th": "5", "6th": "6"}
LEGAL = set("""llc l l c pjsc p j s c psc fze fzco fz fzc ltd limited co company branch sole proprietorship one person owner
            real estate development developments developer developers properties property group holding holdings investment
                        investments and sons the of est establishment international intl dubai uae realty estates""".split())
GENERIC = set("tower towers residence residences heights court gardens villas villa building phase apartments apartment the by at".split())


def nn(s):
    """normalised words: lower, & -> and, ordinals -> digits, punctuation -> space"""
    s = re.sub(r"[’'`]", "", str(s or "").lower().replace("&", " and "))
    return " ".join(ORD.get(w, w) for w in re.sub(r"[^a-z0-9]+", " ", s).split())


def key(s):
    return nn(s).replace(" ", "")


def loc_keys(s):
    """keys for a place name: full; without bracket text; bracket text alone; without 'community' / 'phase N' / leading 'dubai'"""
    s = str(s or "")
    out = {key(s), key(re.sub(r"\(.*?\)", " ", s))} | {key(x) for x in re.findall(r"\((.*?)\)", s)}
    base = nn(re.sub(r"\(.*?\)", " ", s))
    base = re.sub(r"\b(master community|community|phase 1|phase i)\b", " ", base).strip()
    out |= {base.replace(" ", ""), re.sub(r"^dubai ", "", base).replace(" ", "")}
    return {k for k in out if len(k) >= 4}


def digits(k):
    return re.findall(r"\d+", k)


def core(s):
    return " ".join(w for w in nn(s).split() if w not in LEGAL)


def proj_variants(name, brand=None):
    """name forms to compare: full; part before ' by '; without brand prefix; without phase / bracket suffixes"""
    full = nn(re.sub(r"\(.*?\)", " ", str(name or "")))
    full = re.sub(r"\b(phase|ph)\s*\d+\b|\bbldg\s*\w\b", " ", full).strip()
    out = {full}
    if " by " in f" {full} ":
        out.add(full.split(" by ")[0].strip())
    if brand and full.startswith(brand + " "):
        out.add(full[len(brand) + 1:])
    return [v for v in out if len(v) >= 4 and not set(v.split()) <= GENERIC]


def write(path, rows):
    if not rows:
        return
    with open(path, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)


def main():
    cli = MongoClient(URI)
    st, r2 = cli["truestates_staging"], cli["truestates_r2"]

    # ------------------------------------------------------------------ app side
    nodes = {n["_id"]: n for n in st.locationnodes.find({})}
    dubai_nodes = {i: n for i, n in nodes.items() if n.get("emirateName") == "Dubai" and n.get("level") in ("community", "subcommunity")}

    def community(nid):
        n = nodes.get(nid)
        if not n:
            return None
        if n.get("level") == "community":
            return nid
        for a in reversed(n.get("ancestors") or []):
            if nodes.get(a, {}).get("level") == "community":
                return a
        return nid if n.get("level") == "subcommunity" else None

    node_idx = defaultdict(set)                      # exact name / slug / alias key -> community-level node ids
    for i, n in dubai_nodes.items():
        for k in loc_keys(n.get("name")) | {key(n.get("slug"))} | {k for a in n.get("aliases") or [] for k in loc_keys(a)}:
            if k:
                node_idx[k].add(community(i) or i)
    node_keys = list(node_idx)

    def loc_hit(name):
        """exact key variants first, then a spelling-tolerant match (Jabal/Jebel) that must keep the same digits"""
        hit = set()
        for k in loc_keys(name):
            hit |= node_idx.get(k, set())
        if hit:
            return hit, "exact"
        for k in loc_keys(name):
            m = process.extractOne(k, node_keys, scorer=fuzz.ratio, score_cutoff=90)
            if m and digits(m[0]) == digits(k) and len(k) >= 6:
                return set(node_idx[m[0]]), "fuzzy_name"
        return set(), None
    devs = {d["_id"]: d for d in st.developers.find({}, {"name": 1})}
    projects = [p for p in st.projects.find({"deletedAt": None}, {"name": 1, "localityForStats": 1, "masterDeveloper": 1, "totalUnits": 1,
                                                                  "handover": 1, "locationId": 1, "locationPath": 1, "state": 1, "city": 1})
                if (p.get("locationId") in dubai_nodes) or "dubai" in {(p.get("state") or "").lower(), (p.get("city") or "").lower()}]

    # ------------------------------------------------------------------ DLD side
    print("aggregating DLD names and volumes ...", flush=True)
    en_name, vol = {}, Counter()
    for d in r2.dld_transactions.aggregate([{"$match": {"project_number": {"$ne": None}}},
                                            {"$group": {"_id": {"p": "$project_number", "n": "$project_name_en"}, "c": {"$sum": 1},
                                                        "r": {"$sum": {"$cond": [{"$and": [{"$gte": ["$instance_date", SINCE]}, {"$eq": ["$trans_group_en", "Sales"]}]}, 1, 0]}}}}],
                                           allowDiskUse=True):
        p, n = d["_id"].get("p"), d["_id"].get("n")
        vol[int(p)] += d["r"]
        if n and (int(p) not in en_name or d["c"] > en_name[int(p)][1]):
            en_name[int(p)] = (n, d["c"])
    by_pid = {}
    for coll in ("dld_units", "dld_buildings"):
        for d in r2[coll].aggregate([{"$match": {"project_id": {"$ne": None}, "project_name_en": {"$ne": None}}},
                                     {"$group": {"_id": {"p": "$project_id", "n": "$project_name_en"}, "c": {"$sum": 1}}}], allowDiskUse=True):
            p = int(d["_id"]["p"])
            if p not in by_pid or d["c"] > by_pid[p][1]:
                by_pid[p] = (d["_id"]["n"], d["c"])
    dp = []
    for d in r2.dld_projects.find({}, {"project_id": 1, "project_number": 1, "area_id": 1, "area_name_en": 1, "master_project_en": 1,
                                       "developer_number": 1, "master_developer_number": 1, "project_status": 1, "project_end_date": 1,
                                       "completion_date": 1, "no_of_units": 1, "no_of_villas": 1, "project_start_date": 1}):
        name = (en_name.get(d.get("project_number")) or by_pid.get(d.get("project_id")) or (None,))[0]
        end = d.get("completion_date") or d.get("project_end_date")
        dp.append({**d, "name_en": name, "end_year": end.year if isinstance(end, datetime) and 1990 < end.year < 2100 else None,
                   "units": int((d.get("no_of_units") or 0) + (d.get("no_of_villas") or 0)), "sales": vol.get(d.get("project_number"), 0),
                   "devs": {int(x) for x in (d.get("developer_number"), d.get("master_developer_number")) if isinstance(x, (int, float)) and x == x}})
    dp_named = [d for d in dp if d["name_en"]]
    print(f"  dld_projects {len(dp)}, with an English name {len(dp_named)} ({len(dp_named) / len(dp):.0%})")

    areas, area_vol = {}, Counter()
    mp_vol, mp_area = Counter(), defaultdict(Counter)
    for d in r2.dld_transactions.aggregate([{"$group": {"_id": {"a": "$area_id", "n": "$area_name_en", "m": "$master_project_en"},
                                                        "r": {"$sum": {"$cond": [{"$and": [{"$gte": ["$instance_date", SINCE]}, {"$eq": ["$trans_group_en", "Sales"]}]}, 1, 0]}}}}],
                                           allowDiskUse=True):
        a, n, m = d["_id"].get("a"), d["_id"].get("n"), d["_id"].get("m")
        if a is None:
            continue
        areas[int(a)] = n
        area_vol[int(a)] += d["r"]
        if m:
            mp_vol[m] += d["r"]
            mp_area[m][int(a)] += d["r"] + 1
    for d in dp:
        if d.get("area_id") is not None:
            areas.setdefault(int(d["area_id"]), d.get("area_name_en"))
        if d.get("master_project_en"):
            mp_vol.setdefault(d["master_project_en"], 0)
            mp_area[d["master_project_en"]][int(d["area_id"])] += 1
    area_by_key = {key(n): a for a, n in areas.items() if n}

    # ------------------------------------------------------------------ X3 pass 1: developer by name
    dd = list(r2.dld_developers.find({}, {"developer_number": 1, "developer_name_en": 1}))
    dd_core = {int(d["developer_number"]): core(d.get("developer_name_en")) for d in dd if d.get("developer_number") == d.get("developer_number")}
    dd_name = {int(d["developer_number"]): d.get("developer_name_en") for d in dd if d.get("developer_number") == d.get("developer_number")}
    dev_projects = Counter(x for d in dp for x in d["devs"])

    def dev_name_matches(app_name):
        c = core(app_name)
        if not c:
            return {}
        out = {}
        for num, dc in dd_core.items():
            if not dc:
                continue
            if dc == c:
                out[num] = ("exact_core", 0.95)
            elif len(c) >= 4 and (dc + " ").startswith(c + " "):
                out[num] = ("brand_family", 0.8)
            elif len(c) >= 5 and fuzz.token_sort_ratio(c, dc) >= 92:
                out[num] = ("fuzzy_name", 0.8)
        return out

    x3_name = {did: dev_name_matches(d.get("name")) for did, d in devs.items()}

    # ------------------------------------------------------------------ location blocks for X2
    v0 = {r["source_key"]: r for r in csv.DictReader(open(os.path.join(REF, "area_crosswalk_v0.csv"))) if r["source_system"] == "dld_area"}
    node_areas = defaultdict(set)
    for a, n in areas.items():
        for nid in loc_hit(n)[0]:
            node_areas[nid].add(a)
        r = v0.get(n)
        if r and r["node_id"]:
            node_areas[community(next((i for i in nodes if str(i) == r["node_id"]), None))].add(a)
    for p in projects:
        a = area_by_key.get(key(p.get("localityForStats")))
        if a is not None:
            node_areas[community(p.get("locationId"))].add(a)
    mp_node = {m: next(iter(h)) for m in mp_area for h in [loc_hit(m)[0]] if len(h) == 1}

    # ------------------------------------------------------------------ X2: project matching
    print("matching projects ...", flush=True)
    brand = lambda p: (core(devs.get(p.get("masterDeveloper"), {}).get("name")).split() or [None])[0]
    dvars = [(i, v) for i, d in enumerate(dp_named) for v in proj_variants(d["name_en"])]
    d_idx, d_str = [i for i, _ in dvars], [v for _, v in dvars]
    name_count = Counter(key(d["name_en"]) for d in dp_named)

    def match_projects(devsets):
      x2 = []
      for p in projects:
        pv = proj_variants(p.get("name"), brand(p))
        comm = community(p.get("locationId"))
        blk = set(node_areas.get(comm, set()))
        la = area_by_key.get(key(p.get("localityForStats")))
        if la is not None:
            blk.add(la)
        devset = devsets.get(p.get("masterDeveloper"), set())
        ho = (p.get("handover") or {}).get("year")
        best = {}
        if pv:
            S = process.cdist(pv, d_str, scorer=fuzz.token_sort_ratio, workers=-1).max(axis=0)
            for j in np.argsort(-S)[:40]:
                i = d_idx[j]
                best[i] = max(best.get(i, 0), float(S[j]))
        cands = []
        for i, s in best.items():
            d = dp_named[i]
            same_loc = d.get("area_id") in blk or (mp_node.get(d.get("master_project_en")) == comm and comm is not None)
            dev_ok = bool(d["devs"] & devset)
            unique_exact = key(p.get("name")) == key(d["name_en"]) and name_count[key(d["name_en"])] == 1 and len(key(d["name_en"])) >= 6
            conf = 0.8 if unique_exact else 0.75 if s >= 95 else 0.6 if s >= 88 else 0.45 if s >= 80 else 0.0
            if not conf:
                continue
            conf += 0.15 * same_loc + 0.10 * dev_ok
            conf += 0.05 if p.get("totalUnits") and d["units"] and 0.5 <= p["totalUnits"] / d["units"] <= 2 else 0
            conf += 0.05 if ho and d["end_year"] and abs(int(ho) - d["end_year"]) <= 1 else 0
            conf -= 0.10 if not (same_loc or dev_ok or unique_exact) else 0
            cands.append((round(min(conf, 0.99), 2), s, same_loc, dev_ok, d))
        cands.sort(key=lambda c: (-c[0], -c[1], -c[4]["sales"]))
        row = {"app_project_id": str(p["_id"]), "app_project_name": p.get("name"), "app_developer": devs.get(p.get("masterDeveloper"), {}).get("name", ""),
               "app_node_id": str(comm or ""), "app_node_name": nodes.get(comm, {}).get("name", ""), "dld_project_id": "", "dld_project_number": "",
               "dld_project_name_en": "", "dld_area_id": "", "dld_area_name_en": "", "dld_master_project_en": "", "dld_sales_2025p": 0,
               "name_score": "", "same_location": "", "developer_agrees": "", "method": "unmatched", "confidence": 0.0,
               "alternatives": "", "needs_review": True}
        if cands:
            c, s, sl, do, d = cands[0]
            margin = c - (cands[1][0] if len(cands) > 1 else 0)
            row.update(dld_project_id=d.get("project_id"), dld_project_number=d.get("project_number"), dld_project_name_en=d["name_en"],
                       dld_area_id=d.get("area_id"), dld_area_name_en=d.get("area_name_en"), dld_master_project_en=d.get("master_project_en") or "",
                       dld_sales_2025p=d["sales"], name_score=round(s, 1), same_location=sl, developer_agrees=do, confidence=c,
                       method="matched" if c >= 0.8 else "candidate",
                       needs_review=not (c >= 0.85 and margin >= 0.1),
                       alternatives=";".join(f"{x[4].get('project_number')}:{x[4]['name_en']}:{x[0]}" for x in cands[1:4]))
        x2.append(row)
      # one DLD project claimed by several app projects: keep the best as matched, demote the rest (often app duplicates)
      best_for = {}
      for r in x2:
          if r["method"] == "matched":
              k = r["dld_project_number"]
              if k not in best_for or r["confidence"] > best_for[k]["confidence"]:
                  best_for[k] = r
      for r in x2:
          if r["method"] == "matched" and best_for[r["dld_project_number"]] is not r:
              r.update(method="candidate", needs_review=True,
                       alternatives=f"same DLD project as app '{best_for[r['dld_project_number']]['app_project_name']}' (possible app duplicate); " + r["alternatives"])
      return x2

    # ------------------------------------------------------------------ X3 pass 2: add project votes
    dp_by_no = {d.get("project_number"): d for d in dp}
    app_dev_of = {str(p["_id"]): p.get("masterDeveloper") for p in projects}

    def build_x3(acc):
      votes = defaultdict(Counter)
      for r in acc:                                  # the registered developer only: the master developer (e.g. Nakheel for JVC) is not the brand
        x = dp_by_no[r["dld_project_number"]].get("developer_number")
        if isinstance(x, (int, float)) and x == x:
            votes[app_dev_of[r["app_project_id"]]][int(x)] += 1
      x3 = []
      for did, d in devs.items():
        m = dict(x3_name.get(did, {}))
        tot = sum(votes[did].values())
        for num, n in votes[did].items():
            meth, conf = m.get(num, (None, 0))
            vconf = min(0.95, 0.6 + 0.1 * n) if n >= 2 or meth else 0.55
            m[num] = ("name+project_vote" if meth else "project_vote", round(max(conf, vconf) if not meth else min(0.99, conf + 0.04 * n), 2))
        if not m:
            x3.append({"app_developer_id": str(did), "app_developer_name": d.get("name"), "dld_developer_number": "", "dld_developer_name_en": "",
                       "dld_projects": 0, "matched_app_projects": 0, "method": "unmatched", "confidence": 0.0, "is_primary": False, "needs_review": True})
            continue
        prim = max(m, key=lambda k: (votes[did][k], m[k][1], dev_projects[k]))
        for num, (meth, conf) in sorted(m.items(), key=lambda kv: -kv[1][1]):
            x3.append({"app_developer_id": str(did), "app_developer_name": d.get("name"), "dld_developer_number": num,
                       "dld_developer_name_en": dd_name.get(num, ""), "dld_projects": dev_projects[num], "matched_app_projects": votes[did][num],
                       "method": meth, "confidence": conf, "is_primary": num == prim, "needs_review": conf < 0.85 or meth == "brand_family"})
      return x3, votes

    x2 = match_projects({k: set(v) for k, v in x3_name.items()})
    x3, votes = build_x3([r for r in x2 if r["method"] == "matched"])
    x2 = match_projects({k: {int(r["dld_developer_number"]) for r in x3 if r["app_developer_id"] == str(k) and r["confidence"] >= 0.8} for k in devs})
    acc = [r for r in x2 if r["method"] == "matched"]
    x3, votes = build_x3(acc)

    # ------------------------------------------------------------------ X1: location (area + master project)
    review = {}
    rp = os.path.join(REF, "area_crosswalk_v0_REVIEW.csv")
    if os.path.exists(rp):
        for r in csv.DictReader(open(rp)):
            dec = (r.get("reviewer_decision (approve|reject|remap)") or "").strip().lower()
            if dec:
                review[r["source_key"]] = (dec, r.get("remap_to_node_id") or r["node_id"])
    a_votes, m_votes = defaultdict(Counter), defaultdict(Counter)
    for p in projects:                                          # app says: this project's DLD area is X
        a = area_by_key.get(key(p.get("localityForStats")))
        c = community(p.get("locationId"))
        if a is not None and c:
            a_votes[a][c] += 1
    for r in acc:                                                # matched pair says: DLD area / master project -> app node
        if r["app_node_id"]:
            c = next(i for i in nodes if str(i) == r["app_node_id"])
            a_votes[int(r["dld_area_id"])][c] += 2
            if r["dld_master_project_en"]:
                m_votes[r["dld_master_project_en"]][c] += 2
    byid = {str(i): i for i in nodes}

    def resolve(name, vts, v0row=None, rev=None):
        hit, how = loc_hit(name)
        tot, (top, n) = sum(vts.values()), (vts.most_common(1)[0] if vts else (None, 0))
        alts = ";".join(f"{nodes[i]['name']}:{c}" for i, c in vts.most_common(4) if i != top)
        if rev and rev[0] == "reject":
            return None, "reviewed_reject", 1.0, "reviewer rejected v0 mapping", alts, False
        if rev and rev[0] in ("approve", "remap") and rev[1] in byid:
            return byid[rev[1]], f"reviewed_{rev[0]}", 1.0, "data-science review", alts, False
        if len(hit) == 1:
            nid = next(iter(hit))
            agree = (top == nid) if top else None
            base = 0.95 if how == "exact" else 0.8
            if agree is False and n >= 3 and n / tot >= 0.7:   # decisive: app projects sit on a twin node of the same place
                twin[name] = top
                return nid, how, round(base - 0.05, 2), f"{how} name; app projects tagged to twin node {nodes[top]['name']} ({n}/{tot})", alts, True
            if agree is False:                       # split votes: app tagging disagrees, keep the name match, ask review
                return nid, how, round(base - 0.1, 2), f"{how} name; app project tags disagree ({nodes[top]['name']} {n}/{tot})", alts, True
            return nid, how, base, f"{how} name/alias", alts, how != "exact"
        if tot and n >= 3 and n / tot >= 0.5:
            conf = round(min(0.9, 0.5 + 0.4 * (n / tot) * min(1, n / 10)), 2)
            return top, "project_vote", conf, f"{n}/{tot} votes", alts, conf < 0.75
        if v0row and v0row["node_id"] and v0row["node_id"] in byid:
            nid = community(byid[v0row["node_id"]])
            return nid, "v0_" + v0row["method"], float(v0row["confidence"]), v0row["evidence"], alts, True
        if tot and n >= 1:
            return top, "weak_vote", round(0.3 + 0.2 * n / tot, 2), f"{n}/{tot} votes; spans several communities" if len(vts) > 1 else f"{n} vote", alts, True
        return None, "unmatched", 0.0, "", alts, True

    twin = {}
    x1 = []
    for a, name in sorted(areas.items(), key=lambda kv: -area_vol[kv[0]]):
        nid, meth, conf, ev, alts, rv = resolve(name, a_votes[a], v0.get(name), review.get(name))
        x1.append({"level": "area", "dld_area_id": a, "dld_name": name, "dld_sales_2025p": area_vol[a], "node_id": str(nid or ""),
                   "node_name": nodes.get(nid, {}).get("name", ""), "node_level": nodes.get(nid, {}).get("level", ""), "method": meth,
                   "confidence": conf, "evidence": ev, "alternatives": alts, "needs_review": rv,
                   "twin_node_id": str(twin.get(name, "")), "twin_node_name": nodes.get(twin.get(name), {}).get("name", "")})
    for m in sorted(mp_area, key=lambda k: -mp_vol[k]):
        nid, meth, conf, ev, alts, rv = resolve(m, m_votes[m])
        x1.append({"level": "master_project", "dld_area_id": mp_area[m].most_common(1)[0][0], "dld_name": m, "dld_sales_2025p": mp_vol[m],
                   "node_id": str(nid or ""), "node_name": nodes.get(nid, {}).get("name", ""), "node_level": nodes.get(nid, {}).get("level", ""),
                   "method": meth, "confidence": conf, "evidence": ev, "alternatives": alts, "needs_review": rv,
                   "twin_node_id": str(twin.get(m, "")), "twin_node_name": nodes.get(twin.get(m), {}).get("name", "")})

    # ------------------------------------------------------------------ coverage on real 2025+ sales rows
    amap = {r["dld_area_id"]: r for r in x1 if r["level"] == "area"}
    mmap = {r["dld_name"]: r for r in x1 if r["level"] == "master_project"}
    tot = res_any = res_hi = 0
    for d in r2.dld_transactions.aggregate([{"$match": {"instance_date": {"$gte": SINCE}, "trans_group_en": "Sales"}},
                                            {"$group": {"_id": {"a": "$area_id", "m": "$master_project_en"}, "c": {"$sum": 1}}}]):
        c = d["c"]
        tot += c
        mr, ar = mmap.get(d["_id"].get("m")), amap.get(d["_id"].get("a"))
        r = mr if (mr and mr["node_id"] and mr["confidence"] >= 0.75) else ar
        if r and r["node_id"]:
            res_any += c
            res_hi += c if r["confidence"] >= 0.75 else 0
    x2_sales_tot = sum(vol.values())
    x2_sales = sum(r["dld_sales_2025p"] for r in acc)
    cov = {
        "built_at": datetime.now().isoformat(timespec="seconds"),
        "x1": {"areas": len(areas), "master_projects": len(mp_area), "methods": dict(Counter(f"{r['level']}:{r['method']}" for r in x1).most_common()),
               "sales_2025p_rows": tot, "resolved_any": res_any, "resolved_conf_ge_0.75": res_hi,
               "pct_any": round(100 * res_any / tot, 1), "pct_conf_ge_0.75": round(100 * res_hi / tot, 1)},
        "x2": {"app_dubai_projects": len(projects), "methods": dict(Counter(r["method"] for r in x2)),
               "auto_accepted_no_review": sum(1 for r in x2 if r["method"] == "matched" and not r["needs_review"]),
               "dld_projects_with_english_name": len(dp_named), "dld_projects": len(dp),
               "pct_dld_project_sales_2025p_covered_by_matched": round(100 * x2_sales / max(1, x2_sales_tot), 1)},
        "x3": {"app_developers": len(devs), "with_any_match": len({r["app_developer_id"] for r in x3 if r["method"] != "unmatched"}),
               "methods": dict(Counter(r["method"] for r in x3)), "dld_entities_linked": sum(1 for r in x3 if r["method"] != "unmatched")},
    }
    # ------------------------------------------------------------------ reviewer decisions (kept across rebuilds)
    DEC = "reviewer_decision (approve|reject|remap)"
    rev_cols = [DEC, "remap_to", "reviewer", "reviewed_on", "notes"]
    specs = {  # file stem: (rows, key fn, target fields to clear on reject, remap fn)
        "location": (x1, lambda r: f"{r['level']}|{r['dld_name']}", ("node_id", "node_name", "node_level"),
                     lambda r, t: r.update(node_id=t, node_name=nodes.get(byid.get(t), {}).get("name", ""), node_level=nodes.get(byid.get(t), {}).get("level", ""))),
        "project": (x2, lambda r: r["app_project_id"], ("dld_project_id", "dld_project_number", "dld_project_name_en"),
                    lambda r, t: r.update(dld_project_number=int(float(t)), dld_project_id=dp_by_no.get(int(float(t)), {}).get("project_id", ""),
                                          dld_project_name_en=dp_by_no.get(int(float(t)), {}).get("name_en", ""))),
        "developer": (x3, lambda r: f"{r['app_developer_id']}|{r['dld_developer_number']}", ("dld_developer_number", "dld_developer_name_en"),
                      lambda r, t: r.update(dld_developer_number=int(float(t)), dld_developer_name_en=dd_name.get(int(float(t)), ""))),
    }
    kept = {}
    for stem, (rows, kf, clear_f, remap) in specs.items():
        path = os.path.join(REF, f"{stem}_crosswalk_v1_REVIEW.csv")
        old = {}
        if os.path.exists(path):
            for r in csv.DictReader(open(path)):
                if (r.get(DEC) or "").strip():
                    old[r["_key"]] = {c: r.get(c, "") for c in rev_cols}
        kept[stem] = len(old)
        for r in rows:
            d = old.get(kf(r))
            dec = (d or {}).get(DEC, "").strip().lower()
            if dec == "approve":
                r.update(method="reviewed", confidence=1.0, needs_review=False)
            elif dec == "reject":
                r.update({f: "" for f in clear_f}, method="reviewed_reject", confidence=0.0, needs_review=False)
            elif dec == "remap" and d.get("remap_to"):
                remap(r, d["remap_to"].strip())
                r.update(method="reviewed_remap", confidence=1.0, needs_review=False)
        todo = [r for r in rows if (r["needs_review"] and r["method"] != "unmatched" and (stem != "location" or r["dld_sales_2025p"] > 0)) or kf(r) in old]
        todo.sort(key=lambda r: -float(r.get("dld_sales_2025p") or r.get("dld_projects") or 0))
        write(path, [{"_key": kf(r), **r, **old.get(kf(r), {c: "" for c in rev_cols})} for r in todo])
    cov["reviewer_decisions_applied"] = kept

    write(os.path.join(REF, "developer_crosswalk_v1.csv"), x3)
    write(os.path.join(REF, "project_crosswalk_v1.csv"), x2)
    write(os.path.join(REF, "location_crosswalk_v1.csv"), x1)
    # DLD project table with English names (dld_projects itself is Arabic-only) for the mock and hub builders; git-ignored
    import pandas as pd
    os.makedirs(os.path.join(ROOT, "data", "r2"), exist_ok=True)
    pd.DataFrame([{"project_number": d.get("project_number"), "project_id": d.get("project_id"), "name_en": d["name_en"],
                   "area_id": d.get("area_id"), "area_name_en": d.get("area_name_en"), "master_project_en": d.get("master_project_en"),
                   "developer_number": d.get("developer_number"), "developer_name_en": dd_name.get(int(d["developer_number"])) if isinstance(d.get("developer_number"), (int, float)) and d["developer_number"] == d["developer_number"] else None,
                   "project_status": d.get("project_status"), "project_start_date": d.get("project_start_date"), "end_date": d.get("completion_date") or d.get("project_end_date"),
                   "end_year": d["end_year"], "units": d["units"], "sales_2025p": d["sales"]} for d in dp]).to_parquet(os.path.join(ROOT, "data", "r2", "dld_projects_en.parquet"), index=False)
    os.makedirs(os.path.join(ROOT, "data", "profile"), exist_ok=True)
    json.dump(cov, open(os.path.join(ROOT, "data", "profile", "crosswalks_v1.json"), "w"), indent=1, default=str)
    print(json.dumps(cov, indent=1, default=str))


if __name__ == "__main__":
    main()
