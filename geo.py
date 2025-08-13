import requests
import geocoder
import os
from dotenv import load_dotenv

load_dotenv() # Ensure .env is loaded for any potential API keys in geo.py

# This function will directly make the API call without Streamlit's caching
def get_location_by_ip():
    try:
        # Using ipinfo.io for IP-based geolocation (often more reliable than free geocoder's direct IP)
        # You might need an API key for ipinfo.io for higher limits, but it often works for basic use.
        # Alternatively, you can try: g = geocoder.ip('me')
        response = requests.get('https://ipinfo.io/json')
        response.raise_for_status() # Raise an HTTPError for bad responses (4xx or 5xx)
        data = response.json()
        loc_str = data.get('loc') # "latitude,longitude"
        if loc_str:
            latitude, longitude = map(float, loc_str.split(','))
            city = data.get('city')
            region = data.get('region')
            country = data.get('country')
            timezone = data.get('timezone')
            return latitude, longitude, city, region, country, timezone
        return None, None, None, None, None, None
    except requests.exceptions.RequestException as e:
        print(f"Error getting location by IP: {e}")
        return None, None, None, None, None, None

def get_location_by_lat_lon(latitude, longitude):
    try:
        # Using geocoder for reverse geocoding to get city/region from lat/lon
        g = geocoder.arcgis([latitude, longitude], method='reverse')
        if g.ok:
            return g.city, g.state, g.country, g.timezone
        return None, None, None, None
    except Exception as e:
        print(f"Error getting location by lat/lon: {e}")
        return None, None, None, None

# This function is specifically for a client-side browser API call,
# which we handle in script.js for the Flask app.
# It's kept here just as a placeholder if you ever needed a server-side equivalent,
# but for browser geolocation, the JS in index.html and script.js handles it.
def get_browser_location():
    # This function is typically handled client-side in Flask apps via JavaScript.
    # It's included here for completeness but won't be called directly by Flask server for client browser GPS.
    return None, None, None, None # latitude, longitude, city, timezone
