# GuardianTrack – GPS Data Engineering Project

cd "/Users/mac/Desktop/Guardian Track"
git init


# Project Overview 

This project was developed as part of a data engineering gig. It demonstrates core concepts including:

- Synthetic data generation at scale
- Real-world data validation logic
- Geospatial data modeling
- PostgreSQL + PostGIS optimization
- REST API design using FastAPI
- Monitoring and performance testing



# Setup Instructions

# Prerequisites
- Python 3.10+
- PostgreSQL (v13+)
- PostGIS extension enabled
- pip or conda for dependency management


# 1. Clone & Install Dependencies
```bash
git clone https://github.com/your-username/guardiantrack.git
cd guardiantrack
pip install -r requirements.txt

---

# 2. Generate Simulated GPS Data
```bash
python data_generator/generate_data.py
```
> Output: `gps_data.json`



# 3. Validate & Score the Data
```bash
python validator/validate.py
```
> Outputs:
> - `validated_data.json` (clean data with quality scores)
> - `invalid_data.json` (bad data for review)

### 🗄️ 4. Setup PostgreSQL Database

1. Create the database:
```bash
createdb guardiantrack
```

2. Enable PostGIS:
```sql
psql -d guardiantrack
CREATE EXTENSION postgis;
\q
```

3. Apply schema:
```bash
psql -d guardiantrack -f database/schema.sql
```

4. Load data:
```bash
python database/load_to_db.py
```

---

# 5. Start the REST API
```bash
uvicorn guardiantrack.api.main:app --reload --port 9000
```

View interactive docs:  
`http://localhost:9000/docs`

---

# Architecture Overview

```
                          ┌────────────────────────┐
                          │  Data Generator (Py)   │
                          │ Simulates 1,000+ users │
                          └────────────┬───────────┘
                                       │
                        gps_data.json  ▼
                          ┌────────────────────────────┐
                          │   Validator / Scorer       │
                          │ Detects errors, rates data │
                          └────────────┬───────────────┘
                        valid / invalid JSONs
                                       │
                        validated_data.json ▼
                          ┌──────────────────────────────┐
                          │ PostgreSQL + PostGIS Database│
                          │ Indexed for user, time, geo  │
                          └────────────┬─────────────────┘
                                       │
                                     Queries
                                       ▼
                          ┌────────────────────────┐
                          │      FastAPI Server     │
                          │  /locations /stats etc. │
                          └────────────────────────┘
```

---

# API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/pipeline/health` | Health check |
| GET | `/users/{user_id}/locations?start_time=&end_time=` | User’s location history |
| GET | `/locations/nearby?lat=&lng=&radius=&time=` | Users near a location |
| GET | `/users/{user_id}/stats?date=` | User's movement stats |

---

# Performance & Monitoring

-  Sub-second queries for time and geospatial filters
-  Validated 288,000+ records in under 5 seconds
-  Batch insert using `execute_batch()` for performance
-  TQDM + error logging for monitoring and debugging

---

##  Tech Stack

- **Python 3**
- **PostgreSQL + PostGIS**
- **FastAPI**
- **Uvicorn**
- **Psycopg2**
- **Geopy** 
- **TQDM** 

---

# Example Test Query

```http
GET /users/2349d860-cd39-4cb2-b7e1-023f4567e123/locations
?start_time=2025-08-05T08:00:00&end_time=2025-08-05T10:00:00
```


Built by **Elujulo Oyinlola**  
Email: [elujulooyinlola@gmail.com]


