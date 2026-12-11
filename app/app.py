# Game library: a small command line app that uses the database.
# Run with: python app/app.py
#
# Every query uses %s placeholders. What the user types is sent to MySQL
# as data, separately from the SQL text, so it can never change the query.
# That is what protects against SQL injection.
import os

import mysql.connector

PAGE_SIZE = 10
STATUSES = ["backlog", "playing", "completed", "dropped"]


def connect():
    # The app logs in as game_app, which can only read and change rows.
    # The values can be changed with environment variables.
    return mysql.connector.connect(
        host=os.environ.get("GAME_DB_HOST", "127.0.0.1"),
        port=int(os.environ.get("GAME_DB_PORT", "3308")),
        user=os.environ.get("GAME_DB_USER", "game_app"),
        password=os.environ.get("GAME_DB_PASSWORD", "game_app_pw"),
        database="GameLibraryDB",
    )


def find_user(cur, username):
    cur.execute(
        "SELECT u.user_id FROM Users AS u WHERE u.username = %s",
        (username,),
    )
    row = cur.fetchone()
    return row[0] if row else None


def search_games(cur, text, page):
    cur.execute(
        """SELECT g.game_id, g.title, g.developer, g.release_year
           FROM Games AS g
           WHERE g.title LIKE %s
           ORDER BY g.title ASC
           LIMIT %s OFFSET %s""",
        (f"%{text}%", PAGE_SIZE, (page - 1) * PAGE_SIZE),
    )
    return cur.fetchall()


def show_library(cur, username):
    cur.execute(
        """SELECT v.game_id, v.title, v.platform_name, v.status, v.rating, v.total_minutes
           FROM v_library_overview AS v
           WHERE v.username = %s
           ORDER BY v.title ASC""",
        (username,),
    )
    return cur.fetchall()


def list_platforms(cur):
    cur.execute(
        "SELECT p.platform_id, p.platform_name FROM Platforms AS p ORDER BY p.platform_id ASC"
    )
    return cur.fetchall()


def add_game(cur, user_id, game_id, platform_id):
    cur.execute(
        """INSERT INTO Library (user_id, game_id, platform_id, status, added_on)
           VALUES (%s, %s, %s, 'backlog', CURRENT_DATE)""",
        (user_id, game_id, platform_id),
    )


def update_game(cur, user_id, game_id, status, rating):
    cur.execute(
        """UPDATE Library AS l
           SET status = %s, rating = %s
           WHERE l.user_id = %s AND l.game_id = %s""",
        (status, rating, user_id, game_id),
    )
    return cur.rowcount


def log_session(cur, user_id, game_id, minutes):
    cur.execute(
        """SELECT l.library_id FROM Library AS l
           WHERE l.user_id = %s AND l.game_id = %s""",
        (user_id, game_id),
    )
    row = cur.fetchone()
    if row is None:
        return 0
    cur.execute(
        """INSERT INTO PlaySessions (library_id, played_on, minutes)
           VALUES (%s, CURRENT_DATE, %s)""",
        (row[0], minutes),
    )
    return cur.rowcount


def remove_game(cur, user_id, game_id):
    cur.execute(
        "DELETE FROM Library AS l WHERE l.user_id = %s AND l.game_id = %s",
        (user_id, game_id),
    )
    return cur.rowcount


def ask_int(prompt, allow_empty=False):
    while True:
        text = input(prompt).strip()
        if text == "" and allow_empty:
            return None
        if text.isdigit():
            return int(text)
        print("Please type a number.")


def print_rows(rows):
    if not rows:
        print("  (nothing found)")
    for row in rows:
        print("  " + " | ".join("-" if v is None else str(v) for v in row))


MENU = """
1. Search games
2. Show my library
3. Add a game to my library
4. Change status and rating
5. Log a play session
6. Remove a game from my library
0. Quit"""


def main():
    db = connect()
    cur = db.cursor()

    username = input("Username: ").strip()
    user_id = find_user(cur, username)
    if user_id is None:
        print("No user with that name.")
        return

    while True:
        print(MENU)
        choice = input("> ").strip()
        try:
            if choice == "0":
                break
            elif choice == "1":
                text = input("Title contains: ")
                page = ask_int("Page (empty = 1): ", allow_empty=True) or 1
                print_rows(search_games(cur, text, page))
            elif choice == "2":
                print_rows(show_library(cur, username))
            elif choice == "3":
                game_id = ask_int("Game id: ")
                print_rows(list_platforms(cur))
                platform_id = ask_int("Platform id: ")
                add_game(cur, user_id, game_id, platform_id)
                print("Added.")
            elif choice == "4":
                game_id = ask_int("Game id: ")
                status = input(f"Status ({', '.join(STATUSES)}): ").strip()
                if status not in STATUSES:
                    print("Not a valid status.")
                    continue
                rating = ask_int("Rating 1-10 (empty = no rating): ", allow_empty=True)
                changed = update_game(cur, user_id, game_id, status, rating)
                print("Updated." if changed else "Nothing changed. Is the game in your library?")
            elif choice == "5":
                game_id = ask_int("Game id: ")
                minutes = ask_int("Minutes played: ")
                saved = log_session(cur, user_id, game_id, minutes)
                print("Saved." if saved else "That game is not in your library.")
            elif choice == "6":
                game_id = ask_int("Game id: ")
                removed = remove_game(cur, user_id, game_id)
                print("Removed." if removed else "That game is not in your library.")
            else:
                print("Pick a number from the menu.")
            db.commit()
        except mysql.connector.Error as err:
            # the database said no, for example the game is already in the
            # library, the rating is outside 1-10 or the game id doesn't exist
            db.rollback()
            print(f"The database refused that: {err.msg}")

    cur.close()
    db.close()


if __name__ == "__main__":
    main()
