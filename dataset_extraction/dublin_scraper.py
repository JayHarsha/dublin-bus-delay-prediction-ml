from google.transit import gtfs_realtime_pb2
import requests
import pandas as pd
import time
from datetime import datetime
import os
import logging

# --- CONFIGURATION ---
API_KEY = 'a7ec945527304401ae3d5e35a4c2742a'  # <--- PASTE YOUR TFI KEY HERE
TFI_URL = 'https://api.nationaltransport.ie/gtfsr/v2/TripUpdates'
WEATHER_URL = 'https://api.open-meteo.com/v1/forecast?latitude=53.3498&longitude=-6.2603&current=precipitation,visibility&timezone=Europe%2FDublin'

CSV_FILENAME = 'dublin_live_delays_with_weather.csv'
LOG_FILENAME = 'scraper_log.txt'
SLEEP_TIME = 180  # 3 minutes

headers = {'x-api-key': API_KEY}

# --- SETUP LOGGING ---
# This ensures output goes to both the terminal AND a saved text file
logging.basicConfig(
    level=logging.INFO,
    format='%(message)s',
    handlers=[
        logging.FileHandler(LOG_FILENAME, encoding='utf-8'),
        logging.StreamHandler()
    ]
)

def get_live_weather():
    """Fetches real-time rain (mm) and visibility (meters) for Dublin."""
    try:
        response = requests.get(WEATHER_URL, timeout=10)
        if response.status_code == 200:
            data = response.json()
            rain = data['current'].get('precipitation', 0.0)
            visibility = data['current'].get('visibility', 10000.0)
            return rain, visibility
    except Exception as e:
        logging.error(f"Weather Fetch Error: {e}")
    
    return 0.0, 10000.0

logging.info("🚀 Starting Automated Transit Telemetry Pipeline...")
logging.info(f"📁 Saving data to: {CSV_FILENAME}")
logging.info(f"📝 Saving logs to: {LOG_FILENAME}")
logging.info("🛑 Press Ctrl+C in this terminal to safely stop the script.\n")

while True:
    try:
        now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        current_rain, current_visibility = get_live_weather()
        response = requests.get(TFI_URL, headers=headers, timeout=10)
        
        if response.status_code == 200:
            feed = gtfs_realtime_pb2.FeedMessage()
            feed.ParseFromString(response.content)
            
            bus_data = []
            for entity in feed.entity:
                if entity.HasField('trip_update'):
                    trip_id = entity.trip_update.trip.trip_id
                    route_id = entity.trip_update.trip.route_id
                    
                    for update in entity.trip_update.stop_time_update:
                        if update.HasField('arrival') and update.arrival.HasField('delay'):
                            bus_data.append({
                                'scrape_timestamp': now,
                                'trip_id': trip_id,
                                'route_id': route_id,
                                'stop_id': update.stop_id,
                                'delay_seconds': update.arrival.delay,
                                'rain_mm': current_rain,          
                                'visibility_m': current_visibility 
                            })
            
            if bus_data:
                df = pd.DataFrame(bus_data)
                file_exists = os.path.isfile(CSV_FILENAME)
                df.to_csv(CSV_FILENAME, mode='a', header=not file_exists, index=False)
                
                logging.info(f"[{now}] ✅ Success: Appended {len(df)} records. (Rain: {current_rain}mm, Vis: {current_visibility}m)")
            else:
                logging.warning(f"[{now}] ⚠️ Warning: TFI API responded, but no delay data was found.")
                
        else:
            logging.error(f"[{now}] ❌ TFI API Error {response.status_code}: {response.text}")
            
    except KeyboardInterrupt:
        logging.info("\n🛑 Scraper stopped manually by user. Data is safe.")
        break
        
    except Exception as e:
        logging.error(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] ⚙️ System Error: {e}")
        logging.info("Waiting 60 seconds before retrying...")
        time.sleep(60)
        continue
        
    time.sleep(SLEEP_TIME)