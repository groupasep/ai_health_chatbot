import requests
import math

def haversine(lat1, lon1, lat2, lon2):
    R = 6371.0
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) * 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) * 2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return round(R * c, 2)

def get_nearby_hospitals(lat, lon):
    """
    Get nearby hospitals using OpenStreetMap Overpass API.
    If Overpass fails, return fallback hospitals.
    """
    fallback_hospitals = [
        {"name": "Government Hospital Pune", "distance": "2 km"},
        {"name": "Sahyadri Hospital", "distance": "3.5 km"},
        {"name": "Ruby Hall Clinic", "distance": "5 km"}
    ]

    try:
        overpass_url = "https://overpass-api.de/api/interpreter"
        query = f"""
        [out:json];
        (
          node["amenity"="hospital"](around:5000,{lat},{lon});
          way["amenity"="hospital"](around:5000,{lat},{lon});
          relation["amenity"="hospital"](around:5000,{lat},{lon});
        );
        out center;
        """
        response = requests.get(overpass_url, params={"data": query}, timeout=15)
        data = response.json()

        hospitals = []
        for el in data.get("elements", []):
            name = el.get("tags", {}).get("name", "Unnamed Hospital")
            h_lat = el.get("lat") or el.get("center", {}).get("lat") or lat
            h_lon = el.get("lon") or el.get("center", {}).get("lon") or lon
            distance_km = haversine(lat, lon, h_lat, h_lon)
            hospitals.append({"name": name, "distance": f"{distance_km} km"})

        if not hospitals:
            hospitals = fallback_hospitals

        return hospitals[:10]

    except Exception as e:
        # fallback if any error
        return fallback_hospitals