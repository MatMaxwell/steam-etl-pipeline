SELECT appid, name, release_date, price, genres, positive, negative, metacritic_score
FROM games
WHERE name LIKE '%Counter-Strike 2%';

SELECT name, positive, negative, price, genres
FROM games
ORDER BY positive DESC
LIMIT 10;

SELECT name, genres, positive, estimated_owners
FROM games
WHERE price = 0.0
ORDER BY positive DESC
LIMIT 10;

SELECT name, average_playtime_forever, price, genres
FROM games
ORDER BY average_playtime_forever DESC
LIMIT 10;