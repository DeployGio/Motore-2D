import json, sys
from collections import defaultdict
from shapely.geometry import shape, mapping
from shapely.ops import unary_union
from shapely.geometry import Polygon, MultiPolygon
from shapely.geometry.polygon import orient
def cw(g):
    # d3-geo vuole l'anello esterno in senso orario, se no colora tutto il resto del globo
    if isinstance(g, Polygon): return orient(g, sign=-1.0)
    if isinstance(g, MultiPolygon): return MultiPolygon([orient(x, sign=-1.0) for x in g.geoms])
    return g
src, out = sys.argv[1], sys.argv[2]
d = json.load(open(src))
by = defaultdict(list)
for f in d["features"]:
    by[f["properties"]["admin"]].append(f)
FIX = {"Apulia": "Puglia", "Sicily": "Sicilia"}
feats = []
def rnd(g):
    def r(c):
        if isinstance(c[0], (int, float)): return [round(c[0], 3), round(c[1], 3)]
        return [r(x) for x in c]
    m = mapping(g); return {"type": m["type"], "coordinates": r(m["coordinates"])}
for adm, fs in by.items():
    regs = [f["properties"].get("region") or "" for f in fs]
    nreg = len(set(r for r in regs if r))
    group = adm in {"Italy", "France", "Spain"} and nreg >= 3
    groups = defaultdict(list)
    for f in fs:
        p = f["properties"]
        key = (p.get("region") if group else None) or p.get("name_it") or p.get("name") or "?"
        groups[key].append(shape(f["geometry"]).buffer(0))
    for name, gs in groups.items():
        g = cw(unary_union(gs).simplify(0.02, preserve_topology=True))
        if g.is_empty or not isinstance(g, (Polygon, MultiPolygon)): continue
        feats.append({"type": "Feature", "properties": {"n": FIX.get(name, name), "c": adm}, "geometry": rnd(g)})
json.dump({"type": "FeatureCollection", "features": feats}, open(out, "w"), ensure_ascii=False, separators=(",", ":"))
print(len(feats))
