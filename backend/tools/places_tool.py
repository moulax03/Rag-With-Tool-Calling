import os
import re
import requests
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("GEOAPIFY_API_KEY")


# =========================
# STEP 1: CLEAN LOCATION ✅
# =========================
def extract_location(query: str) -> str:
    query = query.lower()

    # ✅ detect "in" keyword (IMPORTANT ✅)
    if " in " in query:
        query = query.split(" in ")[-1]

    elif "near" in query:
        query = query.split("near")[-1]

    query = re.sub(
        r"\b(mens?|boys|hostel|restaurant|hotel|list|find|show|around|nearby)\b",
        "",
        query
    )

    query = re.sub(r"'s\b", "", query)
    query = re.sub(r"\bs\b", "", query)
    query = re.sub(r"[^a-zA-Z0-9\s]", "", query)

    return query.strip()


# =========================
# STEP 2: CATEGORY ✅
# =========================
def get_category(query: str) -> str:
    query = query.lower()

    if "hostel" in query:
        return "accommodation.hostel"
    elif "restaurant" in query:
        return "catering.restaurant"
    elif "hotel" in query:
        return "accommodation.hotel"
    else:
        return "accommodation"


# =========================
# STEP 3: GET COORDS ✅
# =========================
def get_coords(location: str):
    url = "https://api.geoapify.com/v1/geocode/search"

    # ✅ If no clear city → default Hyderabad
    if not location:
        location = "hyderabad"

    params = {
        "text": location,
        "apiKey": API_KEY
    }

    response = requests.get(url, params=params)
    data = response.json()

    features = data.get("features", [])

    if not features:
        return None, None

    coords = features[0]["geometry"]["coordinates"]

    return coords[1], coords[0]


# =========================
# STEP 4: MAIN TOOL ✅
# =========================
def places_tool(query: str) -> str:
    try:
        location = extract_location(query)
        category = get_category(query)

        print("📍 Clean Location:", location)

        if not location:
            return "❌ Could not detect location"

        # ✅ Get coordinates
        lat, lon = get_coords(location)

        if not lat or not lon:
            return f"❌ Could not find location '{location}'"

        print("📍 Coordinates:", lat, lon)

        url = "https://api.geoapify.com/v2/places"

        params = {
            "categories": category,
            "filter": f"circle:{lon},{lat},3000",
            "bias": f"proximity:{lon},{lat}",
            "limit": 5,
            "apiKey": API_KEY
        }

        # ✅ PRIMARY REQUEST
        response = requests.get(url, params=params)
        data = response.json()
        features = data.get("features", [])

        # ✅ ✅ ✅ FALLBACK LOGIC (YOU ASKED THIS)
        if not features:
            print("⚠️ No results → trying fallback search")

            params["categories"] = "accommodation"

            response = requests.get(url, params=params)
            data = response.json()
            features = data.get("features", [])

        # ✅ FINAL CHECK
        if not features:
            return "❌ No nearby places found"

        results = []

        for i, place in enumerate(features, 1):
            props = place.get("properties", {})

            name = props.get("name", "Unknown")
            address = props.get("formatted", "No address")

            results.append(f"{i}. 📍 {name}\n   {address}")

        return "✅ Nearby Results:\n\n" + "\n\n".join(results)

    except Exception as e:
        return f"Places error: {str(e)}"