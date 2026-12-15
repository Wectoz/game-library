# Downloads a cover picture for each game to web/static/covers/<game_id>.jpg
# Run with: python web/get_covers.py  (needs the database running, and internet)
# It looks on Steam first and then on Wikipedia. A game it can't find keeps its coloured cover.
# The pictures belong to the game publishers, so the folder is left out of git.
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "app"))
import app

FOLDER = os.path.join(HERE, "static", "covers")
STEAM_SEARCH = "https://store.steampowered.com/api/storesearch/?cc=us&l=en&term="
STEAM_COVER = "https://shared.cloudflare.steamstatic.com/store_item_assets/steam/apps/{}/library_600x900.jpg"
WIKIPEDIA = "https://en.wikipedia.org/api/rest_v1/page/summary/"


def fetch(url):
    request = urllib.request.Request(url, headers={"User-Agent": "game-library-school-project"})
    with urllib.request.urlopen(request, timeout=20) as answer:
        return answer.read()


def plain(text):
    # "EA SPORTS FC™ 24" and "EA Sports FC 24" should count as the same title
    return re.sub(r"[^a-z0-9]", "", text.lower())


def from_steam(title):
    found = json.loads(fetch(STEAM_SEARCH + urllib.parse.quote(title)))
    for item in found["items"]:
        if plain(item["name"]) == plain(title):
            return fetch(STEAM_COVER.format(item["id"]))


def from_wikipedia(title):
    for page in (title + " (video game)", title):
        try:
            info = json.loads(fetch(WIKIPEDIA + urllib.parse.quote(page.replace(" ", "_"), safe="")))
        except urllib.error.HTTPError:
            continue
        # the description stops us from taking the picture of a film or a book with the same name
        if "video game" in info.get("description", "") and "originalimage" in info:
            return fetch(info["originalimage"]["source"])


def all_games(cur):
    page = 1
    while rows := app.search_games(cur, "", page):
        yield from rows
        page += 1


def main():
    os.makedirs(FOLDER, exist_ok=True)
    db = app.connect()
    cur = db.cursor()
    missing = []
    for game_id, title, _, _ in list(all_games(cur)):
        path = os.path.join(FOLDER, f"{game_id}.jpg")
        if os.path.exists(path):
            continue
        picture = None
        for source in (from_steam, from_wikipedia):
            try:
                picture = source(title)
            except (urllib.error.URLError, TimeoutError, ValueError):
                picture = None
            # only keep it if it really is a picture (JPEG, PNG or WebP)
            if picture and picture.startswith((b"\xff\xd8\xff", b"\x89PNG", b"RIFF")):
                break
            picture = None
        if picture:
            # shortcut: always named .jpg, also for PNG and WebP. Browsers read the real type from the file.
            with open(path, "wb") as f:
                f.write(picture)
            print("ok     ", title)
        else:
            missing.append(title)
            print("missing", title)
        time.sleep(0.3)  # be polite to the two sites
    cur.close()
    db.close()
    print(f"\n{len(missing)} games without a picture: {', '.join(missing)}")


if __name__ == "__main__":
    main()
