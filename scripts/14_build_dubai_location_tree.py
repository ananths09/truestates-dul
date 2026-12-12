"""
14_build_dubai_location_tree.py
-------------------------------
Dubai only (data-science scope, D-032). Adds the location layer the data-science review asked for (method M15):

 1. Consensus coordinates for every DLD area, master community and project:
      the median position of the app projects matched into it (robust to single bad points), cross-checked against the
      in-house area points file (R2 ROI_data/Area_co_ordinates_rental_areas.csv) and the app tree's node centroids.
 2. Geo check of each project match (X2): distance from the app project to its DLD area's consensus point computed
    WITHOUT that project (leave-one-out), flagged when far.
 3. Geo candidates for unmatched app projects: DLD projects with similar names in DLD areas near the project's coordinates.
 4. Building matching: app listing building names -> DLD building names (from DLD transactions, per project), by name
    similarity + identical numbers ("Tower 2" != "Tower 3") + same place or nearby.
 5. One Dubai location tree: DLD area -> master community -> project -> building, with a plausible display name,
    links to app ids, and coordinates labelled by source and precision.

Inputs: truestates_staging (app), truestates_r2 (DLD), reference/*_crosswalk_v1.csv, data/r2/dld_projects_en.parquet
Outputs: reference/project_geo_check_v1.csv, reference/building_crosswalk_v1.csv (+ _REVIEW), reference/area_points_check_v1.csv,
         data/udl/dubai_location_tree.parquet, hub_location in truestates_udl__staging and truestates_udl__mock,
         data/profile/location_tree_v1.json
"""
import json
import os
import sys
from collections import Counter, defaultdict

import numpy as np
import pandas as pd
from pymongo import MongoClient
from rapidfuzz import fuzz, process

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from udl.crosswalk import Locations  # noqa: E402
from udl.text import digits, key, nn, plausible  # noqa: E402

URI = os.environ.get("MONGO_URI", "mongodb://localhost:27017")
REF = os.path.join(ROOT, "reference")
DUBAI = {"lat": (24.6, 25.45), "lon": (54.85, 55.70)}
FAR_KM = 5.0            # a match is 'far' beyond max(5 km, 3 x the area's own spread)
NEAR_KM = 4.0           # geo candidates: DLD areas whose consensus point is within this distance
LOC = Locations()
GENERIC = set("the by at of and residence residences tower towers heights building villas villa apartments phase gardens park views view "
              "hotel hotels dubai".split())


def hav(lat1, lon1, lat2, lon2):
    p = np.pi / 180
    a = np.sin((np.asarray(lat2) - lat1) * p / 2) ** 2 + np.cos(lat1 * p) * np.cos(np.asarray(lat2) * p) * np.sin((np.asarray(lon2) - lon1) * p / 2) ** 2
    return 12742 * np.arcsin(np.sqrt(a))


def in_dubai(lat, lon):
    try:
        lat, lon = float(lat), float(lon)
    except (TypeError, ValueError):
        return False
    return DUBAI["lat"][0] <= lat <= DUBAI["lat"][1] and DUBAI["lon"][0] <= lon <= DUBAI["lon"][1]


def med_point(pts):
    """median point + spread (median distance of the points to it)"""
    a = np.array(pts, dtype=float)
    lat, lon = float(np.median(a[:, 0])), float(np.median(a[:, 1]))
    return lat, lon, float(np.median(hav(lat, lon, a[:, 0], a[:, 1]))) if len(a) > 1 else None


def main():
    cli = MongoClient(URI)
    st, r2 = cli["truestates_staging"], cli["truestates_r2"]
    LOC.attach_tree(st.locationnodes.find({}, {"level": 1, "ancestors": 1}))
    nodes = {str(n["_id"]): n for n in st.locationnodes.find({}, {"name": 1, "level": 1, "centroid": 1, "emirateName": 1})}
    dp = pd.read_parquet(os.path.join(ROOT, "data", "r2", "dld_projects_en.parquet"))
    dp_by_no = dp.set_index("project_number")
    x1 = pd.read_csv(os.path.join(REF, "location_crosswalk_v1.csv"))
    x2 = pd.read_csv(os.path.join(REF, "project_crosswalk_v1.csv"), dtype={"app_project_id": str})
    acc = x2[x2.method.isin(["matched", "reviewed", "reviewed_remap"])]

    # ---- app project coordinates (Dubai box only) ----
    apps = {}
    for p in st.projects.find({"deletedAt": None}, {"name": 1, "latitude": 1, "longitude": 1, "localityForStats": 1, "locationId": 1}):
        if in_dubai(p.get("latitude"), p.get("longitude")):
            apps[str(p["_id"])] = {"name": p.get("name"), "lat": float(p["latitude"]), "lon": float(p["longitude"]),
                                   "locality": p.get("localityForStats"), "place": LOC.place(p.get("locationId"))}

    # ---- in-house area points (some rows pack 'lat,lon' into one field) ----
    inhouse = {}
    for d in r2.dubai__roi_data__area_co_ordinates_rental_areas.find({}, {"_id": 0}):
        la, lo = str(d.get("Latitude")), d.get("Longitude")
        if "," in la:
            la, lo = la.split(",")[:2]
        if in_dubai(la, lo):
            inhouse[int(d["area_id"])] = (float(la), float(lo))

    # ---- 1. consensus points: DLD area / master community from the app projects inside them ----
    area_name = dict(zip(dp.area_id, dp.area_name_en))
    for r in x1[x1.level == "area"].itertuples():              # every DLD area seen in transactions (259), not only those with projects
        area_name.setdefault(int(r.dld_area_id), r.dld_name)
    name_area = {key(v): k for k, v in area_name.items()}
    area_pts, mp_pts, proj_app = defaultdict(list), defaultdict(list), {}
    for r in acc.itertuples():
        a = apps.get(r.app_project_id)
        if not a:
            continue
        no = int(r.dld_project_number)
        proj_app[no] = r.app_project_id
        area_pts[int(r.dld_area_id)].append((a["lat"], a["lon"], r.app_project_id))
        if isinstance(r.dld_master_project_en, str) and r.dld_master_project_en:
            mp_pts[r.dld_master_project_en].append((a["lat"], a["lon"], r.app_project_id))
    for pid, a in apps.items():                                  # the app's own statement of the DLD area of a project
        ar = name_area.get(key(a["locality"]))
        if ar is not None and pid not in proj_app.values():
            area_pts[ar].append((a["lat"], a["lon"], pid))

    def consensus(pts, exclude=None):
        pp = [(la, lo) for la, lo, pid in pts if pid != exclude]
        return med_point(pp) if len(pp) >= 2 else None

    def radius(pts):
        """how far projects of this area normally sit from its centre: 90th percentile of leave-one-out distances (floor 5 km).
        Big DLD areas (Dubai South, MBR City, Dubailand) get a big radius, compact ones a small one."""
        ds = []
        for la, lo, pid in pts:
            c = consensus(pts, exclude=pid)
            if c:
                ds.append(float(hav(la, lo, c[0], c[1])))
        return max(FAR_KM, float(np.percentile(ds, 90))) if len(ds) >= 4 else FAR_KM

    area_point, area_rows = {}, []
    for aid in sorted(set(area_name) | set(inhouse)):
        c = consensus(area_pts.get(aid, []))
        ih = inhouse.get(aid)
        node = LOC.area.get(aid, (None, 0))[0]
        cen = (nodes.get(node) or {}).get("centroid") if node else None
        if c:
            pt, src = (c[0], c[1]), "app_projects_median"
        elif ih:
            pt, src = ih, "inhouse_area_file"
        elif cen:
            pt, src = (cen["lat"], cen["lng"]), "app_node_centroid"
        else:
            pt, src = None, None
        area_point[aid] = (pt, src, c[2] if c else None)
        gap = float(hav(c[0], c[1], ih[0], ih[1])) if (c and ih) else None
        area_rows.append({"dld_area_id": aid, "dld_area_name": area_name.get(aid), "app_projects": len(area_pts.get(aid, [])),
                          "consensus_lat": round(c[0], 5) if c else None, "consensus_lon": round(c[1], 5) if c else None,
                          "consensus_spread_km": round(c[2], 2) if c and c[2] is not None else None,
                          "inhouse_lat": ih[0] if ih else None, "inhouse_lon": ih[1] if ih else None,
                          "inhouse_vs_consensus_km": round(gap, 2) if gap is not None else None,
                          "inhouse_point_suspect": bool(gap is not None and len(area_pts.get(aid, [])) >= 3 and gap > max(4.0, 3 * (c[2] or 0)))})
    mp_point = {m: med_point([(la, lo) for la, lo, _ in pts])[:2] for m, pts in mp_pts.items() if len(pts) >= 2}

    # ---- 2. geo check of matched projects (leave-one-out area consensus) ----
    geo_rows, radii = [], {}
    for r in x2.itertuples():
        a = apps.get(r.app_project_id)
        row = {"app_project_id": r.app_project_id, "app_project_name": r.app_project_name, "x2_method": r.method,
               "dld_project_number": r.dld_project_number, "dld_project_name_en": r.dld_project_name_en, "dld_area_name_en": r.dld_area_name_en,
               "app_has_coords": a is not None, "dist_to_area_km": None, "area_radius_km": None, "area_point_source": None, "geo_check": "no_coords" if a is None else "unknown"}
        if a is not None and r.method in ("matched", "reviewed", "reviewed_remap", "candidate") and r.dld_area_id == r.dld_area_id:
            aid = int(r.dld_area_id)
            c = consensus(area_pts.get(aid, []), exclude=r.app_project_id)
            pt, src, spread = ((c[0], c[1]), "app_projects_median_loo", c[2]) if c else ((inhouse[aid], "inhouse_area_file", None) if aid in inhouse else (None, None, None))
            if pt:
                d = float(hav(a["lat"], a["lon"], pt[0], pt[1]))
                lim = radii.setdefault(aid, radius(area_pts.get(aid, [])))
                strong_name = (r.name_score == r.name_score and float(r.name_score) >= 95)
                verdict = "ok" if d <= lim else ("far_strong_name_review" if strong_name and r.method != "candidate" else "far_match_suspect")
                # far_strong_name_review: the names agree but the app pin is far from the DLD area - either the app's pin is
                # wrong or it is a different project with the same name elsewhere; a reviewer decides
                row.update(dist_to_area_km=round(d, 2), area_radius_km=round(lim, 2), area_point_source=src, geo_check=verdict)
        geo_rows.append(row)
    geo = pd.DataFrame(geo_rows)

    # ---- 3. geo candidates for app projects without an accepted match ----
    dnamed = dp[dp.name_en.notna()].copy()
    dnamed["key"] = dnamed.name_en.map(nn)
    pts_df = pd.DataFrame([(aid, p[0][0], p[0][1]) for aid, p in area_point.items() if p[0]], columns=["area_id", "lat", "lon"])
    cands = []
    for r in geo[~geo.x2_method.isin(["matched", "reviewed", "reviewed_remap"]) & geo.app_has_coords].itertuples():
        a = apps[r.app_project_id]
        near = pts_df[hav(a["lat"], a["lon"], pts_df.lat.values, pts_df.lon.values) <= NEAR_KM].area_id.tolist()
        pool = dnamed[dnamed.area_id.isin(near)]
        if pool.empty:
            continue
        distinctive = [w for w in nn(a["name"]).split() if w not in GENERIC]
        if not distinctive or len("".join(distinctive)) < 3:
            continue                                                 # 'The Residences' alone is not evidence
        best = process.extractOne(nn(a["name"]), pool.key.tolist(), scorer=fuzz.token_set_ratio)
        if best and best[1] >= 85:
            d = pool.iloc[best[2]]
            if digits(a["name"]) and digits(d.name_en) and set(digits(a["name"])) != set(digits(d.name_en)):
                continue
            cands.append({"app_project_id": r.app_project_id, "geo_candidate_dld_project": int(d.project_number), "geo_candidate_name": d.name_en,
                          "geo_candidate_area": d.area_name_en, "geo_candidate_name_score": round(best[1], 1)})
    if cands:
        geo = geo.merge(pd.DataFrame(cands), on="app_project_id", how="left")
    geo.to_csv(os.path.join(REF, "project_geo_check_v1.csv"), index=False)
    pd.DataFrame(area_rows).to_csv(os.path.join(REF, "area_points_check_v1.csv"), index=False)

    # project points: matched app project (unless far) -> master community -> area
    far = set(geo[geo.geo_check.str.startswith("far")].app_project_id)
    def project_point(no, area_id, mp):
        pid = proj_app.get(no)
        if pid and pid not in far:
            return (apps[pid]["lat"], apps[pid]["lon"]), "app_project", "project"
        if isinstance(mp, str) and mp in mp_point:
            return mp_point[mp], "master_community_median", "master_community"
        p = area_point.get(int(area_id)) if area_id == area_id else None
        return (p[0], p[1], "area") if p and p[0] else (None, None, None)

    # ---- 4. building matching ----
    bld = pd.DataFrame([{"project_number": d["_id"].get("p"), "building_name_en": d["_id"]["b"], "n_tx": d["n"]}
                        for d in r2.dld_transactions.aggregate([{"$match": {"building_name_en": {"$ne": None}}},
                                                                {"$group": {"_id": {"p": "$project_number", "b": "$building_name_en", "a": "$area_id", "m": "$master_project_en"}, "n": {"$sum": 1}}}],
                                                               allowDiskUse=True)])
    meta = {d["_id"]: d for d in r2.dld_transactions.aggregate([{"$match": {"building_name_en": {"$ne": None}}},
                                                                {"$group": {"_id": "$building_name_en", "a": {"$first": "$area_id"}, "m": {"$first": "$master_project_en"}}}], allowDiskUse=True)}
    bld = bld.groupby(["project_number", "building_name_en"], dropna=False).n_tx.sum().reset_index()
    bld["area_id"] = bld.building_name_en.map(lambda b: meta[b]["a"])
    bld["master"] = bld.building_name_en.map(lambda b: meta[b].get("m"))
    bld["place"] = [LOC.resolve(a, m)[0] for a, m in zip(bld.area_id, bld.master)]
    bld["key"] = bld.building_name_en.map(nn)
    bld["digits"] = bld.building_name_en.map(digits)
    bpts = [project_point(int(p), a, m) if p == p else ((area_point.get(int(a)) or (None,))[0], "area", "area") for p, a, m in zip(bld.project_number, bld.area_id, bld.master)]
    bld["lat"] = [p[0][0] if p and p[0] else np.nan for p in bpts]
    bld["lon"] = [p[0][1] if p and p[0] else np.nan for p in bpts]

    lst = defaultdict(lambda: {"n": 0, "pts": [], "places": Counter(), "names": Counter()})
    for u in st.units.find({"deletedAt": None, "buildingName": {"$nin": [None, ""]}}, {"buildingName": 1, "locationId": 1, "latitude": 1, "longitude": 1}):
        n = nodes.get(str(u.get("locationId"))) or {}
        if n.get("emirateName") != "Dubai":
            continue
        k = nn(u["buildingName"])
        if not k:
            continue
        e = lst[k]
        e["n"] += 1
        e["names"][u["buildingName"].strip()] += 1
        e["places"][LOC.place(u.get("locationId"))] += 1
        if in_dubai(u.get("latitude"), u.get("longitude")):
            e["pts"].append((float(u["latitude"]), float(u["longitude"])))
    for b in st.buildings.find({}, {"name": 1}):                  # app building register (names only)
        k = nn(b.get("name"))
        if k and k not in lst:
            lst[k]["names"][b["name"]] += 1
    brow = []
    keys = bld.key.tolist()
    for k, e in lst.items():
        name = e["names"].most_common(1)[0][0]
        place = e["places"].most_common(1)[0][0] if e["places"] else None
        pt = med_point(e["pts"])[:2] if e["pts"] else None
        top = process.extract(k, keys, scorer=fuzz.token_sort_ratio, limit=15, score_cutoff=80)
        best = None
        for _, s, j in top:
            b = bld.iloc[j]
            if set(digits(name)) != set(b.digits):
                continue                                                  # 'Tower 2' vs 'Tower 3' are different buildings
            same_place = place is not None and place == b.place
            dist = float(hav(pt[0], pt[1], b.lat, b.lon)) if (pt and b.lat == b.lat) else None
            near = dist is not None and dist <= 3.0
            conf = (0.75 if s >= 95 else 0.6 if s >= 88 else 0.45) + 0.15 * same_place + 0.10 * near - (0.15 if dist is not None and dist > 8 else 0)
            cand = (round(min(conf, 0.99), 2), s, same_place, dist, b)
            if best is None or cand[:2] > best[:2]:
                best = cand
        row = {"app_building_key": k, "app_building_name": name, "app_listings": e["n"], "app_place": place,
               "app_lat": round(pt[0], 5) if pt else None, "app_lon": round(pt[1], 5) if pt else None,
               "dld_building_name_en": None, "dld_project_number": None, "dld_project_name_en": None, "name_score": None,
               "same_place": None, "dist_km": None, "confidence": 0.0, "method": "unmatched", "needs_review": True}
        if best:
            c, s, sp, dist, b = best
            no = int(b.project_number) if b.project_number == b.project_number else None
            row.update(dld_building_name_en=b.building_name_en, dld_project_number=no,
                       dld_project_name_en=dp_by_no.name_en.get(no) if no in dp_by_no.index else None, name_score=round(s, 1),
                       same_place=sp, dist_km=round(dist, 2) if dist is not None else None, confidence=c,
                       method="matched" if c >= 0.8 else "candidate", needs_review=c < 0.85)
        brow.append(row)
    bx = pd.DataFrame(brow).sort_values("app_listings", ascending=False)
    bx.to_csv(os.path.join(REF, "building_crosswalk_v1.csv"), index=False)
    bx[bx.method == "candidate"].to_csv(os.path.join(REF, "building_crosswalk_v1_REVIEW.csv"), index=False)

    # ---- 5. the Dubai location tree ----
    a_node = {aid: (n, c) for aid, (n, c) in LOC.area.items()}
    tree = [{"loc_id": "emirate:dubai", "level": "emirate", "parent": None, "display_name": "Dubai", "dld_name": "Dubai"}]
    sales = Counter()
    for d in r2.dld_transactions.aggregate([{"$match": {"trans_group_en": "Sales", "instance_date": {"$gte": pd.Timestamp("2025-01-01").to_pydatetime()}}},
                                            {"$group": {"_id": "$project_number", "n": {"$sum": 1}}}]):
        if d["_id"] is not None:
            sales[int(d["_id"])] = d["n"]
    top_mp = {}                                                   # the area's biggest master community by DLD sales
    for r in x1[x1.level == "master_project"].sort_values("dld_sales_2025p", ascending=False).itertuples():
        top_mp.setdefault(int(r.dld_area_id), (r.dld_name, r.node_name if r.confidence >= 0.75 and isinstance(r.node_name, str) else plausible(r.dld_name)))
    for aid, nm in sorted(area_name.items()):
        node, conf = a_node.get(aid, (None, 0))
        base = nodes[node]["name"] if node and conf >= 0.75 and node in nodes else plausible(nm)
        mpn = top_mp.get(aid, (None, None))[1]
        shown = f"{base} ({mpn})" if mpn and key(mpn) not in key(base) and key(base) not in key(mpn) else base
        pt, src, _ = area_point.get(aid, (None, None, None))
        tree.append({"loc_id": f"area:{aid}", "level": "dld_area", "parent": "emirate:dubai", "dld_area_id": aid, "dld_name": nm,
                     "display_name": shown,
                     "app_node_id": node if conf >= 0.75 else None, "lat": pt[0] if pt else None, "lon": pt[1] if pt else None,
                     "coord_source": src, "coord_precision": "area" if pt else None})
    mp_area = dp.dropna(subset=["master_project_en"]).groupby("master_project_en").area_id.agg(lambda s: Counter(s).most_common(1)[0][0])
    for r in x1[x1.level == "master_project"].itertuples():      # master communities seen only in transactions
        if r.dld_name not in mp_area.index:
            mp_area.loc[r.dld_name] = int(r.dld_area_id)
    for mp, aid in mp_area.items():
        node, conf = LOC.master.get(mp, (None, 0))
        pt = mp_point.get(mp)
        tree.append({"loc_id": f"mp:{key(mp)}", "level": "master_community", "parent": f"area:{aid}", "dld_area_id": int(aid), "dld_name": mp,
                     "display_name": nodes[node]["name"] if node and conf >= 0.75 and node in nodes else plausible(mp),
                     "app_node_id": node if conf >= 0.75 else None, "lat": pt[0] if pt else None, "lon": pt[1] if pt else None,
                     "coord_source": "master_community_median" if pt else None, "coord_precision": "master_community" if pt else None})
    app_name = dict(zip(acc.dld_project_number.astype(int), acc.app_project_name))
    for d in dp.itertuples():
        parent = f"mp:{key(d.master_project_en)}" if isinstance(d.master_project_en, str) and d.master_project_en in mp_area.index else f"area:{d.area_id}"
        pt, src, prec = project_point(int(d.project_number), d.area_id, d.master_project_en)
        tree.append({"loc_id": f"proj:{d.project_number}", "level": "project", "parent": parent, "dld_area_id": int(d.area_id),
                     "dld_project_number": int(d.project_number), "dld_name": d.name_en,
                     "display_name": app_name.get(int(d.project_number)) or plausible(d.name_en) or f"DLD project {d.project_number}",
                     "app_project_id": proj_app.get(int(d.project_number)), "lat": pt[0] if pt else None, "lon": pt[1] if pt else None,
                     "coord_source": src, "coord_precision": prec, "dld_status": d.project_status, "dld_sales_2025p": sales.get(int(d.project_number), 0)})
    app_b = bx[bx.method == "matched"].groupby(["dld_project_number", "dld_building_name_en"]).app_building_name.first().to_dict()
    for b in bld.itertuples():
        no = int(b.project_number) if b.project_number == b.project_number else None
        parent = f"proj:{no}" if no is not None and no in dp_by_no.index else f"area:{int(b.area_id)}"
        tree.append({"loc_id": f"bld:{no}:{key(b.building_name_en)}", "level": "building", "parent": parent, "dld_area_id": int(b.area_id),
                     "dld_project_number": no, "dld_name": b.building_name_en,
                     "display_name": app_b.get((no, b.building_name_en)) or plausible(b.building_name_en),
                     "lat": b.lat if b.lat == b.lat else None, "lon": b.lon if b.lon == b.lon else None,
                     "coord_source": "inherited_from_project" if b.lat == b.lat else None, "coord_precision": "project_or_coarser" if b.lat == b.lat else None,
                     "dld_tx_count": int(b.n_tx)})
    T = pd.DataFrame(tree).drop_duplicates("loc_id")
    os.makedirs(os.path.join(ROOT, "data", "udl"), exist_ok=True)
    T.to_parquet(os.path.join(ROOT, "data", "udl", "dubai_location_tree.parquet"), index=False)
    for app in ("staging", "mock"):
        db = cli[f"truestates_udl__{app}"]
        db.hub_location.drop()
        ints = {"dld_area_id", "dld_project_number", "dld_sales_2025p", "dld_tx_count"}
        clean = lambda k, v: None if (isinstance(v, float) and v != v) else (int(v) if k in ints and isinstance(v, float) else v)
        db.hub_location.insert_many([{k: clean(k, v) for k, v in r.items()} | {"_id": r["loc_id"]} for r in T.to_dict("records")])
        db.hub_location.create_index("parent")
        db.hub_location.create_index("level")

    # ---- summary ----
    g = geo[geo.x2_method.isin(["matched", "reviewed", "reviewed_remap"])]
    ar = pd.DataFrame(area_rows)
    summary = {
        "app_projects_with_dubai_coords": len(apps),
        "area_points": {"dld_areas": len(area_name), "from_app_projects_median": sum(1 for v in area_point.values() if v[1] == "app_projects_median"),
                        "from_inhouse_file": sum(1 for v in area_point.values() if v[1] == "inhouse_area_file"),
                        "from_app_node_centroid": sum(1 for v in area_point.values() if v[1] == "app_node_centroid"),
                        "none": sum(1 for v in area_point.values() if not v[0]),
                        "inhouse_points_compared": int(ar.inhouse_vs_consensus_km.notna().sum()),
                        "inhouse_points_suspect": int(ar.inhouse_point_suspect.sum()),
                        "inhouse_vs_consensus_median_km": float(ar.inhouse_vs_consensus_km.median()) if ar.inhouse_vs_consensus_km.notna().any() else None},
        "project_geo_check": {"matched_projects": len(g), **g.geo_check.value_counts().to_dict(),
                              "candidates_geo": geo[geo.x2_method == "candidate"].geo_check.value_counts().to_dict(),
                              "median_dist_km_ok": float(g[g.geo_check == "ok"].dist_to_area_km.median()) if (g.geo_check == "ok").any() else None,
                              "geo_candidates_for_unmatched": int(geo.get("geo_candidate_dld_project", pd.Series(dtype=float)).notna().sum())},
        "buildings": {"app_buildings_dubai": len(bx), "listings_covered": int(bx.app_listings.sum()), **bx.method.value_counts().to_dict(),
                      "listings_linked_to_dld_building": int(bx[bx.method == "matched"].app_listings.sum()),
                      "dld_buildings_named": len(bld)},
        "tree": T.level.value_counts().to_dict(),
        "tree_with_coords": T[T.lat.notna()].level.value_counts().to_dict(),
    }
    # developer links (X3) backed by at least one location-confirmed project
    x3 = pd.read_csv(os.path.join(REF, "developer_crosswalk_v1.csv"))
    ok_proj = set(g[g.geo_check == "ok"].dld_project_number.dropna().astype(int))
    dev_ok = set(int(x) for x in dp[dp.project_number.isin(ok_proj)].developer_number.dropna())
    linked = x3[x3.method != "unmatched"]
    summary["developers"] = {"app_developers_linked": int(linked.app_developer_id.nunique()),
                             "with_a_location_confirmed_project": int(linked[linked.dld_developer_number.astype(float).astype("Int64").isin(dev_ok)].app_developer_id.nunique())}
    json.dump(summary, open(os.path.join(ROOT, "data", "profile", "location_tree_v1.json"), "w"), indent=1, default=str)
    print(json.dumps(summary, indent=1, default=str))


if __name__ == "__main__":
    main()
