-- Game library: tables, views, a stored procedure and the app user.
-- Run by Docker on first start (see compose.yaml). Drops the database first.

DROP DATABASE IF EXISTS GameLibraryDB;
CREATE DATABASE GameLibraryDB;
USE GameLibraryDB;

CREATE TABLE Users (
    user_id INT NOT NULL AUTO_INCREMENT,
    username VARCHAR(30) NOT NULL,
    email VARCHAR(100) NOT NULL,
    password_hash VARCHAR(100) NOT NULL,  -- made by the app, the password itself is never stored
    joined_on DATE NOT NULL,
    PRIMARY KEY (user_id),
    CONSTRAINT uq_users_username UNIQUE (username),
    CONSTRAINT uq_users_email UNIQUE (email)
) ENGINE=InnoDB;

CREATE TABLE Platforms (
    platform_id INT NOT NULL AUTO_INCREMENT,
    platform_name VARCHAR(50) NOT NULL,
    manufacturer VARCHAR(50) NOT NULL,
    PRIMARY KEY (platform_id),
    CONSTRAINT uq_platforms_name UNIQUE (platform_name)
) ENGINE=InnoDB;

CREATE TABLE Genres (
    genre_id INT NOT NULL AUTO_INCREMENT,
    genre_name VARCHAR(30) NOT NULL,
    PRIMARY KEY (genre_id),
    CONSTRAINT uq_genres_name UNIQUE (genre_name)
) ENGINE=InnoDB;

CREATE TABLE Games (
    game_id INT NOT NULL AUTO_INCREMENT,
    title VARCHAR(100) NOT NULL,
    developer VARCHAR(100) NOT NULL,
    release_year INT NOT NULL,
    PRIMARY KEY (game_id),
    CONSTRAINT chk_games_release_year CHECK (release_year BETWEEN 1970 AND 2100),
    INDEX idx_games_title (title)
) ENGINE=InnoDB;

-- many-to-many between Games and Genres
CREATE TABLE GameGenres (
    game_id INT NOT NULL,
    genre_id INT NOT NULL,
    PRIMARY KEY (game_id, genre_id),
    CONSTRAINT fk_gamegenres_game
        FOREIGN KEY (game_id)
        REFERENCES Games(game_id)
        ON DELETE CASCADE,
    CONSTRAINT fk_gamegenres_genre
        FOREIGN KEY (genre_id)
        REFERENCES Genres(genre_id)
        ON DELETE CASCADE
) ENGINE=InnoDB;

-- many-to-many between Users and Games: one row is one game a user owns.
-- Has its own id because PlaySessions points at it.
CREATE TABLE Library (
    library_id INT NOT NULL AUTO_INCREMENT,
    user_id INT NOT NULL,
    game_id INT NOT NULL,
    platform_id INT NOT NULL,
    status ENUM('backlog', 'playing', 'completed', 'dropped') NOT NULL DEFAULT 'backlog',
    rating INT,  -- NULL = not rated yet
    added_on DATE NOT NULL,
    PRIMARY KEY (library_id),
    CONSTRAINT uq_library_user_game UNIQUE (user_id, game_id),
    CONSTRAINT chk_library_rating CHECK (rating BETWEEN 1 AND 10),
    -- a game or platform that is in someone's library can't be deleted
    CONSTRAINT fk_library_user
        FOREIGN KEY (user_id)
        REFERENCES Users(user_id)
        ON DELETE CASCADE,
    CONSTRAINT fk_library_game
        FOREIGN KEY (game_id)
        REFERENCES Games(game_id)
        ON DELETE RESTRICT,
    CONSTRAINT fk_library_platform
        FOREIGN KEY (platform_id)
        REFERENCES Platforms(platform_id)
        ON DELETE RESTRICT
) ENGINE=InnoDB;

-- one-to-many: a library row has many play sessions
CREATE TABLE PlaySessions (
    session_id INT NOT NULL AUTO_INCREMENT,
    library_id INT NOT NULL,
    played_on DATE NOT NULL,
    minutes INT NOT NULL,
    PRIMARY KEY (session_id),
    CONSTRAINT chk_playsessions_minutes CHECK (minutes > 0),
    CONSTRAINT fk_playsessions_library
        FOREIGN KEY (library_id)
        REFERENCES Library(library_id)
        ON DELETE CASCADE
) ENGINE=InnoDB;

-- Views

-- Library with names instead of ids and total minutes played.
-- LEFT JOIN so games without play sessions are still listed (total_minutes is NULL).
CREATE OR REPLACE VIEW v_library_overview AS
SELECT l.library_id,
       g.game_id,
       u.username,
       g.title,
       p.platform_name,
       l.status,
       l.rating,
       l.added_on,
       SUM(s.minutes) AS total_minutes
FROM Library AS l
INNER JOIN Users AS u ON u.user_id = l.user_id
INNER JOIN Games AS g ON g.game_id = l.game_id
INNER JOIN Platforms AS p ON p.platform_id = l.platform_id
LEFT JOIN PlaySessions AS s ON s.library_id = l.library_id
GROUP BY l.library_id, g.game_id, u.username, g.title, p.platform_name, l.status, l.rating, l.added_on;

-- Owners and average rating per game.
-- LEFT JOIN so games nobody owns are still listed, with 0 owners.
CREATE OR REPLACE VIEW v_game_stats AS
SELECT g.game_id,
       g.title,
       COUNT(l.library_id) AS owners,
       AVG(l.rating) AS avg_rating
FROM Games AS g
LEFT JOIN Library AS l ON l.game_id = g.game_id
GROUP BY g.game_id, g.title;

-- Stored procedure

-- Owners and average rating for one game.
-- SQL SECURITY INVOKER: it runs with the rights of the user who calls it.
DELIMITER $$
CREATE PROCEDURE p_get_game_stats(IN p_game_id INT)
    READS SQL DATA
    SQL SECURITY INVOKER
BEGIN
    SELECT v.game_id, v.title, v.owners, v.avg_rating
    FROM v_game_stats AS v
    WHERE v.game_id = p_game_id;
END $$
DELIMITER ;

-- The app logs in as this user instead of root.
-- It can read and change rows here and call the procedure, nothing else.
CREATE USER IF NOT EXISTS 'game_app'@'%' IDENTIFIED BY 'game_app_pw';
GRANT SELECT, INSERT, UPDATE, DELETE ON GameLibraryDB.* TO 'game_app'@'%';
GRANT EXECUTE ON PROCEDURE GameLibraryDB.p_get_game_stats TO 'game_app'@'%';
