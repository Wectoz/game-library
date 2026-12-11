# Game Library

A MySQL 8 database for keeping track of the games you own: which platform
you have them on, what you are playing, what you have finished, how long you
played and what rating you gave.

## Files

| File | What it is |
|---|---|
| `database/schema.sql` | creates the database, the tables, two views and the user the app logs in as |
| `database/data.sql` | the test data |
| `database/queries.sql` | example queries |
| `database/database-diagram.png` | the ER diagram |
| `database/generate_data.py` | makes `data.sql` |
| `compose.yaml` | starts MySQL with Docker and loads the two SQL files |
| `app/` | a small terminal app. All the SQL the app uses is in `app/app.py` |
| `web/` | the same app as a web page. No SQL here |

## The database

![ER diagram](database/database-diagram.png)

| Table | What it holds |
|---|---|
| `Users` | username, email, date they joined |
| `Games` | title, developer, release year |
| `Genres` | genre names |
| `Platforms` | platform name and who makes it |
| `GameGenres` | which genres a game has |
| `Library` | a game that a user owns, with platform, status, rating and date added |
| `PlaySessions` | one play session, with date and minutes played |

- **One-to-many:** a user has many library rows, and a library row has many play sessions.
- **Many-to-many:** games and genres, connected by `GameGenres`. Users and
  games are also many-to-many, connected by `Library`.

Rules the database checks:

- A user can't add the same game twice.
- A rating has to be between 1 and 10.
- If a user is deleted, their library and play sessions are deleted too.
- A game can't be deleted while someone has it in their library.

## How to run it

You need Docker and Python 3. Start MySQL:

```bash
docker compose up -d
```

The first time, this also creates the database from `schema.sql` and
`data.sql`. The server is on `127.0.0.1` port `3308`.

Nobody logs in as root. `schema.sql` creates the user `game_app` (password
`game_app_pw`), which can only read and change rows in `GameLibraryDB`. Use
that user in DBeaver and run `database/queries.sql` there.

To start over with fresh data: `docker compose down -v` and then
`docker compose up -d` again.

Run the app in the terminal:

```bash
pip install -r app/requirements.txt
python app/app.py
```

Or as a web page on http://localhost:5000:

```bash
pip install -r web/requirements.txt
python web/web.py
```

Log in with a username from the test data, for example `anton.johansson`.

## AI disclaimer

AI was used for the test data (`database/generate_data.py` and
`database/data.sql`) and for the web page in `web/`. The games in the test
data are real. The users, ratings and play sessions are made up.
