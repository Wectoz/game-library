# Game library: the same app as app/app.py, but with a window to click in.
# Run with: python web/web.py
# It opens in its own window. The address is http://localhost:5000
#
# All the SQL is in app/app.py. This file only shows the page and reads the forms.
import os
import shutil
import subprocess
import sys
import threading
import webbrowser

import mysql.connector
from flask import Flask, flash, redirect, render_template, request, session, url_for

# app.py is in the app folder next to this one
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "app"))
import app

URL = "http://localhost:5000"

web = Flask(__name__)
# Signs the login cookie. A new key is made at every start, so a restart logs everyone out.
web.secret_key = os.urandom(16)
# shortcut: no passwords and no CSRF tokens, fine on your own computer,
# add both before putting this on a real server


def run(query, *args):
    # opens a connection, runs one of the functions from app.py and saves the change
    db = app.connect()
    cur = db.cursor()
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


def back(**where):
    # goes back to the page the form was sent from
    for name in ("view", "q", "page"):
        where.setdefault(name, request.form.get(name) or None)
    return redirect(url_for("index", **where))


@web.get("/")
def index():
    if "user_id" not in session:
        return render_template("page.html", user=None)

    username = session["username"]
    # each row: game_id, title, platform, status, rating, total_minutes
    library = run(app.show_library, username)

    if request.args.get("view") == "browse":
        q = request.args.get("q", "")
        page = max(request.args.get("page", 1, type=int), 1)
        return render_template(
            "page.html", user=username, view="browse", q=q, page=page,
            results=run(app.search_games, q, page),
            page_size=app.PAGE_SIZE,
            owned=[row[0] for row in library],
            platforms=run(app.list_platforms),
        )

    return render_template(
        "page.html", user=username, view="library", library=library,
        statuses=app.STATUSES,
    )


@web.post("/login")
def login():
    username = request.form.get("username", "").strip()
    user_id = run(app.find_user, username)
    if user_id is None:
        flash("No user with that name.", "error")
    else:
        session["user_id"] = user_id
        session["username"] = username
    return redirect(url_for("index"))


@web.post("/logout")
def logout():
    session.clear()
    return redirect(url_for("index"))


@web.post("/add")
def add():
    change("Added to your library.", app.add_game, session["user_id"],
           request.form.get("game_id", type=int), request.form.get("platform_id", type=int))
    # show the new game in the library
    return back(view=None, q=None, page=None)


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
