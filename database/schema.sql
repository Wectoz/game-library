-- Game library: tables, views and the app user
-- Docker runs this file when the server starts for the first time (see compose.yaml).
-- This deletes the database first, so everything starts fresh.

DROP DATABASE IF EXISTS GameLibraryDB;
CREATE DATABASE GameLibraryDB;
USE GameLibraryDB;

CREATE TABLE Users (
    user_id INT NOT NULL AUTO_INCREMENT,
    username VARCHAR(30) NOT NULL,
    email VARCHAR(100) NOT NULL,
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

-- many-to-many: a game can have several genres and a genre has many games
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

-- many-to-many between users and games.
-- one row = one game that a user has in their library.
-- it has its own id (library_id) because PlaySessions points at it
CREATE TABLE Library (
    library_id INT NOT NULL AUTO_INCREMENT,
    user_id INT NOT NULL,
    game_id INT NOT NULL,
    platform_id INT NOT NULL,
    status ENUM('backlog', 'playing', 'completed', 'dropped') NOT NULL DEFAULT 'backlog',
    rating INT,                            -- NULL means not rated yet
    added_on DATE NOT NULL,
    PRIMARY KEY (library_id),
    -- a user can't add the same game twice
    CONSTRAINT uq_library_user_game UNIQUE (user_id, game_id),
    CONSTRAINT chk_library_rating CHECK (rating BETWEEN 1 AND 10),
    -- if a user is deleted their library goes too,
    -- but you can't delete a game or platform that someone is using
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

-- one-to-many: one library row has many play sessions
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

-- ------------------------------------------------------------
-- Views
-- ------------------------------------------------------------

-- A library with names instead of ids, plus how long each game has been played.
-- LEFT JOIN keeps games that have no play sessions yet. Their total_minutes is NULL.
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

-- How many people own each game and its average rating.
-- LEFT JOIN keeps games that nobody owns. They get 0 owners.
CREATE OR REPLACE VIEW v_game_stats AS
SELECT g.game_id,
       g.title,
       COUNT(l.library_id) AS owners,
       AVG(l.rating) AS avg_rating
FROM Games AS g
LEFT JOIN Library AS l ON l.game_id = g.game_id
GROUP BY g.game_id, g.title;

-- ------------------------------------------------------------
-- User for the app
-- ------------------------------------------------------------

-- The app and DBeaver log in as this user. Nobody logs in as root.
-- It can read and change rows in this database, but it can't drop tables,
-- create users or touch other databases.
CREATE USER IF NOT EXISTS 'game_app'@'%' IDENTIFIED BY 'game_app_pw';
GRANT SELECT, INSERT, UPDATE, DELETE ON GameLibraryDB.* TO 'game_app'@'%';
