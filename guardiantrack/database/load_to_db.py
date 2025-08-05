import json
import psycopg2
from psycopg2.extras import execute_batch
from tqdm import tqdm

# === CONFIG ===
DB_NAME = "guardiantrack"
DB_USER = "mac"
DB_PASSWORD = ""
DB_HOST = "localhost"
DB_PORT = "5432"

# Load validated data
with open("validated_data.json", "r") as f:
    data = json.load(f)

# Database insert query
INSERT_QUERY = """
INSERT INTO gps_data (
    user_id,
    timestamp,
    location,
    accuracy,
    battery_level,
    speed,
    quality_score,
    latitude,
    longitude
) VALUES (
    %s, %s,
    ST_SetSRID(ST_MakePoint(%s, %s), 4326),
    %s, %s, %s, %s, %s, %s
)
"""
# Prepare data for insertion
values = []
for row in tqdm(data):
    values.append((
        row["user_id"],
        row["timestamp"],
        row["longitude"], row["latitude"],  # Note: longitude first!
        row.get("accuracy"),
        row.get("battery_level"),
        row.get("speed"),
        row.get("quality_score"),
        row["latitude"],
        row["longitude"]
    ))

# Connect and insert
print("\n Inserting into database...")
try:
    conn = psycopg2.connect(
        dbname=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD,
        host=DB_HOST,
        port=DB_PORT
    )
    cur = conn.cursor()
    execute_batch(cur, INSERT_QUERY, values, page_size=1000)
    conn.commit()
    cur.close()
    conn.close()
    print(" Insert complete.")
except Exception as e:
    print(" Error inserting data:", e)
