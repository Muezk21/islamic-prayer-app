document.addEventListener('DOMContentLoaded', () => {
    const prayerForm = document.getElementById('prayerForm');
    const locationTypeSelect = document.getElementById('locationType');
    const manualLocationDiv = document.getElementById('manualLocation');
    const latitudeInput = document.getElementById('latitude');
    const longitudeInput = document.getElementById('longitude');
    const loadingDiv = document.getElementById('loading');
    const errorDiv = document.getElementById('error');
    const resultsDiv = document.getElementById('results');
    const currentTimeSpan = document.getElementById('currentTime');
    const currentReadTimezoneSpan = document.getElementById('currentReadTimezone');
    const notificationForm = document.getElementById('notificationForm');
    const notificationStatusDiv = document.getElementById('notificationStatus');

    let userLatitude = null;
    let userLongitude = null;
    let userTimezone = Intl.DateTimeFormat().resolvedOptions().timeZone; // Get browser's timezone

    currentReadTimezoneSpan.textContent = userTimezone;

    // Function to update current time every second
    function updateCurrentTime() {
        const now = new Date();
        currentTimeSpan.textContent = now.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit', second: '2-digit' });
    }
    setInterval(updateCurrentTime, 1000);
    updateCurrentTime(); // Call immediately to show time on load

    // Handle location type change
    locationTypeSelect.addEventListener('change', (event) => {
        if (event.target.value === 'manual') {
            manualLocationDiv.classList.remove('hidden');
            latitudeInput.setAttribute('required', 'true');
            longitudeInput.setAttribute('required', 'true');
        } else {
            manualLocationDiv.classList.add('hidden');
            latitudeInput.removeAttribute('required');
            longitudeInput.removeAttribute('required');
        }
    });

    // Get browser geolocation
    function getBrowserGeolocation() {
        return new Promise((resolve, reject) => {
            if ("geolocation" in navigator) {
                navigator.geolocation.getCurrentPosition(
                    (position) => {
                        resolve({
                            latitude: position.coords.latitude,
                            longitude: position.coords.longitude
                        });
                    },
                    (error) => {
                        console.error("Geolocation error:", error);
                        reject(new Error("Geolocation failed. Please allow location access or enter manually."));
                    },
                    { enableHighAccuracy: true, timeout: 10000, maximumAge: 0 }
                );
            } else {
                reject(new Error("Geolocation is not supported by your browser. Please enter manually."));
            }
        });
    }

    prayerForm.addEventListener('submit', async (event) => {
        event.preventDefault(); // Prevent default form submission

        errorDiv.classList.add('hidden');
        resultsDiv.classList.add('hidden');
        loadingDiv.classList.remove('hidden');

        let lat = null;
        let lon = null;

        if (locationTypeSelect.value === 'auto') {
            try {
                const coords = await getBrowserGeolocation();
                lat = coords.latitude;
                lon = coords.longitude;
            } catch (e) {
                errorDiv.textContent = e.message;
                errorDiv.classList.remove('hidden');
                loadingDiv.classList.add('hidden');
                return;
            }
        } else {
            lat = latitudeInput.value;
            lon = longitudeInput.value;
            if (!lat || !lon) {
                errorDiv.textContent = "Please enter valid latitude and longitude.";
                errorDiv.classList.remove('hidden');
                loadingDiv.classList.add('hidden');
                return;
            }
        }

        const method = document.getElementById('method').value;
        const madhab = document.getElementById('madhab').value;

        try {
            const response = await fetch('/calculate', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    latitude: lat,
                    longitude: lon,
                    method: method,
                    madhab: madhab,
                    timezone: userTimezone // Send the detected browser timezone
                }),
            });

            const data = await response.json();

            if (data.success) {
                document.getElementById('fajrTime').textContent = data.prayer_times.Fajr;
                document.getElementById('sunriseTime').textContent = data.prayer_times.Sunrise;
                document.getElementById('dhuhrTime').textContent = data.prayer_times.Dhuhr;
                document.getElementById('asrTime').textContent = data.prayer_times.Asr;
                document.getElementById('maghribTime').textContent = data.prayer_times.Maghrib;
                document.getElementById('ishaTime').textContent = data.prayer_times.Isha;

                // Update current time and timezone display if necessary from server response
                currentTimeSpan.textContent = data.current_time;
                currentReadTimezoneSpan.textContent = data.timezone;


                resultsDiv.classList.remove('hidden');
            } else {
                errorDiv.textContent = data.error || "An unknown error occurred.";
                errorDiv.classList.remove('hidden');
            }
        } catch (e) {
            console.error("Fetch error:", e);
            errorDiv.textContent = "Could not connect to the server or an unexpected error occurred. Please try again.";
            errorDiv.classList.remove('hidden');
        } finally {
            loadingDiv.classList.add('hidden');
        }
    });

    // Optional: Notification form submission (requires Flask endpoint and Twilio setup)
    notificationForm.addEventListener('submit', async (event) => {
        event.preventDefault();
        notificationStatusDiv.classList.add('hidden');

        const phoneNumber = document.getElementById('phoneNumber').value;
        const notifyPrayer = document.getElementById('notifyPrayer').value;

        // You'd need to send lat/lon and chosen prayer time here too
        // This is a placeholder for future implementation
        notificationStatusDiv.textContent = "Notification feature is not fully implemented in this demo. Please refer to README for Twilio setup.";
        notificationStatusDiv.classList.remove('hidden');

        // Example of a fetch call if you had a /send_notification endpoint:
        /*
        try {
            const response = await fetch('/send_notification', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    phone_number: phoneNumber,
                    prayer_name: notifyPrayer,
                    latitude: userLatitude, // Use the stored userLatitude
                    longitude: userLongitude // Use the stored userLongitude
                })
            });
            const data = await response.json();
            if (data.success) {
                notificationStatusDiv.textContent = "Notification scheduled successfully!";
                notificationStatusDiv.classList.remove('hidden');
                notificationStatusDiv.style.color = '#27ae60';
                notificationStatusDiv.style.borderColor = '#27ae60';
            } else {
                notificationStatusDiv.textContent = data.error || "Failed to schedule notification.";
                notificationStatusDiv.classList.remove('hidden');
                notificationStatusDiv.style.color = '#e74c3c';
                notificationStatusDiv.style.borderColor = '#e74c3c';
            }
        } catch (e) {
            console.error("Notification fetch error:", e);
            notificationStatusDiv.textContent = "Error setting notification. Please try again.";
            notificationStatusDiv.classList.remove('hidden');
            notificationStatusDiv.style.color = '#e74c3c';
            notificationStatusDiv.style.borderColor = '#e74c3c';
        }
        */
    });
});
