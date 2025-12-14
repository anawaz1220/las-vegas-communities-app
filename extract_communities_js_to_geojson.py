import re
import json
from pathlib import Path

# ==============================
# CONFIG
# ==============================
JS_FILE = "communities-map.js"   # input JS
OUT_GEOJSON = "communities_found.geojson"
OUT_CSV = "communities_found.csv"

# ==============================
# REGEX PATTERNS
# ==============================
# Matches:
# ['/community/eagle-hills/', [ new google.maps.LatLng(36.19,-115.29), ... ]]
BLOCK_PATTERN = re.compile(
    r"\[\s*'(?P<slug>[^']+)'\s*,\s*\[(?P<coords>.*?)\]\s*\]",
    re.DOTALL
)

LATLNG_PATTERN = re.compile(
    r"LatLng\(\s*([-\d.]+)\s*,\s*([-\d.]+)\s*\)"
)

# ==============================
# LOAD JS
# ==============================
js_text = Path(JS_FILE).read_text(encoding="utf-8", errors="ignore")

features = []
csv_rows = []

# ==============================
# PARSE COMMUNITIES
# ==============================
for match in BLOCK_PATTERN.finditer(js_text):
    slug = match.group("slug")
    coords_block = match.group("coords")

    points = []
    for lat, lng in LATLNG_PATTERN.findall(coords_block):
        points.append([float(lng), float(lat)])  # GeoJSON = [lng, lat]

    if len(points) < 3:
        continue  # invalid polygon

    # close polygon if needed
    if points[0] != points[-1]:
        points.append(points[0])

    name_guess = slug.split("/")[-2].replace("-", " ").title()

    feature = {
        "type": "Feature",
        "properties": {
            "name": name_guess,     # will be replaced by PDF name later
            "slug": slug,
            "source": "client_js"
        },
        "geometry": {
            "type": "Polygon",
            "coordinates": [points]
        }
    }

    features.append(feature)

    csv_rows.append({
        "slug": slug,
        "js_name": name_guess,
        "geometry_points": len(points)
    })

# ==============================
# WRITE GEOJSON
# ==============================
geojson = {
    "type": "FeatureCollection",
    "features": features
}

with open(OUT_GEOJSON, "w", encoding="utf-8") as f:
    json.dump(geojson, f, indent=2)

# ==============================
# WRITE CSV
# ==============================
with open(OUT_CSV, "w", encoding="utf-8") as f:
    f.write("slug,js_name,geometry_points\n")
    for r in csv_rows:
        f.write(f"{r['slug']},{r['js_name']},{r['geometry_points']}\n")

print(f"✔ Extracted {len(features)} communities")
print(f"✔ GeoJSON written to {OUT_GEOJSON}")
print(f"✔ CSV written to {OUT_CSV}")
