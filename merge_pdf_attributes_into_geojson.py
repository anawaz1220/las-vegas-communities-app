import json

INPUT_GEOJSON = "communities_found.geojson"
OUTPUT_GEOJSON = "final_communities.geojson"

# -----------------------------
# VERIFIED PDF → JS MAPPING
# -----------------------------
PDF_TO_JS = {
    "Anthem Country Club": "anthem-country-club",
    "Ascaya": "ascaya",
    "Ascension": "ascension",
    "Canyon Gate Country Club": "canyon-gate",
    "Eagle Hills": "eagle-hills",
    "Hillsboro": "hillsboro-heights",
    "MacDonald Highlands": "macdonald-highlands",
    "Mesa Ridge": "mesa-ridge",
    "One Queensridge Place": "one-queensridge-place",
    "Queensridge": "canyon-ridge",
    "Red Rock Country Club": "red-rock-country-club",
    "Reverence": "reverence",
    "Roma Hills": "roma-hills",
    "Seven Hills": "seven-hills-rapallo",
    "Southern Highlands Estates": "southern-highlands",
    "SouthShore": "southshore-country-club-at-lake-las-vegas",
    "Spanish Hills": "spanish-hills",
    "Spanish Trail": "spanish-trail",
    "Summit Club": "the-summit",
    "Ten Oaks": "ten-oaks",
    "The Palisades": "the-palisades",
    "The Ridges": "the-ridges",
    "Tournament Hills": "tournament-hills"
}

# Reverse lookup: js → pdf
JS_TO_PDF = {v: k for k, v in PDF_TO_JS.items()}

# -----------------------------
# PDF METADATA (keyed by PDF NAME)
# -----------------------------
PDF_METADATA = {

    "The Ridges": {
        "city_master_plan": "Summerlin South",
        "type": "Ultra-luxury guard gated + golf",
        "approx_homes": "~800",
        "hoa": "The Ridges Association + Summerlin South",
        "notes": "Bear’s Best golf course, Club Ridges fitness, strong luxury anchor."
    },

    "Summit Club": {
        "city_master_plan": "Summerlin South",
        "type": "Double-guard-gated private golf club community",
        "approx_homes": "~150 custom homesites + club residences",
        "hoa": "Summit Club Community Association",
        "notes": "Discovery Land Co.; extreme exclusivity, private course, club, F&B, experiences."
    },

    "Red Rock Country Club": {
        "city_master_plan": "Summerlin West",
        "type": "Guard gated + golf (East & West gates)",
        "approx_homes": "~1,100",
        "hoa": "Red Rock Country Club HOA + Summerlin",
        "notes": "Two Arnold Palmer courses, strong resale demand, country club lifestyle."
    },

    "Mesa Ridge": {
        "city_master_plan": "Summerlin South (The Mesa)",
        "type": "Luxury guard gated (modern Toll Brothers)",
        "approx_homes": "~320",
        "hoa": "Mesa Ridge HOA + Summerlin South",
        "notes": "Newer product, high-end clubhouse, elevated views, modern architecture."
    },

    "Ascension": {
        "city_master_plan": "Summerlin South",
        "type": "New luxury guard gated (under development)",
        "approx_homes": "~500–600",
        "hoa": "Ascension Master Association + Summerlin",
        "notes": "Newest premier guard-gated in Summerlin; Pulte + Toll Brothers; new construction angle."
    },

    "The Palisades": {
        "city_master_plan": "Summerlin (The Hills South)",
        "type": "Guard gated luxury custom + semi-custom",
        "approx_homes": "~130",
        "hoa": "Palisades HOA + Summerlin North",
        "notes": "Christopher Homes; large lots, mature trees, golf-adjacent."
    },

    "Eagle Hills": {
        "city_master_plan": "Summerlin (The Hills)",
        "type": "Guard gated custom homes",
        "approx_homes": "~375",
        "hoa": "Eagle Hills HOA + Summerlin North",
        "notes": "Tree-lined streets, interior parks, classic Summerlin character."
    },

    "Tournament Hills": {
        "city_master_plan": "Summerlin (TPC Las Vegas area)",
        "type": "Ultra-luxury guard gated",
        "approx_homes": "~130",
        "hoa": "Tournament Hills HOA + Summerlin North",
        "notes": "Custom estates along TPC; one of the original ultra-luxury enclaves."
    },

    "Canyon Gate Country Club": {
        "city_master_plan": "West Las Vegas (adjacent to Summerlin)",
        "type": "Guard gated + golf",
        "approx_homes": "~500–600",
        "hoa": "Canyon Gate Master Association",
        "notes": "Central west location, mature golf course, lower entry price than Ridges/Summit."
    },

    "Reverence": {
        "city_master_plan": "Summerlin West",
        "type": "Partially guard-gated master-planned (Pulte)",
        "approx_homes": "~1,500 total (guarded portion smaller)",
        "hoa": "Reverence HOA + Summerlin West",
        "notes": "Newer construction, mountainside setting, strong views, clubhouse."
    },

    "Queensridge": {
        "city_master_plan": "West Las Vegas / Summerlin-adjacent",
        "type": "Guard gated luxury community",
        "approx_homes": "~800–900",
        "hoa": "Queensridge HOA",
        "notes": "European-inspired aesthetic near Badlands and One Queensridge Place."
    },

    "One Queensridge Place": {
        "city_master_plan": "West Las Vegas / Summerlin area",
        "type": "Luxury guard-gated high-rise towers",
        "approx_homes": "219 units",
        "hoa": "One Queensridge Place HOA",
        "notes": "Valet, concierge, spa, resort pool; Beverly Hills–style luxury towers."
    },

    "MacDonald Highlands": {
        "city_master_plan": "Henderson",
        "type": "Premier guard gated + golf",
        "approx_homes": "~1,000+",
        "hoa": "MacDonald Highlands HOA",
        "notes": "Cliffside Strip views, DragonRidge clubhouse, modern custom homes."
    },

    "Anthem Country Club": {
        "city_master_plan": "Henderson – Anthem",
        "type": "Guard gated + golf",
        "approx_homes": "~1,500",
        "hoa": "Anthem Country Club HOA + Anthem Master",
        "notes": "Strong suburban country club appeal for families and empty nesters."
    },

    "Roma Hills": {
        "city_master_plan": "Henderson (Foothills / MacDonald area)",
        "type": "Guard gated boutique luxury",
        "approx_homes": "~140",
        "hoa": "Roma Hills HOA",
        "notes": "Small hillside community with custom and semi-custom homes."
    },

    "SouthShore": {
        "city_master_plan": "Henderson – Lake Las Vegas",
        "type": "Guard gated + golf + lakefront",
        "approx_homes": "~600–800",
        "hoa": "SouthShore HOA + Lake Las Vegas Master",
        "notes": "Jack Nicklaus course, marina access, strong resort lifestyle."
    },

    "Seven Hills": {
        "city_master_plan": "Henderson – Seven Hills",
        "type": "Multiple guard-gated enclaves",
        "approx_homes": "Several hundred (guarded pockets)",
        "hoa": "Individual enclave HOAs + Seven Hills Master",
        "notes": "Hillside living near Rio Secco golf course with Strip views."
    },

    "Spanish Trail": {
        "city_master_plan": "Southwest Las Vegas",
        "type": "Guard gated + golf",
        "approx_homes": "~1,200+",
        "hoa": "Spanish Trail Master Association",
        "notes": "One of Las Vegas’ original guard-gated golf communities."
    },

    "Spanish Hills": {
        "city_master_plan": "Southwest Las Vegas",
        "type": "Guard gated custom estates",
        "approx_homes": "~275–300",
        "hoa": "Spanish Hills HOA",
        "notes": "Elevated hillside estates with Strip views."
    },

    "Ten Oaks": {
        "city_master_plan": "Central West Las Vegas",
        "type": "Guard gated custom estate community",
        "approx_homes": "~70–80",
        "hoa": "Ten Oaks HOA",
        "notes": "Hidden gem with mature landscaping and large lots."
    },

    "Hillsboro": {
        "city_master_plan": "Henderson – Green Valley",
        "type": "Guard gated estate community",
        "approx_homes": "~100–150",
        "hoa": "Hillsboro Community Association",
        "notes": "Tree-lined streets, large lots, classic Green Valley luxury."
    },

    "Ascaya": {
        "city_master_plan": "Henderson (mountainside)",
        "type": "Ultra-luxury guard gated custom",
        "approx_homes": "300–400+",
        "hoa": "Ascaya HOA",
        "notes": "Extreme elevation, modern architecture, iconic clubhouse and views."
    },

    "Southern Highlands Estates": {
        "city_master_plan": "South Las Vegas – Southern Highlands",
        "type": "24-hour guard gated + golf",
        "approx_homes": "~300+",
        "hoa": "Southern Highlands Estates HOA + Southern Highlands Master",
        "notes": "Southern Highlands Golf Club; double-gated ultra-luxury enclaves."
    }
}

# -----------------------------
# LOAD GEOJSON
# -----------------------------
with open(INPUT_GEOJSON, "r", encoding="utf-8") as f:
    geojson = json.load(f)

matched_count = 0

# -----------------------------
# UPDATE FEATURES
# -----------------------------
for feature in geojson["features"]:
    props = feature["properties"]
    raw_js = props.get("js_name") or props.get("slug") or ""
    js_slug = raw_js.strip("/").split("/")[-1]

    if js_slug in JS_TO_PDF:
        pdf_name = JS_TO_PDF[js_slug]
        meta = PDF_METADATA.get(pdf_name, {})

        props.clear()
        props.update({
            "js_name": js_slug,
            "pdf_name": pdf_name,
            "city_master_plan": meta.get("city_master_plan"),
            "type": meta.get("type"),
            "approx_homes": meta.get("approx_homes"),
            "hoa": meta.get("hoa"),
            "notes": meta.get("notes"),
            "status": "matched"
        })
        matched_count += 1
    else:
        props.clear()
        props.update({
            "js_name": js_slug,
            "pdf_name": None,
            "type": None,
            "approx_homes": None,
            "hoa": None,
            "notes": None,
            "status": "unmatched"
        })


# -----------------------------
# SAVE OUTPUT
# -----------------------------
with open(OUTPUT_GEOJSON, "w", encoding="utf-8") as f:
    json.dump(geojson, f, indent=2)

print(f"Done. Matched communities: {matched_count} / 23")
