-- Game library: example queries.
-- The first part deletes what it adds, so the file can be run again.
USE GameLibraryDB;

-- INSERT, SELECT, UPDATE, DELETE

-- a new user adds a game and plays it once.
-- id 999 is written out so the rows are easy to find. Game 4 is Hades, platform 1 is PC.
-- The hash is for the password: password. The app makes it, see hash_password in app/app.py.
-- The DELETE first removes the user if an earlier run stopped halfway.
DELETE FROM Users AS u
WHERE u.user_id = 999;

INSERT INTO Users (user_id, username, email, password_hash, joined_on)
VALUES (999, 'test.user', 'test.user@example.com',
        '7465737420646174612073616c742e2e:fd6a2552110560a53e2ac2f4825061fa24d8e4cb3df6237b5ae54ddf6fb54304',
        '2026-12-07');

INSERT INTO Library (library_id, user_id, game_id, platform_id, status, added_on)
VALUES (999, 999, 4, 1, 'playing', '2026-12-07');

INSERT INTO PlaySessions (library_id, played_on, minutes)
VALUES (999, '2026-12-07', 90);

SELECT l.library_id, l.user_id, l.game_id, l.status, l.rating
FROM Library AS l
WHERE l.user_id = 999;

-- the user finished the game and rates it
UPDATE Library AS l
SET status = 'completed', rating = 9
WHERE l.library_id = 999;

SELECT l.library_id, l.status, l.rating
FROM Library AS l
WHERE l.library_id = 999;

-- deleting the user also deletes the library row and the session (ON DELETE CASCADE),
-- so the SELECT after returns no rows
DELETE FROM Users AS u
WHERE u.user_id = 999;

SELECT s.session_id, s.library_id
FROM PlaySessions AS s
WHERE s.library_id = 999;

-- Search, sorting and pagination

-- games with "the" in the title, released 2015 or later
SELECT g.game_id, g.title, g.developer, g.release_year
FROM Games AS g
WHERE g.title LIKE '%the%'
  AND g.release_year >= 2015
ORDER BY g.release_year DESC, g.title ASC;

-- page 1 and page 2 with 10 games per page. offset = (page - 1) * 10
SELECT g.game_id, g.title
FROM Games AS g
ORDER BY g.title ASC
LIMIT 10 OFFSET 0;

SELECT g.game_id, g.title
FROM Games AS g
ORDER BY g.title ASC
LIMIT 10 OFFSET 10;

-- JOIN

-- one user's library with game title and platform name
SELECT u.username, g.title, p.platform_name, l.status, l.rating
FROM Library AS l
INNER JOIN Users AS u ON u.user_id = l.user_id
INNER JOIN Games AS g ON g.game_id = l.game_id
INNER JOIN Platforms AS p ON p.platform_id = l.platform_id
WHERE u.user_id = 1
ORDER BY g.title ASC;

-- all games with their genres. A game with three genres gets three rows
SELECT g.title, ge.genre_name
FROM Games AS g
INNER JOIN GameGenres AS gg ON gg.game_id = g.game_id
INNER JOIN Genres AS ge ON ge.genre_id = gg.genre_id
ORDER BY g.title ASC, ge.genre_name ASC;

-- games that nobody has in their library
SELECT g.game_id, g.title
FROM Games AS g
LEFT JOIN Library AS l ON l.game_id = g.game_id
WHERE l.library_id IS NULL
ORDER BY g.game_id ASC;

-- Reports with GROUP BY

-- top 10 most played games, in minutes
SELECT g.title, SUM(s.minutes) AS total_minutes
FROM PlaySessions AS s
INNER JOIN Library AS l ON l.library_id = s.library_id
INNER JOIN Games AS g ON g.game_id = l.game_id
GROUP BY g.game_id, g.title
ORDER BY total_minutes DESC, g.title ASC
LIMIT 10 OFFSET 0;

-- average rating per genre. COUNT and AVG skip rows where rating is NULL
SELECT ge.genre_name,
       COUNT(l.rating) AS ratings,
       AVG(l.rating) AS avg_rating
FROM Genres AS ge
INNER JOIN GameGenres AS gg ON gg.genre_id = ge.genre_id
INNER JOIN Library AS l ON l.game_id = gg.game_id
GROUP BY ge.genre_id, ge.genre_name
ORDER BY avg_rating DESC, ge.genre_name ASC;

-- how many games are in each status, per platform
SELECT p.platform_name, l.status, COUNT(l.library_id) AS games
FROM Library AS l
INNER JOIN Platforms AS p ON p.platform_id = l.platform_id
GROUP BY p.platform_id, p.platform_name, l.status
ORDER BY p.platform_name ASC, l.status ASC;

-- Views (created in schema.sql)

-- what one user is playing right now
SELECT v.title, v.platform_name, v.total_minutes
FROM v_library_overview AS v
WHERE v.username = 'nightowl'
  AND v.status = 'playing'
ORDER BY v.title ASC;

-- best rated games that at least 3 people own
SELECT v.title, v.owners, v.avg_rating
FROM v_game_stats AS v
WHERE v.owners >= 3
ORDER BY v.avg_rating DESC, v.title ASC
LIMIT 10 OFFSET 0;

-- Stored procedure (created in schema.sql)

-- owners and average rating for game 97, Lies of P
CALL p_get_game_stats(97);

-- game 40 has no owners, so owners is 0 and avg_rating is NULL
CALL p_get_game_stats(40);
