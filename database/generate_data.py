# Makes the test data and writes it to data.sql
# Run with: python3 generate_data.py
# Every test user gets the password: password
# The seed is fixed so we get the same data every time.
import os
import random
import sys
from datetime import date, timedelta

# hash_password is in app.py, in the app folder next to this one
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "app"))
import app

random.seed(42)

PLATFORMS = [
    ("PC", "Various"),
    ("PlayStation 5", "Sony"),
    ("PlayStation 4", "Sony"),
    ("Xbox Series X", "Microsoft"),
    ("Nintendo Switch", "Nintendo"),
]

GENRES = ["Action", "Adventure", "RPG", "Strategy", "Simulation", "Puzzle",
          "Platformer", "Horror", "Sports", "Indie", "Shooter", "Open World"]

# title, developer, year, genres
GAMES = [
    ("The Witcher 3: Wild Hunt", "CD Projekt Red", 2015, ["RPG", "Open World", "Adventure"]),
    ("Elden Ring", "FromSoftware", 2022, ["RPG", "Action", "Open World"]),
    ("Minecraft", "Mojang Studios", 2011, ["Adventure", "Simulation", "Open World"]),
    ("Hades", "Supergiant Games", 2020, ["Action", "Indie", "RPG"]),
    ("Stardew Valley", "ConcernedApe", 2016, ["Simulation", "Indie", "RPG"]),
    ("Hollow Knight", "Team Cherry", 2017, ["Platformer", "Indie", "Action"]),
    ("Celeste", "Maddy Makes Games", 2018, ["Platformer", "Indie"]),
    ("Portal 2", "Valve", 2011, ["Puzzle", "Adventure"]),
    ("Baldur's Gate 3", "Larian Studios", 2023, ["RPG", "Strategy", "Adventure"]),
    ("Red Dead Redemption 2", "Rockstar Games", 2018, ["Action", "Open World", "Adventure"]),
    ("God of War", "Santa Monica Studio", 2018, ["Action", "Adventure"]),
    ("The Legend of Zelda: Breath of the Wild", "Nintendo", 2017, ["Adventure", "Open World", "Action"]),
    ("Super Mario Odyssey", "Nintendo", 2017, ["Platformer", "Adventure"]),
    ("Civilization VI", "Firaxis Games", 2016, ["Strategy"]),
    ("Cities: Skylines", "Colossal Order", 2015, ["Simulation", "Strategy"]),
    ("Resident Evil 4", "Capcom", 2023, ["Horror", "Action", "Shooter"]),
    ("Alan Wake 2", "Remedy Entertainment", 2023, ["Horror", "Adventure"]),
    ("Doom Eternal", "id Software", 2020, ["Shooter", "Action"]),
    ("Halo Infinite", "343 Industries", 2021, ["Shooter", "Action"]),
    ("EA Sports FC 24", "EA Vancouver", 2023, ["Sports"]),
    ("Rocket League", "Psyonix", 2015, ["Sports", "Action"]),
    ("Cyberpunk 2077", "CD Projekt Red", 2020, ["RPG", "Open World", "Shooter"]),
    ("Disco Elysium", "ZA/UM", 2019, ["RPG", "Indie", "Adventure"]),
    ("Outer Wilds", "Mobius Digital", 2019, ["Adventure", "Puzzle", "Indie"]),
    ("Tetris Effect", "Monstars", 2018, ["Puzzle"]),
    ("Dark Souls III", "FromSoftware", 2016, ["RPG", "Action"]),
    ("Sekiro: Shadows Die Twice", "FromSoftware", 2019, ["Action", "Adventure"]),
    ("Valheim", "Iron Gate Studio", 2021, ["Adventure", "Indie", "Open World"]),
    ("It Takes Two", "Hazelight Studios", 2021, ["Platformer", "Adventure", "Puzzle"]),
    ("Factorio", "Wube Software", 2020, ["Strategy", "Simulation", "Indie"]),
    ("Animal Crossing: New Horizons", "Nintendo", 2020, ["Simulation"]),
    ("The Last of Us Part II", "Naughty Dog", 2020, ["Action", "Adventure", "Horror"]),
    ("Spider-Man 2", "Insomniac Games", 2023, ["Action", "Open World"]),
    ("Forza Horizon 5", "Playground Games", 2021, ["Sports", "Open World"]),
    ("Slay the Spire", "Mega Crit", 2019, ["Strategy", "Indie"]),
    ("Dead Cells", "Motion Twin", 2018, ["Action", "Platformer", "Indie"]),
    ("Subnautica", "Unknown Worlds", 2018, ["Adventure", "Horror", "Open World"]),
    ("Crusader Kings III", "Paradox Development Studio", 2020, ["Strategy", "RPG", "Simulation"]),
    ("Little Nightmares", "Tarsier Studios", 2017, ["Horror", "Platformer", "Puzzle"]),
    ("Battlefield 1", "DICE", 2016, ["Shooter", "Action"]),
]

# Added later. They get their library rows in a second round further down,
# so the rows for the first 40 games stay the same as before.
MORE_GAMES = [
    ("Grand Theft Auto V", "Rockstar North", 2013, ["Action", "Open World"]),
    ("The Elder Scrolls V: Skyrim", "Bethesda Game Studios", 2011, ["RPG", "Open World"]),
    ("Fallout 4", "Bethesda Game Studios", 2015, ["RPG", "Open World", "Shooter"]),
    ("Mass Effect 2", "BioWare", 2010, ["RPG", "Shooter"]),
    ("Half-Life 2", "Valve", 2004, ["Shooter", "Action"]),
    ("BioShock", "2K Boston", 2007, ["Shooter", "Horror"]),
    ("Dishonored", "Arkane Studios", 2012, ["Action", "Adventure"]),
    ("Horizon Zero Dawn", "Guerrilla Games", 2017, ["Action", "RPG", "Open World"]),
    ("Ghost of Tsushima", "Sucker Punch Productions", 2020, ["Action", "Open World", "Adventure"]),
    ("Bloodborne", "FromSoftware", 2015, ["RPG", "Action", "Horror"]),
    ("Persona 5 Royal", "Atlus", 2019, ["RPG"]),
    ("Final Fantasy VII Remake", "Square Enix", 2020, ["RPG", "Action"]),
    ("Monster Hunter: World", "Capcom", 2018, ["Action", "RPG"]),
    ("Super Smash Bros. Ultimate", "Bandai Namco Studios", 2018, ["Action"]),
    ("Mario Kart 8 Deluxe", "Nintendo", 2017, ["Sports"]),
    ("The Legend of Zelda: Tears of the Kingdom", "Nintendo", 2023, ["Adventure", "Open World", "Action"]),
    ("Metroid Dread", "MercurySteam", 2021, ["Action", "Platformer"]),
    ("Splatoon 3", "Nintendo", 2022, ["Shooter", "Action"]),
    ("Terraria", "Re-Logic", 2011, ["Adventure", "Indie", "Platformer"]),
    ("Undertale", "Toby Fox", 2015, ["RPG", "Indie"]),
    ("Cuphead", "Studio MDHR", 2017, ["Platformer", "Indie", "Action"]),
    ("Ori and the Will of the Wisps", "Moon Studios", 2020, ["Platformer", "Adventure"]),
    ("Inside", "Playdead", 2016, ["Puzzle", "Platformer", "Indie"]),
    ("Return of the Obra Dinn", "Lucas Pope", 2018, ["Puzzle", "Indie", "Adventure"]),
    ("The Witness", "Thekla", 2016, ["Puzzle", "Indie"]),
    ("Among Us", "Innersloth", 2018, ["Indie", "Strategy"]),
    ("Vampire Survivors", "poncle", 2022, ["Action", "Indie"]),
    ("Deep Rock Galactic", "Ghost Ship Games", 2020, ["Shooter", "Indie"]),
    ("Satisfactory", "Coffee Stain Studios", 2024, ["Simulation", "Strategy", "Open World"]),
    ("RimWorld", "Ludeon Studios", 2018, ["Simulation", "Strategy", "Indie"]),
    ("Stellaris", "Paradox Development Studio", 2016, ["Strategy", "Simulation"]),
    ("XCOM 2", "Firaxis Games", 2016, ["Strategy"]),
    ("Age of Empires IV", "Relic Entertainment", 2021, ["Strategy"]),
    ("Total War: Warhammer III", "Creative Assembly", 2022, ["Strategy"]),
    ("The Sims 4", "Maxis", 2014, ["Simulation"]),
    ("Microsoft Flight Simulator", "Asobo Studio", 2020, ["Simulation"]),
    ("Gran Turismo 7", "Polyphony Digital", 2022, ["Sports", "Simulation"]),
    ("NBA 2K24", "Visual Concepts", 2023, ["Sports"]),
    ("Resident Evil Village", "Capcom", 2021, ["Horror", "Action", "Shooter"]),
    ("Dead Space", "Motive Studio", 2023, ["Horror", "Shooter", "Action"]),
    ("Silent Hill 2", "Bloober Team", 2024, ["Horror", "Adventure"]),
    ("Control", "Remedy Entertainment", 2019, ["Action", "Adventure", "Shooter"]),
    ("Death Stranding", "Kojima Productions", 2019, ["Action", "Adventure", "Open World"]),
    ("Star Wars Jedi: Survivor", "Respawn Entertainment", 2023, ["Action", "Adventure"]),
    ("Apex Legends", "Respawn Entertainment", 2019, ["Shooter", "Action"]),
    ("Overwatch 2", "Blizzard Entertainment", 2022, ["Shooter", "Action"]),
    ("Counter-Strike 2", "Valve", 2023, ["Shooter"]),
    ("Diablo IV", "Blizzard Entertainment", 2023, ["RPG", "Action"]),
    ("Hogwarts Legacy", "Avalanche Software", 2023, ["RPG", "Open World", "Adventure"]),
    ("Starfield", "Bethesda Game Studios", 2023, ["RPG", "Open World", "Shooter"]),
    ("Balatro", "LocalThunk", 2024, ["Strategy", "Indie"]),
    ("Hades II", "Supergiant Games", 2025, ["Action", "Indie", "RPG"]),
    ("Astro Bot", "Team Asobi", 2024, ["Platformer", "Adventure"]),
    ("Pokémon Legends: Arceus", "Game Freak", 2022, ["RPG", "Adventure", "Open World"]),
    ("Xenoblade Chronicles 3", "Monolith Soft", 2022, ["RPG", "Open World"]),
    ("Fire Emblem: Three Houses", "Intelligent Systems", 2019, ["Strategy", "RPG"]),
    ("Lies of P", "Neowiz", 2023, ["RPG", "Action"]),
    ("Sea of Stars", "Sabotage Studio", 2023, ["RPG", "Indie"]),
    ("Dave the Diver", "Mintrocket", 2023, ["Adventure", "Simulation", "Indie"]),
    ("Helldivers 2", "Arrowhead Game Studios", 2024, ["Shooter", "Action"]),
]
ALL_GAMES = GAMES + MORE_GAMES

FIRST = ["erik", "anna", "lars", "maria", "johan", "sara", "karl", "emma", "oskar",
         "elin", "nils", "linnea", "viktor", "maja", "axel", "ida", "hugo", "klara",
         "filip", "alva", "anton", "ebba", "isak", "saga", "ludvig"]
LAST = ["andersson", "johansson", "karlsson", "nilsson", "eriksson", "larsson",
        "olsson", "persson", "svensson", "gustafsson", "lindberg", "bergstrom"]

# Games that only exist on some platforms (numbers are positions in PLATFORMS, starting at 1).
# Everything else can be on any platform.
NINTENDO, SONY, MICROSOFT = [5], [1, 2, 3], [1, 4]
EXCLUSIVE = {
    "The Legend of Zelda: Breath of the Wild": NINTENDO,
    "Super Mario Odyssey": NINTENDO,
    "Animal Crossing: New Horizons": NINTENDO,
    "God of War": SONY,
    "The Last of Us Part II": SONY,
    "Spider-Man 2": [1, 2],
    "Halo Infinite": MICROSOFT,
    "Forza Horizon 5": MICROSOFT,
    "Super Smash Bros. Ultimate": NINTENDO,
    "Mario Kart 8 Deluxe": NINTENDO,
    "The Legend of Zelda: Tears of the Kingdom": NINTENDO,
    "Metroid Dread": NINTENDO,
    "Splatoon 3": NINTENDO,
    "Pokémon Legends: Arceus": NINTENDO,
    "Xenoblade Chronicles 3": NINTENDO,
    "Fire Emblem: Three Houses": NINTENDO,
    "Horizon Zero Dawn": SONY,
    "Ghost of Tsushima": SONY,
    "Final Fantasy VII Remake": SONY,
    "Death Stranding": SONY,
    "Bloodborne": [3],
    "Gran Turismo 7": [2, 3],
    "Astro Bot": [2],
    "Helldivers 2": [1, 2],
    "Starfield": MICROSOFT,
    "Microsoft Flight Simulator": MICROSOFT,
    "Age of Empires IV": MICROSOFT,
}
ALL_PLATFORMS = list(range(1, len(PLATFORMS) + 1))

N_USERS = 50
TODAY = date(2026, 12, 1)


def q(v):
    # turns a python value into SQL text. only ok here because the data is our own, not user input
    if v is None:
        return "NULL"
    if isinstance(v, (int, float)):
        return str(v)
    return "'" + str(v).replace("'", "''") + "'"


def insert(table, cols, rows):
    values = ",\n".join("  (" + ", ".join(q(v) for v in r) + ")" for r in rows)
    return f"INSERT INTO {table} ({', '.join(cols)}) VALUES\n{values};\n"


def rand_date(start, end):
    return start + timedelta(days=random.randint(0, (end - start).days))


# a fixed salt so data.sql is the same every time. Real users get a random salt.
TEST_HASH = app.hash_password("password", b"test data salt..")

users, seen = [], set()
while len(users) < N_USERS:
    f, l = random.choice(FIRST), random.choice(LAST)
    name = f"{f}.{l}"
    if name in seen:
        continue
    seen.add(name)
    users.append((len(users) + 1, name, f"{name}@example.com", TEST_HASH,
                  rand_date(date(2023, 1, 1), date(2026, 6, 30))))

games = [(i, t, d, y) for i, (t, d, y, _) in enumerate(ALL_GAMES, 1)]
game_genres = [(i, GENRES.index(g) + 1) for i, (*_, gs) in enumerate(ALL_GAMES, 1) for g in gs]

library, sessions = [], []


def add_to_library(uid, gid, created):
    lid = len(library) + 1
    status = random.choices(["backlog", "playing", "completed", "dropped"], [3, 2, 4, 1])[0]
    rating = None
    if status == "completed":
        rating = random.randint(5, 10)
    elif status == "dropped":
        rating = random.randint(1, 6)
    added = rand_date(created, TODAY)
    platform = random.choice(EXCLUSIVE.get(ALL_GAMES[gid - 1][0], ALL_PLATFORMS))
    library.append((lid, uid, gid, platform, status, rating, added))
    if status != "backlog":
        for _ in range(random.randint(1, 10)):
            sessions.append((len(sessions) + 1, lid, rand_date(added, TODAY),
                             random.choice([20, 30, 45, 60, 90, 120, 180, 240])))


for uid, _, _, _, created in users:
    # the last of the first games is left out on purpose so one game has no owners (used in the LEFT JOIN example)
    for gid in random.sample(range(1, len(GAMES)), random.randint(2, 12)):
        add_to_library(uid, gid, created)

# second round, for the games that were added later
for uid, _, _, _, created in users:
    for gid in random.sample(range(len(GAMES) + 1, len(ALL_GAMES) + 1), random.randint(2, 12)):
        add_to_library(uid, gid, created)

with open("data.sql", "w", encoding="utf-8") as f:
    f.write("-- Made by generate_data.py\n")
    f.write("SET NAMES utf8mb4;\nUSE GameLibraryDB;\n\n")
    f.write(insert("Platforms", ["platform_id", "platform_name", "manufacturer"],
                   [(i, n, m) for i, (n, m) in enumerate(PLATFORMS, 1)]))
    f.write(insert("Genres", ["genre_id", "genre_name"], list(enumerate(GENRES, 1))))
    f.write(insert("Users", ["user_id", "username", "email", "password_hash", "joined_on"], users))
    f.write(insert("Games", ["game_id", "title", "developer", "release_year"], games))
    f.write(insert("GameGenres", ["game_id", "genre_id"], game_genres))
    f.write(insert("Library", ["library_id", "user_id", "game_id", "platform_id",
                               "status", "rating", "added_on"], library))
    f.write(insert("PlaySessions", ["session_id", "library_id", "played_on", "minutes"], sessions))

print(f"{len(users)} users, {len(games)} games, {len(library)} library rows, {len(sessions)} sessions")
