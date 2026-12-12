"""Resolve DLD records to app location nodes with reference/location_crosswalk_v1.csv (X1, D-029).

Rule (methods M11): master_project_en mapping if its confidence >= min_conf, else the area_id mapping.
Same-place nodes: the app's location tree has twins (a DLD-named node and a marketing node for one place, e.g.
"Al Barsha South Fourth" / "Jumeirah Village Circle"). X1 records them as node_id / twin_node_id; they are grouped
and every group is represented by the node the app's projects are tagged to (the twin). Deterministic: CSV only.
"""
import csv
import os
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
X1 = os.path.join(ROOT, "reference", "location_crosswalk_v1.csv")
MIN_CONF = 0.75


class Locations:
    def __init__(self, path=X1, min_conf=MIN_CONF):
        rows = list(csv.DictReader(open(path)))
        self.min_conf = min_conf
        self.area = {int(r["dld_area_id"]): (r["node_id"], float(r["confidence"])) for r in rows if r["level"] == "area" and r["node_id"]}
        self.master = {r["dld_name"]: (r["node_id"], float(r["confidence"])) for r in rows if r["level"] == "master_project" and r["node_id"]}
        self.name = {r["node_id"]: r["node_name"] for r in rows if r["node_id"]}
        self.name.update({r["twin_node_id"]: r["twin_node_name"] for r in rows if r.get("twin_node_id")})
        parent = {}

        def find(x):
            parent.setdefault(x, x)
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        twin_votes = Counter()
        for r in rows:
            if r.get("twin_node_id") and r["node_id"]:
                parent[find(r["node_id"])] = find(r["twin_node_id"])
                twin_votes[r["twin_node_id"]] += 1
        groups = {}
        for x in list(parent):
            groups.setdefault(find(x), set()).add(x)
        self._rep = {}
        for members in groups.values():
            rep = max(sorted(members), key=lambda m: twin_votes[m])
            for m in members:
                self._rep[m] = rep
        self.groups = {self._rep[next(iter(g))]: g for g in groups.values()}

    def attach_tree(self, nodes):
        """give the resolver the app's location tree (locationnodes docs with level + ancestors) so any app node can be
        rolled up to its community before comparing with DLD (X1 answers at community level)"""
        nodes = {str(n["_id"]): n for n in nodes}
        self._level = {i: n.get("level") for i, n in nodes.items()}
        self._community = {}
        for i, n in nodes.items():
            if n.get("level") == "community":
                self._community[i] = i
            else:
                anc = [str(a) for a in (n.get("ancestors") or [])]
                c = next((a for a in reversed(anc) if nodes.get(a, {}).get("level") == "community"), None)
                self._community[i] = c or i
        return self

    def place(self, node_id):
        """canonical place of ANY app location node: roll up to community (needs attach_tree), then twin group"""
        if node_id is None:
            return None
        node_id = str(node_id)
        return self.rep(getattr(self, "_community", {}).get(node_id, node_id))

    def level(self, node_id):
        return getattr(self, "_level", {}).get(str(node_id)) if node_id is not None else None

    def rep(self, node_id):
        """canonical node for a place (identity for nodes without a twin)"""
        node_id = str(node_id) if node_id is not None else None
        return self._rep.get(node_id, node_id)

    def same_place(self, a, b):
        return a is not None and b is not None and self.rep(a) == self.rep(b)

    def resolve(self, area_id=None, master_project_en=None, min_conf=None):
        """(canonical node id | None, confidence, 'master_project' | 'area' | None)"""
        mc = self.min_conf if min_conf is None else min_conf
        m = self.master.get(master_project_en) if master_project_en else None
        if m and m[1] >= mc:
            return self.rep(m[0]), m[1], "master_project"
        try:
            a = self.area.get(int(area_id)) if area_id is not None and area_id == area_id else None
        except (TypeError, ValueError):
            a = None
        if a and a[1] >= mc:
            return self.rep(a[0]), a[1], "area"
        return None, 0.0, None
