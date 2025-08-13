import requests
from datetime import datetime, timedelta
import pytz
# Import the necessary parts from config.py for api.py
from config import PRAYER_ORDER, METHOD_NAMES, MADHAB_OPTIONS 

def fetch_prayer_times(lat, lon, method_id, madhab_school_name): # Renamed args for clarity
    url = (
        f"https://api.aladhan.com/v1/timings"
        f"?latitude={lat}&longitude={lon}"
        f"&method={method_id}&school={madhab_school_name}"
    )
    resp = requests.get(url, timeout=10)
    resp.raise_for_status()
    raw = resp.json()
    print("🛠️ Raw Aladhan response:", raw) # Keep for debugging if needed

    # Keep for debugging if needed
    data = raw["data"]
    print("🔑 Keys in data:", list(data.keys())) 
    print("⏲️ Keys in timings:", list(data["timings"].keys())) 
    print("🌐 Keys in meta:", list(data["meta"].keys())) 

    return data["timings"], data["meta"]["timezone"]


def get_prayer_times(latitude, longitude, timezone_str, method_key, madhab_key):
    # PRAYER_ORDER is imported from config
    

    # Get the actual Aladhan method ID (which is the method_key itself)
    aladhan_method_id = method_key 
   
    aladhan_madhab_name = MADHAB_OPTIONS[madhab_key]

    # Fetch raw prayer times from Aladhan API
    timings_raw, api_timezone = fetch_prayer_times(
        latitude, longitude,
        aladhan_method_id, # Use the integer ID directly
        aladhan_madhab_name # Use the string name (e.g., "Shafi")
    )

    # Convert fetched times to datetime objects in the correct timezone
    prayer_times = {}
    local_tz = pytz.timezone(timezone_str) # Use the timezone passed from the browser/user input
    today = datetime.now(local_tz).date()

    for prayer_name in PRAYER_ORDER:
        time_str = timings_raw.get(prayer_name)
        if time_str:
            # Handle potential (xx) suffix in Maghrib/Isha
            if '(' in time_str:
                time_str = time_str.split('(')[0].strip()

            try:
                # Parse time string without date, then combine with today's date and timezone
                time_obj_naive = datetime.strptime(time_str, "%H:%M").time()
                dt_naive = datetime.combine(today, time_obj_naive)
                # Localize to the *user's* timezone (client-side detected or manually entered)
                dt_aware = local_tz.localize(dt_naive)
                prayer_times[prayer_name] = dt_aware
            except ValueError:
                prayer_times[prayer_name] = time_str # Keep as string if parsing fails

    return prayer_times
