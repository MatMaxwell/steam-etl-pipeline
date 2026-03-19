-- load.sql
-- Builds the full Steam Games database from games_clean.csv
-- You can test this by: sqlite3 data/steam_games.db -init load.sql ""


-- Flat table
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

.mode csv
.headers on
.import --skip 1 data/games_clean.csv games

SELECT '>> Flat table loaded: ' || COUNT(*) || ' rows' FROM games;


-- Drop old star schema tables if they exist
DROP TABLE IF EXISTS fact_games;
DROP TABLE IF EXISTS dim_date;
DROP TABLE IF EXISTS dim_developer;
DROP TABLE IF EXISTS dim_publisher;
DROP TABLE IF EXISTS dim_genre;
DROP TABLE IF EXISTS dim_age_rating;
DROP TABLE IF EXISTS dim_category;


-- Dimension tables
CREATE TABLE dim_developer (
    developer_key  INTEGER PRIMARY KEY AUTOINCREMENT,
    developer_name TEXT NOT NULL UNIQUE
);

CREATE TABLE dim_publisher (
    publisher_key  INTEGER PRIMARY KEY AUTOINCREMENT,
    publisher_name TEXT NOT NULL UNIQUE
);

CREATE TABLE dim_genre (
    genre_key  INTEGER PRIMARY KEY AUTOINCREMENT,
    genre_name TEXT NOT NULL UNIQUE
);

CREATE TABLE dim_category (
    category_key  INTEGER PRIMARY KEY AUTOINCREMENT,
    category_name TEXT NOT NULL UNIQUE
);

CREATE TABLE dim_age_rating (
    age_rating_key INTEGER PRIMARY KEY AUTOINCREMENT,
    required_age   INTEGER NOT NULL,
    rating_label   TEXT    NOT NULL
);

CREATE TABLE dim_date (
    date_key   INTEGER PRIMARY KEY AUTOINCREMENT,
    full_date  TEXT,
    year       INTEGER,
    month      INTEGER,
    quarter    INTEGER,
    decade     INTEGER
);


-- Populate dimensions from flat table
INSERT INTO dim_developer (developer_name)
SELECT DISTINCT TRIM(SUBSTR(developers, 1,
    CASE WHEN INSTR(developers, ',') > 0
         THEN INSTR(developers, ',') - 1
         ELSE LENGTH(developers)
    END))
FROM games
WHERE developers IS NOT NULL AND TRIM(developers) != '';

INSERT INTO dim_publisher (publisher_name)
SELECT DISTINCT TRIM(SUBSTR(publishers, 1,
    CASE WHEN INSTR(publishers, ',') > 0
         THEN INSTR(publishers, ',') - 1
         ELSE LENGTH(publishers)
    END))
FROM games
WHERE publishers IS NOT NULL AND TRIM(publishers) != '';

INSERT INTO dim_genre (genre_name)
SELECT DISTINCT TRIM(SUBSTR(genres, 1,
    CASE WHEN INSTR(genres, ',') > 0
         THEN INSTR(genres, ',') - 1
         ELSE LENGTH(genres)
    END))
FROM games
WHERE genres IS NOT NULL AND TRIM(genres) != '';

INSERT INTO dim_category (category_name)
SELECT DISTINCT TRIM(SUBSTR(categories, 1,
    CASE WHEN INSTR(categories, ',') > 0
         THEN INSTR(categories, ',') - 1
         ELSE LENGTH(categories)
    END))
FROM games
WHERE categories IS NOT NULL AND TRIM(categories) != '';

-- Static age rating lookup
INSERT INTO dim_age_rating (required_age, rating_label) VALUES
    (0,  'Everyone'),
    (7,  'Everyone 7+'),
    (12, 'Teen'),
    (16, 'Older Teen'),
    (18, 'Mature');

-- Dates, YYYY-MM-DD format only
INSERT INTO dim_date (full_date, year, month, quarter, decade)
SELECT DISTINCT
    release_date,
    CAST(SUBSTR(release_date, 1, 4) AS INTEGER),
    CAST(SUBSTR(release_date, 6, 2) AS INTEGER),
    (CAST(SUBSTR(release_date, 6, 2) AS INTEGER) + 2) / 3,
    (CAST(SUBSTR(release_date, 1, 4) AS INTEGER) / 10) * 10
FROM games
WHERE release_date IS NOT NULL
  AND TRIM(release_date) != ''
  AND SUBSTR(release_date, 5, 1) = '-';


SELECT '>> Dimensions loaded';
SELECT '   Developers: ' || COUNT(*) FROM dim_developer;
SELECT '   Publishers: ' || COUNT(*) FROM dim_publisher;
SELECT '   Genres:     ' || COUNT(*) FROM dim_genre;
SELECT '   Categories: ' || COUNT(*) FROM dim_category;
SELECT '   Dates:      ' || COUNT(*) FROM dim_date;


-- Fact table
CREATE TABLE fact_games (
    fact_key               INTEGER PRIMARY KEY AUTOINCREMENT,
    appid                  INTEGER NOT NULL UNIQUE,
    name                   TEXT    NOT NULL,

    date_key               INTEGER REFERENCES dim_date(date_key),
    developer_key          INTEGER REFERENCES dim_developer(developer_key),
    publisher_key          INTEGER REFERENCES dim_publisher(publisher_key),
    genre_key              INTEGER REFERENCES dim_genre(genre_key),
    age_rating_key         INTEGER REFERENCES dim_age_rating(age_rating_key),
    category_key           INTEGER REFERENCES dim_category(category_key),

    price                  REAL,
    positive_reviews       INTEGER,
    negative_reviews       INTEGER,
    positive_ratio         REAL,
    estimated_owners       TEXT,
    average_playtime_mins  INTEGER,
    peak_ccu               INTEGER,
    metacritic_score       INTEGER
);


-- Populate fact table
INSERT INTO fact_games (
    appid, name,
    date_key, developer_key, publisher_key,
    genre_key, age_rating_key, category_key,
    price, positive_reviews, negative_reviews, positive_ratio,
    estimated_owners, average_playtime_mins, peak_ccu, metacritic_score
)
SELECT
    g.appid,
    g.name,
    dd.date_key,
    dv.developer_key,
    dp.publisher_key,
    dg.genre_key,
    (SELECT age_rating_key FROM dim_age_rating
     WHERE required_age <= COALESCE(g.required_age, 0)
     ORDER BY required_age DESC LIMIT 1),
    dc.category_key,
    g.price,
    g.positive,
    g.negative,
    CASE WHEN (g.positive + g.negative) > 0
         THEN ROUND(CAST(g.positive AS REAL) / (g.positive + g.negative), 4)
         ELSE NULL
    END,
    g.estimated_owners,
    g.average_playtime_forever,
    g.peak_ccu,
    g.metacritic_score

FROM games g

LEFT JOIN dim_date dd
    ON dd.full_date = g.release_date

LEFT JOIN dim_developer dv
    ON dv.developer_name = TRIM(SUBSTR(g.developers, 1,
        CASE WHEN INSTR(g.developers, ',') > 0
             THEN INSTR(g.developers, ',') - 1
             ELSE LENGTH(g.developers) END))

LEFT JOIN dim_publisher dp
    ON dp.publisher_name = TRIM(SUBSTR(g.publishers, 1,
        CASE WHEN INSTR(g.publishers, ',') > 0
             THEN INSTR(g.publishers, ',') - 1
             ELSE LENGTH(g.publishers) END))

LEFT JOIN dim_genre dg
    ON dg.genre_name = TRIM(SUBSTR(g.genres, 1,
        CASE WHEN INSTR(g.genres, ',') > 0
             THEN INSTR(g.genres, ',') - 1
             ELSE LENGTH(g.genres) END))

LEFT JOIN dim_category dc
    ON dc.category_name = TRIM(SUBSTR(g.categories, 1,
        CASE WHEN INSTR(g.categories, ',') > 0
             THEN INSTR(g.categories, ',') - 1
             ELSE LENGTH(g.categories) END));


-- Sanity check
SELECT '>> Fact table loaded: ' || COUNT(*) || ' rows' FROM fact_games;

SELECT
    COUNT(*)                            AS total_games,
    ROUND(AVG(price), 2)                AS avg_price,
    MAX(positive_reviews)               AS most_reviewed,
    ROUND(AVG(positive_ratio) * 100, 1) || '%' AS avg_positive_rate,
    MAX(metacritic_score)               AS best_metacritic
FROM fact_games;