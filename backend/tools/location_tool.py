import requests
import re

def clean_location_query(query: str) -> str:
    """
    Remove unwanted words to extract clean location name
    """
    query = query.lower()

    # ✅ remove common phrases
    query = re.sub(r"where is", "", query)
    query = re.sub(r"located", "", query)
    query = re.sub(r"location of", "", query)
    query = re.sub(r"what is the location of", "", query)

    # ✅ remove special characters
    query = re.sub(r"[^a-zA-Z0-9\s]", "", query)

    return query.strip()


def location_tool(query: str) -> str:
    """
    Fetch real-time location using OpenStreetMap Nominatim API
    """

    try:
        # ✅ CLEAN INPUT
        clean_query = clean_location_query(query)

        print(f"🔍 Clean Query: {clean_query}")

        url = "https://nominatim.openstreetmap.org/search"

        params = {
            "q": clean_query,
            "format": "json",
            "limit": 1
        }

        headers = {
            "User-Agent": "enterprise-ai-agent"
        }

        response = requests.get(url, params=params, headers=headers)

        if response.status_code != 200:
            return "Location service unavailable ❌"

        data = response.json()

        if not data:
            return f"No location found for '{clean_query}'"

        result = data[0]

        display_name = result.get("display_name", "Unknown location")
        lat = result.get("lat")
        lon = result.get("lon")

        return f"""📍 Location Found:
{display_name}

Coordinates:
Latitude: {lat}
Longitude: {lon}
"""

    except Exception as e:
        return f"Location error: {str(e)}"