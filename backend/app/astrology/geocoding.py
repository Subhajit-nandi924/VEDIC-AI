"""City & Birthplace Location Search with reliable offline gazetteer + live Open-Meteo geocoding."""
from __future__ import annotations

from typing import Any, Dict, List
import httpx

CURATED_CITIES: List[Dict[str, Any]] = [
    # Bangladesh
    {"city": "Dhaka", "state": "Dhaka Division", "country": "Bangladesh", "latitude": 23.8103, "longitude": 90.4125, "timezone": "Asia/Dhaka"},
    {"city": "Chattogram", "state": "Chattogram Division", "country": "Bangladesh", "latitude": 22.3569, "longitude": 91.7832, "timezone": "Asia/Dhaka"},
    {"city": "Sylhet", "state": "Sylhet Division", "country": "Bangladesh", "latitude": 24.8949, "longitude": 91.8687, "timezone": "Asia/Dhaka"},
    {"city": "Rajshahi", "state": "Rajshahi Division", "country": "Bangladesh", "latitude": 24.3745, "longitude": 88.6042, "timezone": "Asia/Dhaka"},
    {"city": "Khulna", "state": "Khulna Division", "country": "Bangladesh", "latitude": 22.8456, "longitude": 89.5403, "timezone": "Asia/Dhaka"},
    {"city": "Barishal", "state": "Barishal Division", "country": "Bangladesh", "latitude": 22.7010, "longitude": 90.3535, "timezone": "Asia/Dhaka"},
    {"city": "Rangpur", "state": "Rangpur Division", "country": "Bangladesh", "latitude": 25.7439, "longitude": 89.2752, "timezone": "Asia/Dhaka"},
    {"city": "Mymensingh", "state": "Mymensingh Division", "country": "Bangladesh", "latitude": 24.7471, "longitude": 90.4203, "timezone": "Asia/Dhaka"},
    {"city": "Cumilla", "state": "Chattogram Division", "country": "Bangladesh", "latitude": 23.4607, "longitude": 91.1809, "timezone": "Asia/Dhaka"},
    # India
    {"city": "Kolkata", "state": "West Bengal", "country": "India", "latitude": 22.5726, "longitude": 88.3639, "timezone": "Asia/Kolkata"},
    {"city": "Howrah", "state": "West Bengal", "country": "India", "latitude": 22.5958, "longitude": 88.2636, "timezone": "Asia/Kolkata"},
    {"city": "Siliguri", "state": "West Bengal", "country": "India", "latitude": 26.7271, "longitude": 88.3953, "timezone": "Asia/Kolkata"},
    {"city": "Durgapur", "state": "West Bengal", "country": "India", "latitude": 23.5204, "longitude": 87.3119, "timezone": "Asia/Kolkata"},
    {"city": "New Delhi", "state": "Delhi", "country": "India", "latitude": 28.6139, "longitude": 77.2090, "timezone": "Asia/Kolkata"},
    {"city": "Mumbai", "state": "Maharashtra", "country": "India", "latitude": 19.0760, "longitude": 72.8777, "timezone": "Asia/Kolkata"},
    {"city": "Pune", "state": "Maharashtra", "country": "India", "latitude": 18.5204, "longitude": 73.8567, "timezone": "Asia/Kolkata"},
    {"city": "Bengaluru", "state": "Karnataka", "country": "India", "latitude": 12.9716, "longitude": 77.5946, "timezone": "Asia/Kolkata"},
    {"city": "Chennai", "state": "Tamil Nadu", "country": "India", "latitude": 13.0827, "longitude": 80.2707, "timezone": "Asia/Kolkata"},
    {"city": "Hyderabad", "state": "Telangana", "country": "India", "latitude": 17.3850, "longitude": 78.4867, "timezone": "Asia/Kolkata"},
    {"city": "Varanasi", "state": "Uttar Pradesh", "country": "India", "latitude": 25.3176, "longitude": 82.9739, "timezone": "Asia/Kolkata"},
    {"city": "Lucknow", "state": "Uttar Pradesh", "country": "India", "latitude": 26.8467, "longitude": 80.9462, "timezone": "Asia/Kolkata"},
    {"city": "Jaipur", "state": "Rajasthan", "country": "India", "latitude": 26.9124, "longitude": 75.7873, "timezone": "Asia/Kolkata"},
    {"city": "Ahmedabad", "state": "Gujarat", "country": "India", "latitude": 23.0225, "longitude": 72.5714, "timezone": "Asia/Kolkata"},
    {"city": "Patna", "state": "Bihar", "country": "India", "latitude": 25.5941, "longitude": 85.1376, "timezone": "Asia/Kolkata"},
    {"city": "Guwahati", "state": "Assam", "country": "India", "latitude": 26.1445, "longitude": 91.7362, "timezone": "Asia/Kolkata"},
    {"city": "Agartala", "state": "Tripura", "country": "India", "latitude": 23.8315, "longitude": 91.2868, "timezone": "Asia/Kolkata"},
    {"city": "Bhubaneswar", "state": "Odisha", "country": "India", "latitude": 20.2961, "longitude": 85.8245, "timezone": "Asia/Kolkata"},
    {"city": "Kochi", "state": "Kerala", "country": "India", "latitude": 9.9312, "longitude": 76.2673, "timezone": "Asia/Kolkata"},
    {"city": "Chandigarh", "state": "Chandigarh", "country": "India", "latitude": 30.7333, "longitude": 76.7794, "timezone": "Asia/Kolkata"},
    # Global Cities
    {"city": "Kathmandu", "state": "Bagmati", "country": "Nepal", "latitude": 27.7172, "longitude": 85.3240, "timezone": "Asia/Kathmandu"},
    {"city": "London", "state": "England", "country": "United Kingdom", "latitude": 51.5074, "longitude": -0.1278, "timezone": "Europe/London"},
    {"city": "New York", "state": "New York", "country": "United States", "latitude": 40.7128, "longitude": -74.0060, "timezone": "America/New_York"},
    {"city": "Los Angeles", "state": "California", "country": "United States", "latitude": 34.0522, "longitude": -118.2437, "timezone": "America/Los_Angeles"},
    {"city": "Toronto", "state": "Ontario", "country": "Canada", "latitude": 43.6532, "longitude": -79.3832, "timezone": "America/Toronto"},
    {"city": "Dubai", "state": "Dubai", "country": "United Arab Emirates", "latitude": 25.2048, "longitude": 55.2708, "timezone": "Asia/Dubai"},
    {"city": "Singapore", "state": "Singapore", "country": "Singapore", "latitude": 1.3521, "longitude": 103.8198, "timezone": "Asia/Singapore"},
    {"city": "Sydney", "state": "New South Wales", "country": "Australia", "latitude": -33.8688, "longitude": 151.2093, "timezone": "Australia/Sydney"},
    {"city": "Tokyo", "state": "Tokyo", "country": "Japan", "latitude": 35.6762, "longitude": 139.6503, "timezone": "Asia/Tokyo"},
]


def search_locations(query: str, limit: int = 8) -> List[Dict[str, Any]]:
    q = (query or "").strip().lower()
    if not q:
        return CURATED_CITIES[:limit]

    local_matches = [
        c for c in CURATED_CITIES
        if q in c["city"].lower() or q in c["state"].lower() or q in c["country"].lower()
    ]

    if len(local_matches) >= limit:
        return local_matches[:limit]

    # Try live Open-Meteo Geocoding API (free, no key needed, returns exact lat/lon & IANA timezone)
    try:
        resp = httpx.get(
            "https://geocoding-api.open-meteo.com/v1/search",
            params={"name": query.strip(), "count": limit, "language": "en", "format": "json"},
            timeout=4.0,
        )
        if resp.status_code == 200:
            data = resp.json()
            seen = {(c["city"].lower(), c["country"].lower()) for c in local_matches}
            for item in data.get("results", []):
                city = item.get("name", "")
                country = item.get("country", "")
                if (city.lower(), country.lower()) in seen:
                    continue
                local_matches.append({
                    "city": city,
                    "state": item.get("admin1", "") or "",
                    "country": country,
                    "latitude": round(float(item["latitude"]), 4),
                    "longitude": round(float(item["longitude"]), 4),
                    "timezone": item.get("timezone") or "UTC",
                })
                seen.add((city.lower(), country.lower()))
    except Exception:
        pass

    return local_matches[:limit]
