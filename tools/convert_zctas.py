"""Build the bundled ZIP-prefix index from the 2020 Census 1:500,000 ZCTA file.

Requires pyshp. Place cb_2020_us_zcta520_500k.zip in .tmp/zcta.zip.
"""
from collections import defaultdict
import json
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

import shapefile


def rounded(coords):
    if isinstance(coords[0], (int, float)):
        return [round(value, 5) for value in coords]
    return [rounded(part) for part in coords]


root = Path(__file__).resolve().parents[1]
groups = defaultdict(dict)
with shapefile.Reader(str(root / ".tmp/zcta.zip")) as reader:
    for row in reader.iterShapeRecords(fields=["ZCTA5CE20"]):
        zipcode = row.record[0]
        geometry = row.shape.__geo_interface__
        geometry["coordinates"] = rounded(geometry["coordinates"])
        groups[zipcode[:3]][zipcode] = geometry

with ZipFile(root / "src/ziptrend/assets/zcta2020.zip", "w", ZIP_DEFLATED) as archive:
    for prefix, shapes in sorted(groups.items()):
        archive.writestr(prefix, json.dumps(shapes, separators=(",", ":")))
