import time
import requests
from django.conf import settings

USER_AGENT = "fuel-optimizer-demo/1.0"

def geocode_address(address: str, max_retries=3, backoff_factor=1.5):
    """
    Geocode a free-form US address using Nominatim with retry logic.
    Returns (lat, lon).
    """
    params = {
        "q": address,
        "format": "json",
        "limit": 1,
        "countrycodes": "us",
    }
    headers = {"User-Agent": USER_AGENT}
    url = settings.NOMINATIM_BASE_URL.rstrip("/") + "/search"

    for attempt in range(max_retries):
        try:
            resp = requests.get(url, params=params, headers=headers, timeout=10)
            resp.raise_for_status()
            data = resp.json()
            if not data:
                raise ValueError(f"Could not geocode address: {address}")
            lat = float(data[0]["lat"])
            lon = float(data[0]["lon"])
            # be nice to the free API
            time.sleep(1)
            return lat, lon
        except (requests.RequestException, ValueError) as e:
            if attempt == max_retries - 1:
                raise
            sleep_time = backoff_factor ** attempt
            time.sleep(sleep_time)
