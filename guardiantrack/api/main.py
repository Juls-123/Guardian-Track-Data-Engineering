from fastapi import FastAPI, HTTPException
from typing import Optional
import psycopg2
from psycopg2.extras import RealDictCursor
from datetime import datetime

app = FastAPI()

# === CONFIG ===
DB_NAME = "guardiantrack"
DB_USER = "mac"
DB_PASSWORD = ""
DB_HOST = "localhost"
DB_PORT = "5432"

def get_db():
    return psycopg2.connect(
        dbname=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD,
        host=DB_HOST,
        port=DB_PORT
    )

# === ENDPOINT 1: Health ===
@app.get("/pipeline/health")
def health():
    try:
        conn = get_db()
        conn.close()
        return {"status": "ok"}
    except:
        raise HTTPException(status_code=500, detail="Database connection failed.")

# === ENDPOINT 2: User location history ===
@app.get("/users/{user_id}/locations")
def get_user_locations(user_id: str, start_time: str, end_time: str):
    try:
        conn = get_db()
        cur = conn.cursor(cursor_factory=RealDictCursor)

        cur.execute("""
            SELECT timestamp, latitude, longitude, accuracy, speed
            FROM gps_data
            WHERE user_id = %s AND timestamp BETWEEN %s AND %s
            ORDER BY timestamp ASC
        """, (user_id, start_time, end_time))

        results = cur.fetchall()
        cur.close()
        conn.close()

        return {"user_id": user_id, "locations": results}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# === ENDPOINT 3: Nearby locations ===
@app.get("/locations/nearby")
def get_nearby(lat: float, lng: float, radius: int = 500, time: Optional[str] = None):
    try:
        conn = get_db()
        cur = conn.cursor(cursor_factory=RealDictCursor)

        if time:
            cur.execute("""
                SELECT user_id, timestamp, latitude, longitude
                FROM gps_data
                WHERE ST_DWithin(
                    location::geography,
                    ST_SetSRID(ST_MakePoint(%s, %s), 4326)::geography,
                    %s
                )
                AND timestamp::date = %s
            """, (lng, lat, radius, time))
        else:
            cur.execute("""
                SELECT user_id, timestamp, latitude, longitude
                FROM gps_data
                WHERE ST_DWithin(
                    location::geography,
                    ST_SetSRID(ST_MakePoint(%s, %s), 4326)::geography,
                    %s
                )
            """, (lng, lat, radius))

        results = cur.fetchall()
        cur.close()
        conn.close()

        return {"nearby_users": results}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# === ENDPOINT 4: User daily stats ===
@app.get("/users/{user_id}/stats")
def get_user_stats(user_id: str, date: str):
    try:
        conn = get_db()
        cur = conn.cursor()

        cur.execute("""
            SELECT latitude, longitude, timestamp, speed
            FROM gps_data
            WHERE user_id = %s AND timestamp::date = %s
            ORDER BY timestamp
        """, (user_id, date))

        rows = cur.fetchall()

        total_distance = 0
        avg_speed = 0
        prev = None

        for row in rows:
            if prev:
                from geopy.distance import geodesic
                coord1 = (prev[0], prev[1])
                coord2 = (row[0], row[1])
                total_distance += geodesic(coord1, coord2).km
            prev = row

        if rows:
            speeds = [r[3] for r in rows if r[3] is not None]
            avg_speed = sum(speeds) / len(speeds) if speeds else 0

        cur.close()
        conn.close()

        return {
            "user_id": user_id,
            "date": date,
            "total_distance_km": round(total_distance, 2),
            "average_speed_kmh": round(avg_speed, 2)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
