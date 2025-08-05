import random
import uuid
from datetime import datetime, timedelta
from geopy.distance import geodesic
import json
from tqdm import tqdm

# Simulation Parameters
NUM_USERS = 1000
INTERVAL_MINUTES = 5
SIM_HOURS = 24
DATA_POINTS_PER_USER = int(60 / INTERVAL_MINUTES) * SIM_HOURS

# Lagos coordinates as base
BASE_LAT, BASE_LNG = 6.5244, 3.3792

def random_location_nearby(lat, lng, max_distance_km):
    """Generate a random lat/lng within a radius from a base point"""
    bearing = random.uniform(0, 360)
    distance = random.uniform(0.1, max_distance_km)
    origin = geodesic(kilometers=distance).destination((lat, lng), bearing)
    return origin.latitude, origin.longitude

def simulate_user_data(user_id, start_time):
    home_lat, home_lng = random_location_nearby(BASE_LAT, BASE_LNG, 2)
    work_lat, work_lng = random_location_nearby(BASE_LAT, BASE_LNG, 5)
    
    points = []
    timestamp = start_time
    battery = 100

    for i in range(DATA_POINTS_PER_USER):
        hour = timestamp.hour

        # Movement pattern based on time
        if 7 <= hour < 9:
            # Morning commute
            lat, lng = random_location_nearby(work_lat, work_lng, 0.5)
            speed = random.uniform(20, 40)
        elif 9 <= hour < 17:
            # At work
            lat, lng = random_location_nearby(work_lat, work_lng, 0.05)
            speed = random.uniform(0, 5)
        elif 17 <= hour < 19:
            # Evening commute
            lat, lng = random_location_nearby(home_lat, home_lng, 0.5)
            speed = random.uniform(20, 40)
        else:
            # At home
            lat, lng = random_location_nearby(home_lat, home_lng, 0.05)
            speed = random.uniform(0, 5)

        # Randomly simulate slight battery drop
        battery = max(battery - random.uniform(0.05, 0.3), 0)

        points.append({
            "user_id": user_id,
            "timestamp": timestamp.isoformat(),
            "latitude": round(lat, 6),
            "longitude": round(lng, 6),
            "accuracy": round(random.uniform(5, 50), 2),
            "battery_level": round(battery, 2),
            "speed": round(speed, 2)
        })

        timestamp += timedelta(minutes=INTERVAL_MINUTES)

    return points

def main():
    all_data = []
    start_time = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)

    print("Generating data for users...")
    for _ in tqdm(range(NUM_USERS)):
        user_id = str(uuid.uuid4())
        user_data = simulate_user_data(user_id, start_time)
        all_data.extend(user_data)

    with open("gps_data.json", "w") as f:
        json.dump(all_data, f, indent=2)

    print(f"Generated {len(all_data)} records and saved to gps_data.json")

if __name__ == "__main__":
    main()
