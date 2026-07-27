import requests


def geocode_location(location):
    """
    Converts a text location into (latitude, longitude) using
    OpenStreetMap's free Nominatim service. Returns (None, None) on failure.
    """
    try:
        response = requests.get(
            'https://nominatim.openstreetmap.org/search',
            params={'q': location, 'format': 'json', 'limit': 1},
            headers={'User-Agent': 'WeConnect-App'},
            timeout=5
        )
        results = response.json()
        if results:
            return float(results[0]['lat']), float(results[0]['lon'])
    except Exception:
        pass
    return None, None