"""Preserve public road centrelines, names and signal nodes from an OSM map XML."""
import argparse, gzip, hashlib, json, math
from pathlib import Path
import xml.etree.ElementTree as ET

ORIGIN = (129.211, 35.832)
MX = 111320 * math.cos(math.radians(ORIGIN[1]))
MY = 111132
CLASSES = set("primary secondary tertiary unclassified residential living_street service pedestrian cycleway footway path track".split())
WAY_TAGS = set("highway name name:en surface width lanes oneway bridge tunnel layer crossing access sidewalk".split())
NODE_TAGS = set("highway name crossing traffic_signals:direction".split())

def tags(node):
    return {t.attrib["k"]:t.attrib["v"] for t in node.findall("tag")}

def source(path):
    raw = path.read_bytes()
    scene = ET.fromstring(raw)
    bbox = scene.find("bounds").attrib
    xy = {}
    signals = []
    for n in scene.findall("node"):
        ident = int(n.attrib["id"])
        x, y = (float(n.attrib["lon"])-ORIGIN[0])*MX, (float(n.attrib["lat"])-ORIGIN[1])*MY
        xy[ident] = (round(x, 3), round(y, 3))
        vals = tags(n)
        if vals.get("highway") == "traffic_signals":
            signals.append([ident, xy[ident], {k:v for k,v in vals.items() if k in NODE_TAGS}])
    roads = []
    for w in scene.findall("way"):
        vals = tags(w)
        if vals.get("highway") not in CLASSES or vals.get("access") in {"private", "no"}:
            continue
        ns = [int(n.attrib["ref"]) for n in w.findall("nd")]
        if len(ns)<2 or any(n not in xy for n in ns):
            continue
        pts = [xy[n] for n in ns]
        if max(pts)[0] == min(pts)[0] and max(pts)[1] == min(pts)[1]:
            continue
        roads.append([int(w.attrib["id"]), {k:v for k,v in vals.items() if k in WAY_TAGS}, ns, pts])
    vals = [bbox[k] for k in ("minlon", "minlat", "maxlon", "maxlat")]
    return {
        "attribution":"© OpenStreetMap contributors", "license":"ODbL-1.0",
        "licenseUrl":"https://www.openstreetmap.org/copyright",
        "source":"https://api.openstreetmap.org/api/0.6/map?bbox="+",".join(vals),
        "rawSha256":hashlib.sha256(raw).hexdigest(), "bbox":list(map(float,vals)), "projectionOrigin":ORIGIN,
        "signalNodes":sorted(signals), "ways":sorted(roads),
    }

if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("osm", type=Path)
    cli.add_argument("output", type=Path)
    a = cli.parse_args()
    data = source(a.osm)
    payload = json.dumps(data, ensure_ascii=False, separators=(",",":")).encode()
    a.output.write_bytes(gzip.compress(payload,mtime=0))
    print(len(data["ways"]), "mapped road and path ways;",len(data["signalNodes"]), "public signal nodes")
