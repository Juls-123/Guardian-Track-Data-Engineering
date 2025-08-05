CREATE EXTENSION IF NOT EXISTS postgis;

CREATE TABLE gps_data (

    id SERIAL PRIMARY KEY,
    user_id UUID NOT NULL,
    timestamp TIMESTAMPTZ NOT NULL,
    location GEOGRAPHY(POINT, 4326) NOT NULL,
    accuracy FLOAT,
    battery_level FLOAT,
    speed FLOAT,
    quality_score INTEGER,

    -- Index-friendly columns
    latitude DOUBLE PRECISION,
    longitude DOUBLE PRECISION
);

-- Indexes
CREATE INDEX idx_user_time ON gps_data(user_id, timestamp);
CREATE INDEX idx_timestamp ON gps_data(timestamp);
CREATE INDEX idx_location ON gps_data USING GIST (location);

