"""Keep only mapped civil geometry and non-identifying material hints from OSM XML."""
import argparse
import gzip
import hashlib
import json
import math
import xml.etree.ElementTree as ET
from pathlib import Path

ORIGIN = (129.211, 35.832)
METRES = (111320 * math.cos(math.radians(ORIGIN[1])), 111132)
SOURCE_TAGS = {
    "building", "building:levels", "roof:shape", "highway", "surface",
    "historic", "tomb", "leisure", "landuse", "natural", "barrier",
    "bridge", "tunnel", "width", "man_made", "amenity",
}
ROADS = {"primary", "secondary", "tertiary", "residential", "unclassified", "living_street",
         "pedestrian", "service", "footway", "cycleway", "path", "steps"}
POINTS = {"tree", "tomb"}

def projection(lat, lon):
    return [round((lon - ORIGIN[0]) * METRES[0], 2), round((lat - ORIGIN[1]) * METRES[1], 2)]

def tag_subset(element):
    return {node.get("k"): node.get("v") for node in element.findall("tag")
            if node.get("k") in SOURCE_TAGS}

def parse(inputs):
    accepted = {}
    trees = {}
    provenance = []
    for path in inputs:
        data = path.read_bytes()
        root = ET.fromstring(data)
        if root.tag != "osm" or root.find("bounds") is None:
            raise ValueError(f"Expected complete OSM map response: {path}")
        bounds = root.find("bounds").attrib
        provenance.append({"bbox": [float(bounds[k]) for k in ("minlon","minlat","maxlon","maxlat")],
                           "sha256": hashlib.sha256(data).hexdigest(),
                           "minTimestamp": min((item.attrib["timestamp"] for item in root
                                                if "timestamp" in item.attrib), default=None),
                           "maxTimestamp": max((item.attrib["timestamp"] for item in root
                                                if "timestamp" in item.attrib), default=None)})
        ns = {}
        for node in root.findall("node"):
            ident = int(node.get("id"))
            xy = projection(float(node.get("lat")), float(node.get("lon")))
            ns[ident] = xy
            tags = tag_subset(node)
            if tags.get("natural") == "tree" or tags.get("historic") == "tomb":
                trees[ident] = [ident, xy, tags]
        for way in root.findall("way"):
            ident = int(way.get("id"))
            tags = tag_subset(way)
            if not (tags.get("building") not in {None,"no"} or tags.get("highway") in ROADS
                    or tags.get("barrier") in {"wall","retaining_wall","city_wall"}
                    or tags.get("historic") == "tomb"
                    or tags.get("leisure") in {"park","garden","pitch"}
                    or tags.get("landuse") in {"grass","meadow","forest"}):
                continue
            refs = [int(n.get("ref")) for n in way.findall("nd")]
            if len(refs) < 2 or any(n not in ns for n in refs):
                continue
            accepted[ident] = [ident, [ns[n] for n in refs], tags]
    return {"origin":[*ORIGIN], "inputs":provenance, "ways":[accepted[i] for i in sorted(accepted)],
            "points":[trees[i] for i in sorted(trees)]}

if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("output", type=Path)
    cli.add_argument("osm", type=Path, nargs="+")
    args = cli.parse_args()
    snapshot = parse(args.osm)
    args.output.write_bytes(gzip.compress(json.dumps(snapshot, ensure_ascii=False,
                                                       separators=(",",":")).encode(), mtime=0))
    print(f"{len(snapshot['ways'])} ways and {len(snapshot['points'])} mapped civil points")
