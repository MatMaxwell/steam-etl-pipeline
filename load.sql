-- ============================================================
--  Steam Games Database Loader
--  Usage: sqlite3 data/steam_games.db -init load.sql ""
--  Input: data/games_clean.csv
-- ============================================================


-- Drop and recreate the table so every run is fresh
DROP TABLE IF EXISTS games;

CREATE TABLE games (
    appid                    INTEGER PRIMARY KEY,
    name                     TEXT    NOT NULL,
    release_date             TEXT,
    price                    REAL,
    required_age             INTEGER,
    developers               TEXT,
    publishers               TEXT,
    genres                   TEXT,
    categories               TEXT,
    positive                 INTEGER,
    negative                 INTEGER,
    estimated_owners         TEXT,
    average_playtime_forever INTEGER,
    peak_ccu                 INTEGER,
    metacritic_score         INTEGER
);


-- Import the cleaned CSV
-- First row is the header, comma separated
.mode csv
.headers on
.import --skip 1 data/games_clean.csv games


-- Quick sanity check after load
SELECT
    COUNT(*)                        AS total_games,
    ROUND(AVG(price), 2)            AS avg_price,
    MAX(positive)                   AS most_positive_reviews,
    MIN(release_date)               AS earliest_release,
    MAX(release_date)               AS latest_release
FROM games;