# Makes the test data and writes it to data.sql
# Run with: python3 generate_data.py
# The seed is fixed so we get the same data every time.
import random
from datetime import date, timedelta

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


users, seen = [], set()
while len(users) < N_USERS:
    f, l = random.choice(FIRST), random.choice(LAST)
    name = f"{f}.{l}"
    if name in seen:
        continue
    seen.add(name)
    users.append((len(users) + 1, name, f"{name}@example.com",
                  rand_date(date(2023, 1, 1), date(2026, 6, 30))))

games = [(i, t, d, y) for i, (t, d, y, _) in enumerate(GAMES, 1)]
game_genres = [(i, GENRES.index(g) + 1) for i, (*_, gs) in enumerate(GAMES, 1) for g in gs]

library, sessions = [], []
for uid, _, _, created in users:
    # the last game is left out on purpose so one game has no owners (used in the LEFT JOIN example)
    for gid in random.sample(range(1, len(GAMES)), random.randint(2, 12)):
        lid = len(library) + 1
        status = random.choices(["backlog", "playing", "completed", "dropped"], [3, 2, 4, 1])[0]
        rating = None
        if status == "completed":
            rating = random.randint(5, 10)
        elif status == "dropped":
            rating = random.randint(1, 6)
        added = rand_date(created, TODAY)
        platform = random.choice(EXCLUSIVE.get(GAMES[gid - 1][0], ALL_PLATFORMS))
        library.append((lid, uid, gid, platform, status, rating, added))
        if status != "backlog":
            for _ in range(random.randint(1, 10)):
                sessions.append((len(sessions) + 1, lid, rand_date(added, TODAY),
                                 random.choice([20, 30, 45, 60, 90, 120, 180, 240])))

with open("data.sql", "w", encoding="utf-8") as f:
    f.write("-- Made by generate_data.py\n")
    f.write("SET NAMES utf8mb4;\nUSE GameLibraryDB;\n\n")
    f.write(insert("Platforms", ["platform_id", "platform_name", "manufacturer"],
                   [(i, n, m) for i, (n, m) in enumerate(PLATFORMS, 1)]))
    f.write(insert("Genres", ["genre_id", "genre_name"], list(enumerate(GENRES, 1))))
    f.write(insert("Users", ["user_id", "username", "email", "joined_on"], users))
    f.write(insert("Games", ["game_id", "title", "developer", "release_year"], games))
    f.write(insert("GameGenres", ["game_id", "genre_id"], game_genres))
    f.write(insert("Library", ["library_id", "user_id", "game_id", "platform_id",
                               "status", "rating", "added_on"], library))
    f.write(insert("PlaySessions", ["session_id", "library_id", "played_on", "minutes"], sessions))

print(f"{len(users)} users, {len(games)} games, {len(library)} library rows, {len(sessions)} sessions")
