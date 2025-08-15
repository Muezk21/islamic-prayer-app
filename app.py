from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv
import os
from datetime import datetime
import pytz

# CORRECT IMPORTS based on your config.py
from config import (
    METHOD_NAMES, REGION_RECOMMENDATIONS, METHOD_DESCRIPTIONS, PRAYER_ORDER,
    MADHAB_OPTIONS, DEFAULT_METHOD, DEFAULT_MADHAB,
    DEFAULT_LATITUDE, DEFAULT_LONGITUDE, DEFAULT_TIMEZONE
)

# Import your core logic modules
from api import get_prayer_times
from geo import get_location_by_ip # We removed get_location_by_lat_lon and get_browser_location as they are not used directly by app.py for server-side logic

# from notifier import send_sms_notification # Uncomment if you enable Twilio

load_dotenv() # Load environment variables from .env file

app = Flask(__name__)

# --- Routes ---

@app.route('/')
def index():
    # Initial render of the page. No prayer times calculated yet.
    return render_template('index.html',
                           calculation_methods=METHOD_NAMES, # Use METHOD_NAMES directly from config
                           madhab_options=MADHAB_OPTIONS,   # Use MADHAB_OPTIONS directly from config
                           default_method=DEFAULT_METHOD,
                           default_madhab=DEFAULT_MADHAB)

@app.route('/calculate', methods=['POST'])
def calculate_prayer_times():
    data = request.json
    lat = data.get('latitude')
    lon = data.get('longitude')
    method_key = int(data.get('method')) # Ensure it's an int for dict lookup
    madhab_key = int(data.get('madhab')) # Ensure it's an int for dict lookup
    timezone_str = data.get('timezone')

    if not all([lat, lon, method_key is not None, madhab_key is not None, timezone_str]):
        return jsonify({"error": "Missing required data"}), 400

    try:
        # Convert to float
        lat = float(lat)
        lon = float(lon)

        # Get prayer times using the values imported from config.py
        prayer_times = get_prayer_times(
            lat, lon, timezone_str,
            method_key, # This is the integer ID, which api.py will use for Aladhan API
            madhab_key  # This is the integer ID, which api.py will use for Aladhan API
        )

        # Format times for display (e.g., HH:MM AM/PM)
        formatted_times = {}
        for prayer, time_obj in prayer_times.items():
            if isinstance(time_obj, datetime):
                formatted_times[prayer] = time_obj.strftime("%I:%M %p")
            else:
                formatted_times[prayer] = time_obj # For values like 'Sunrise' which might be strings

        # Get current time for display (using the timezone from client)
        user_timezone = pytz.timezone(timezone_str)
        current_time = datetime.now(user_timezone).strftime("%I:%M:%S %p")

        return jsonify({
            "success": True,
            "prayer_times": formatted_times,
            "current_time": current_time,
            "timezone": timezone_str
        })
    except Exception as e:
        # Log the error for debugging
        app.logger.error(f"Error calculating prayer times: {e}")
        return jsonify({"error": f"Failed to calculate prayer times. Error: {e}"}), 500

# @app.route('/send_notification', methods=['POST'])
# def send_notification_route():
#     # Implement this route if you want to use Twilio notifications
#     # You'll need to get phone number, prayer time, and a message from the form
#     # and call send_sms_notification from notifier.py
#     # Ensure Twilio credentials are in .env
#     pass

#if __name__ == '__main__':
 #   app.run(debug=True) # Run in debug mode for development
