# Quick check of app.py against the test data. Run with: python app/test_app.py
# It uses user 1 and game 40 (Battlefield 1, which nobody owns) and cleans up after itself.
import mysql.connector

import app

db = app.connect()
cur = db.cursor()

assert app.log_in(cur, "anton.johansson", "password") == 1
assert app.log_in(cur, "anton.johansson", "wrong") is None
assert app.log_in(cur, "nobody", "password") is None
assert len(app.search_games(cur, "the", 1)) > 0
cur.execute("SELECT COUNT(u.user_id) FROM Users AS u")
users_before = cur.fetchone()[0]

# an SQL injection attempt is just a search text that matches nothing
assert app.search_games(cur, "'; DROP TABLE Users; --", 1) == []
assert app.log_in(cur, "' OR '1'='1", "password") is None
cur.execute("SELECT COUNT(u.user_id) FROM Users AS u")
assert cur.fetchone()[0] == users_before

cur.execute("DELETE FROM Users AS u WHERE u.username = 'new.user'")  # in case an earlier run stopped halfway
new_id = app.register(cur, "new.user", "new.user@example.com", "long enough")
assert app.log_in(cur, "new.user", "long enough") == new_id
assert app.log_in(cur, "new.user", "wrong") is None
cur.execute("SELECT u.password_hash FROM Users AS u WHERE u.user_id = %s", (new_id,))
assert "long enough" not in cur.fetchone()[0]  # the password itself is not stored
try:
    app.register(cur, "new.user", "other@example.com", "long enough")  # same username twice
    raise AssertionError("the database should have refused this")
except mysql.connector.Error:
    pass
cur.execute("DELETE FROM Users AS u WHERE u.user_id = %s", (new_id,))
assert app.check_new_user("new.user", "new.user@example.com", "short") is not None
assert app.check_new_user("new.user", "new.user@example.com", "long enough") is None

app.remove_game(cur, 1, 40)  # in case an earlier run stopped halfway
before = len(app.show_library(cur, "anton.johansson"))
app.add_game(cur, 1, 40, 1)
assert len(app.show_library(cur, "anton.johansson")) == before + 1

for bad in (lambda: app.add_game(cur, 1, 40, 1),             # same game twice
            lambda: app.update_game(cur, 1, 40, "playing", 11),  # rating over 10
            lambda: app.add_game(cur, 1, 9999, 1)):           # game doesn't exist
    try:
        bad()
        raise AssertionError("the database should have refused this")
    except mysql.connector.Error:
        pass

assert app.update_game(cur, 1, 40, "completed", 8) == 1
assert app.log_session(cur, 1, 40, 60) == 1
assert app.log_session(cur, 1, 39999, 60) == 0
assert app.remove_game(cur, 1, 40) == 1
assert len(app.show_library(cur, "anton.johansson")) == before

# the app user is not allowed to drop tables
try:
    cur.execute("DROP TABLE PlaySessions")
    raise AssertionError("game_app should not be able to drop tables")
except mysql.connector.Error:
    pass

db.commit()
print("all checks passed")
