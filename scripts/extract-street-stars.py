"""Pack navigable bright-star observations from d3-celestial's stars.6.json."""
import json
import sys
from pathlib import Path

source, destination=map(Path,sys.argv[1:])
rows=[]
for item in json.loads(source.read_text())["features"]:
    ra,dec=item["geometry"]["coordinates"]
    visual=item["properties"]["mag"]
    if visual <= 5.2 and dec >= -56:
        rows.append([item["id"],round(ra,4),round(dec,4),round(visual,2)])
rows.sort()
destination.write_text(json.dumps(rows,separators=(",",":"))+"\n")
