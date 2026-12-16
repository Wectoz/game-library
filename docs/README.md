# Game Library

A MySQL 8 database for keeping track of the games you own: which platform
you have them on, what you are playing, what you have finished, how long you
played and what rating you gave.

The web page, with your library and the search for games to add:

<img src="images/library.png" alt="The library page" width="49%"> <img src="images/search.png" alt="The search page" width="49%">

## Files

| File | What it is |
|---|---|
| `database/schema.sql` | creates the database, the tables, two views, a stored procedure and the user the app logs in as |
| `database/data.sql` | the test data |
| `database/queries.sql` | example queries |
| `database/database-diagram.png` | the ER diagram |
| `database/GameLibraryDB.erd.json` | the ER diagram as a file for the ERD Editor extension in VS Code |
| `compose.yaml` | starts MySQL with Docker and loads the two SQL files |
| `app/` | a small terminal app. All the SQL the app uses is in `app/app.py` |
| `web/` | the same app as a web page that looks like a game launcher. No SQL here |
| `docs/reflektion.md` | my reflection on the design choices (in Swedish) |

## The database

![ER diagram](../database/database-diagram.png)

| Table | What it holds |
|---|---|
| `Users` | username, email, password hash, date they joined |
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

## Design choices

- Genres and platforms are their own tables, so each name is only stored once.
- `Library` has its own id because `PlaySessions` points at it. A user still
  can't add the same game twice.
- `GameGenres` has no id of its own. The two columns together are the key.
- The platform is saved on the library row, since a game can be on several
  platforms. A user can only have a game on one platform.
- `status` is an ENUM because the list is short and doesn't change.
- `rating` can be empty (NULL), which means not rated yet.
- Play time is not saved. It is added up from `PlaySessions` in a view.
- Deleting a user also deletes their library and sessions. A game or platform
  can't be deleted while someone has it in their library.
- `Games.title` has an index because the app sorts by title.
- `p_get_game_stats` is a stored procedure that returns the owners and average
  rating for one game. It reads from the view `v_game_stats`.

## Security

- **Permissions:** the app logs in as `game_app`, not root. It can read and
  change rows in `GameLibraryDB` but can't drop tables or create users.
- **SQL injection:** every query in `app/app.py` uses `%s` placeholders, so
  what the user types is sent as a value and never as SQL.
- **Referential integrity:** foreign keys stop rows from pointing at a user,
  game or platform that doesn't exist.
- **Passwords:** the database only stores a hash of each password, made with
  scrypt and a random salt in `app/app.py`. A hash can't be turned back into
  the password.
- **Not included:** the database password is written in `schema.sql`, and the
  web page has no https. That is fine for a school project but not for a
  real system.

## How to run it

You need Docker and Python 3. Run the commands from the project folder, the
one above `docs/`. Start MySQL:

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

If pip refuses to install outside a virtual environment, make one first:
`python3 -m venv .venv` and `source .venv/bin/activate`.

Or as a web page on http://localhost:5000:

```bash
pip install -r web/requirements.txt
python web/web.py
```

Log in with a username from the test data, for example `nightowl`.
Every test user has the password `password`. You can also register a new user.

On the web page you can:

- see your library as a grid of covers, with your hours and status
- search for games and add them
- change status and rating, log play time and remove a game
- tick "Keep me signed in" to stay logged in for 31 days
- open "Show the SQL behind this page" to see the queries the page just ran

Each game has a coloured cover. To get real cover pictures, run
`python web/get_covers.py` once. It downloads them from Steam and Wikipedia.

Quick checks: `python app/test_app.py` and `python web/test_web.py`. They are
written for the test data. They use `nightowl` and game 40, Battlefield 1,
and remove that game from `nightowl`'s library when they are done.

## AI disclaimer

AI was used for the test data (`database/data.sql`), for the web page in
`web/`, and for the password and register code in `app/app.py`.

The games in the test data are real. The users, emails, ratings and play
sessions are made up, and every test user has the same password. The cover
pictures belong to the game publishers and are not part of this repository.
They are only visible in the screenshots above.
