# Quick check of the web page against the test data. Run with: python web/test_web.py
# It uses user 1 and game 40 (Battlefield 1, which nobody owns) and cleans up after itself.
import web

db = web.app.connect()
cur = db.cursor()
cur.execute("DELETE FROM Users AS u WHERE u.username = 'web.test'")  # in case an earlier run stopped halfway
db.commit()


def page(answer):
    return answer.get_data(as_text=True)


c = web.web.test_client()

# not logged in: the buttons do nothing
c.post("/add", data={"game_id": 40, "platform_id": 1})
assert "Log in" in page(c.get("/"))

who = {"username": "nightowl", "password": "password"}
assert "Wrong username or password" in page(c.post("/login", data={**who, "password": "wrong"}, follow_redirects=True))
assert "Expires=" not in c.post("/login", data=who).headers["Set-Cookie"]
assert "Expires=" in c.post("/login", data={**who, "keep": "on"}).headers["Set-Cookie"]  # keep me signed in

assert "Battlefield 1" not in page(c.get("/"))
assert "Added to your library" in page(c.post("/add", data={"game_id": 40, "platform_id": 1}, follow_redirects=True))
assert "Playing · 7/10" in page(c.post("/update", data={"game_id": 40, "status": "playing", "rating": "7"}, follow_redirects=True))
assert "Play session saved" in page(c.post("/play", data={"game_id": 40, "minutes": 30}, follow_redirects=True))
assert "Battlefield 1" not in page(c.post("/remove", data={"game_id": 40}, follow_redirects=True))

# a form sends you back to the page you came from, but never to another site
came_from = "http://localhost/?view=browse&q=battlefield"
assert c.post("/remove", data={"game_id": 40}, headers={"Referer": came_from}).headers["Location"] == came_from
assert c.post("/remove", data={"game_id": 40}, headers={"Referer": "http://other.example/"}).headers["Location"] == "/"

c.post("/logout")
new = {"username": "web.test", "email": "web.test@example.com", "password": "long enough"}
assert "at least 8" in page(c.post("/register", data={**new, "password": "short"}, follow_redirects=True))
registered = page(c.post("/register", data=new, follow_redirects=True))
assert "Your library is empty" in registered
cur.execute("SELECT u.password_hash FROM Users AS u WHERE u.username = 'web.test'")
assert cur.fetchone()[0] not in registered  # the SQL panel does not show the password hash
c.post("/logout")
assert "Duplicate entry" in page(c.post("/register", data=new, follow_redirects=True))  # same username twice

cur.execute("DELETE FROM Users AS u WHERE u.username = 'web.test'")
db.commit()
print("all checks passed")
