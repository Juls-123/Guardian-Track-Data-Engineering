import json
from datetime import datetime
from geopy.distance import geodesic
from tqdm import tqdm

# Thresholds
MAX_SPEED_KMH = 200  # Maximum speed threshold for teleportation detection
DUPLICATE_SET = set()

# Load raw data
with open("gps_data.json", "r") as f:
    raw_data = json.load(f)
 
validated = []
invalid = []

# Track last known locations to detect teleportation
last_locations = {}

def is_valid_coordinate(lat, lng):
    return -90 <= lat <= 90 and -180 <= lng <= 180

def is_valid_timestamp(ts):
    try:
        datetime.fromisoformat(ts)
        return True
    except Exception:
        return False

def detect_teleport(user_id, current_point):
    if user_id not in last_locations:
        return False

    prev_point = last_locations[user_id]
    prev_time = datetime.fromisoformat(prev_point["timestamp"])
    curr_time = datetime.fromisoformat(current_point["timestamp"])

    time_diff = (curr_time - prev_time).total_seconds() / 3600  # in hours
    if time_diff <= 0:
        return True

    prev_coords = (prev_point["latitude"], prev_point["longitude"])
    curr_coords = (current_point["latitude"], current_point["longitude"])

    distance = geodesic(prev_coords, curr_coords).km
    speed = distance / time_diff

    return speed > MAX_SPEED_KMH

def score_record(record, teleport=False):
    score = 100
    if not is_valid_coordinate(record["latitude"], record["longitude"]):
        score -= 30
    if not is_valid_timestamp(record["timestamp"]):
        score -= 30
    if teleport:
        score -= 30
    if record["accuracy"] > 100:
        score -= 10
    return max(score, 0)

print("Validating records...")
for rec in tqdm(raw_data):
    uid = rec["user_id"]
    ts = rec["timestamp"]
    unique_key = f"{uid}_{ts}"

    valid = True
    teleport = False

    if unique_key in DUPLICATE_SET:
        valid = False
    elif not is_valid_coordinate(rec["latitude"], rec["longitude"]):
        valid = False
    elif not is_valid_timestamp(ts):
        valid = False
    else:
        teleport = detect_teleport(uid, rec)
        last_locations[uid] = rec

    rec["quality_score"] = score_record(rec, teleport)

    if valid and rec["quality_score"] >= 70:
        validated.append(rec)
        DUPLICATE_SET.add(unique_key)
    else:
        invalid.append(rec)

# Save results
with open("validated_data.json", "w") as f:
    json.dump(validated, f, indent=2)

with open("invalid_data.json", "w") as f:
    json.dump(invalid, f, indent=2)

print(f"\n Validated: {len(validated)} records")
print(f" Invalid: {len(invalid)} records")
