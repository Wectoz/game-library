# Game library: the same app as app/app.py, but as a web page.
# Run with: python web/web.py
# It opens in its own window. The address is http://localhost:5000
#
# All the SQL is in app/app.py. This file only shows the page and reads the forms.
# static/app.js sends the buttons on the game cards without loading the page again.
import os
import shutil
import subprocess
import sys
import threading
import webbrowser
from inspect import cleandoc

import mysql.connector
from flask import Flask, flash, redirect, render_template, request, session, url_for

# app.py is in the app folder next to this one
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "app"))
import app

URL = "http://localhost:5000"

web = Flask(__name__)
# Signs the login cookie. The key is saved in a file, so a restart doesn't log everyone out.
KEY_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "secret_key")
if not os.path.exists(KEY_FILE):
    # 0o600: only you can read the file
    with open(os.open(KEY_FILE, os.O_WRONLY | os.O_CREAT, 0o600), "wb") as f:
        f.write(os.urandom(32))
with open(KEY_FILE, "rb") as f:
    web.secret_key = f.read()
# shortcut: no CSRF tokens and no https, fine on your own computer,
# add both before putting this on a real server


class Recorder:
    # works like the normal cursor, but also saves each SQL query so the page can show it
    def __init__(self, cur):
        self.cur = cur

    def execute(self, sql, params=()):
        self.cur.execute(sql, params)
        # statement is the query as it was sent, with the values filled in.
        # A new user is shown with %s instead, so the password hash never reaches the page.
        shown = sql if "INSERT INTO Users" in sql else self.cur.statement
        flash(cleandoc(shown), "sql")

    def __getattr__(self, name):
        return getattr(self.cur, name)


def run(query, *args):
    # opens a connection, runs one of the functions from app.py and saves the change
    db = app.connect()
    cur = Recorder(db.cursor())
    try:
        result = query(cur, *args)
        db.commit()
        return result
    finally:
        cur.close()
        db.close()


def change(done, query, *args):
    # runs a query that changes something and tells the user how it went
    if None in args:
        flash("Please fill in a number.", "error")
        return
    try:
        changed = run(query, *args)
    except mysql.connector.Error as err:
        # for example: the game is already in the library, or the rating is outside 1-10
        flash(f"The database refused that: {err.msg}", "error")
        return
    if changed == 0:
        flash("That game is not in your library.", "error")
    else:
        flash(done, "ok")


@web.template_filter()
def hue(title):
    # the colour of a game's cover. The same title always gets the same colour.
    return sum(ord(letter) for letter in title) * 37 % 360


@web.template_global()
def cover(game_id):
    # the address of the game's cover picture, or None if get_covers.py found none
    name = f"covers/{game_id}.jpg"
    if os.path.exists(os.path.join(web.static_folder, name)):
        return url_for("static", filename=name)


@web.before_request
def need_login():
    # the buttons that change the library only work when you are logged in
    if request.method == "POST" and request.endpoint not in ("login", "register") and "user_id" not in session:
        return redirect(url_for("index"))


def sign_in(user_id, username):
    session["user_id"] = user_id
    session["username"] = username
    # With the box ticked the cookie is kept for 31 days (Flask's default).
    # Without it the cookie is gone when the browser closes.
    session.permanent = "keep" in request.form


def back():
    # goes back to the page the form was sent from
    page = request.referrer or ""
    # only to our own pages, never to an address on another site
    return redirect(page if page.startswith(request.host_url) else url_for("index"))


@web.after_request
def keep_covers(response):
    # a cover never changes, so the browser can keep it for a day and not ask for it again
    if request.path.startswith("/static/covers/"):
        response.cache_control.no_cache = None
        response.cache_control.max_age = 86400
    return response


@web.get("/")
def index():
    if "user_id" not in session:
        return render_template("page.html", user=None)

    username = session["username"]
    # each row: game_id, title, platform, status, rating, total_minutes
    library = run(app.show_library, username)

    if request.args.get("view") == "browse":
        q = request.args.get("q", "")
        # shortcut: every match on one page that you scroll, at most 500 games.
        # Load more while scrolling if the database gets more games than that.
        return render_template(
            "page.html", user=username, view="browse", q=q,
            results=run(app.search_games, q, 1, 500),
            owned=[row[0] for row in library],
            platforms=run(app.list_platforms),
        )

    statuses = [row[3] for row in library]
    stats = [
        (len(library), "games"),
        (round(sum(row[5] or 0 for row in library) / 60), "hours played"),
        (statuses.count("playing"), "playing now"),
        (statuses.count("completed"), "completed"),
    ]
    return render_template(
        "page.html", user=username, view="library", library=library,
        statuses=app.STATUSES, stats=stats,
    )


@web.post("/login")
def login():
    username = request.form.get("username", "").strip()
    user_id = run(app.log_in, username, request.form.get("password", ""))
    if user_id is None:
        flash("Wrong username or password.", "error")
    else:
        sign_in(user_id, username)
    return redirect(url_for("index"))


@web.post("/register")
def register():
    username = request.form.get("username", "").strip()
    email = request.form.get("email", "").strip()
    password = request.form.get("password", "")
    problem = app.check_new_user(username, email, password)
    if problem:
        flash(problem, "error")
        return redirect(url_for("index"))
    try:
        sign_in(run(app.register, username, email, password), username)
    except mysql.connector.Error as err:
        # for example: the username or email is taken
        flash(f"The database refused that: {err.msg}", "error")
    return redirect(url_for("index"))


@web.post("/logout")
def logout():
    session.clear()
    return redirect(url_for("index"))


@web.post("/add")
def add():
    change("Added to your library.", app.add_game, session["user_id"],
           request.form.get("game_id", type=int), request.form.get("platform_id", type=int))
    return back()


@web.post("/update")
def update():
    status = request.form.get("status")
    rating = request.form.get("rating", "").strip()
    if status not in app.STATUSES or (rating and not rating.isdigit()):
        flash("Not a valid status or rating.", "error")
        return back()
    # an unchanged row counts as 0 changed rows, so the message is fixed here
    try:
        run(app.update_game, session["user_id"], request.form.get("game_id", type=int),
            status, int(rating) if rating else None)
        flash("Saved.", "ok")
    except mysql.connector.Error as err:
        flash(f"The database refused that: {err.msg}", "error")
    return back()


@web.post("/play")
def play():
    change("Play session saved.", app.log_session, session["user_id"],
           request.form.get("game_id", type=int), request.form.get("minutes", type=int))
    return back()


@web.post("/remove")
def remove():
    change("Removed from your library.", app.remove_game, session["user_id"],
           request.form.get("game_id", type=int))
    return back()


def open_window():
    # Opens the page in its own window, without tabs or address bar, so it
    # feels like a normal program. This needs Chrome or Edge. If neither is
    # found, the page opens as a normal browser tab instead.
    names = ["google-chrome", "chrome", "msedge", "chromium", "chromium-browser"]
    folders = [os.environ.get(v) for v in ("PROGRAMFILES", "PROGRAMFILES(X86)", "LOCALAPPDATA")]
    exes = [r"Google\Chrome\Application\chrome.exe", r"Microsoft\Edge\Application\msedge.exe"]
    found = [shutil.which(name) for name in names]
    found += [os.path.join(folder, exe) for folder in folders if folder for exe in exes]
    for browser in found:
        if browser and os.path.exists(browser):
            subprocess.Popen([browser, f"--app={URL}", "--window-size=1280,860"])
            return
    webbrowser.open(URL)


if __name__ == "__main__":
    threading.Timer(1, open_window).start()  # wait a second so the server is up first
    web.run(port=5000)
