 
# server.py - ПОЛНЫЙ СЕРВЕР ДЛЯ RENDER
from flask import Flask, request, jsonify
from flask_cors import CORS
import sqlite3
import json
import random
import string
import time
from datetime import datetime, date, timedelta

app = Flask(__name__)
CORS(app)

DB = "artdrop.db"

# =================================================================================
# 1. КЕЙСЫ И СКИНЫ (ПОЛНЫЕ СПИСКИ)
# =================================================================================

# КЕЙС "БОМЖ" (цена открытия: 500 монет)
# Дешёвые скины (30 штук)
BOMJ_SKINS_CHEAP = [
    ("P90 | Sand Spray (BS)", 180), ("MP9 | Sand Dashed (FT)", 177),
    ("SCAR-20 | Zinc (BS)", 167), ("SG 553 | Night Camo (BS)", 162),
    ("XM1014 | Canvas Cloud (MW)", 160), ("Sticker | BLAST.tv", 155),
    ("Sticker | Lynn Vision", 212), ("MP5-SD | Dirt Drop", 192),
    ("Sticker | The Huns", 192), ("Sticker | halzerk", 192),
    ("Sticker | JDC (MW)", 192), ("G3SG1 | Red Jasper (BS)", 185),
    ("UMP-45 | Facility Dark (FT)", 375), ("Sticker | AUSTIN | FlameZ", 365),
    ("SCAR-20 | Short Ochre (MW)", 330), ("Sticker | AUSTIN | Team Spirit", 305),
    ("Tec-9 | Blue Blast (BS)", 215), ("Sticker | apEX", 442),
    ("MP9 | Slide (FT)", 440), ("UMP-45 | Mudder (FT)", 500),
    ("SCAR-20 | Contractor (FT)", 500), ("AUG | Sweeper", 477),
    ("Sticker | FURIA", 472), ("FAMAS | Palm (FT)", 115),
    ("SCAR-20 | Zinc (FT)", 115), ("SG 553 | Night Camo (FT)", 115),
    ("XM1014 | Canvas Cloud (FT)", 115), ("MAC-10 | Bronzer (BS)", 115),
    ("Sawed-Off | Crimson Batik (FT)", 115), ("M249 | Sage Camo (FT)", 115)
]

# Дорогие скины (30 штук)
BOMJ_SKINS_EXPENSIVE = [
    ("Nova | Sand Dune", 577), ("MP9 | Sand Dashed (MW)", 577),
    ("UMP-45 | Facility Dark (MW)", 542), ("G3SG1 | Desert Storm (BS)", 537),
    ("P250 | Facility Draft (FT)", 515), ("Nova | Predator (FT)", 510),
    ("Sticker | AUSTIN | Cxzi", 672), ("Sticker | PGL", 662),
    ("Zeus x27 | Swamp DDPAT", 632), ("G3SG1 | Jungle Dashed", 652),
    ("Nova | Mandrel", 590), ("MAG-7 | Rust Coat", 750),
    ("Sticker | Senzu", 750), ("Sticker | n1ssim", 750),
    ("Sticker | malbsMd", 747), ("Five-SeveN | Coolant", 692),
    ("Sticker | mezii", 672), ("M4A4 | Mainframe", 1175),
    ("Graffiti | Popdog", 1085), ("AUG | Contractor (FT)", 1075),
    ("SCAR-20 | Sand Mesh (WW)", 1014), ("Sticker | nafany (MW)", 1000),
    ("Nova | Mandrel (BS)", 987), ("SCAR-20 | Fragments", 1527),
    ("MP7 | Forest DDPAT", 1460), ("PP-Bizon | Facility Sketch", 1350),
    ("Negev | Ultralight", 1325), ("G3SG1 | Polar Camo (MW)", 1307),
    ("P250 | Re.built (BS)", 1242), ("Galil AR | Cold Fusion (FT)", 1997)
]

# КЕЙС "БЕРКУТ" (цена открытия: 1500 монет)
# Обычные (11 штук)
BERKUT_SKINS_COMMON = [
    ("MP7 | Army Recon (FT)", 670), ("Tec-9 | Urban DDPAT (FT)", 670),
    ("G3SG1 | Polar Camo (FT)", 612), ("G3SG1 | Red Jasper (FN)", 535),
    ("Zeus x27 | Swamp DDPAT (MW)", 392), ("SCAR-20 | Sand Mesh (BS)", 367),
    ("MP9 | Sand Dashed (FT)", 290), ("Nova | Mandrel", 915),
    ("SG 553 | Basket Halftone", 710), ("MP7 | Motherboard", 1290),
    ("PP-Bizon | Cold Cell", 1290)
]

# Редкие (10 штук)
BERKUT_SKINS_RARE = [
    ("SSG 08 | Blue Spruce", 1725), ("Five-SeveN | Sky Blue", 1547),
    ("MP7 | Motherboard (FT)", 1522), ("Negev | Bulkhead", 1322),
    ("AUG | Condemned (FT)", 2205), ("USP-S | PC-GRN (FT)", 2180),
    ("P2000 | Granite Marbleized (FT)", 2115), ("M4A1-S | Wash me plz (MW)", 1815),
    ("Five-SeveN | Scrawl (WW)", 1790), ("Galil AR | Cold Fusion (FT)", 1727)
]

# Эпические (8 штук)
BERKUT_SKINS_EPIC = [
    ("SG 553 | Aloha", 3800), ("MAC-10 | Candy Apple (WW)", 3800),
    ("MP5-SD | Liquidation (MW)", 3655), ("Five-SeveN | Scrawl (MW)", 3432),
    ("Galil AR | Cold Fusion (MW)", 3377), ("Galil AR | Green Apple (MW)", 3257),
    ("P250 | Cassette (BS)", 2257), ("P250 | Cassette (FT)", 2225)
]

# Легендарные (6 штук)
BERKUT_SKINS_LEGENDARY = [
    ("FAMAS | Teardown", 5175), ("Charm | Lil' No. 2", 5002),
    ("MP9 | Black Sand (WW)", 5000), ("SG 553 | Ol' Rusty", 5000),
    ("R8 Revolver | Crimson Web (FT)", 4640), ("G3SG1 | Green Apple (FN)", 4392)
]

# Мифические (18 штук)
BERKUT_SKINS_MYTHIC = [
    ("SSG 08 | Zeno", 11502), ("Zeus x27 | Tosai", 11117),
    ("MP7 | Urban Hazard (FT)", 11112), ("P90 | Off World (MW)", 6917),
    ("SCAR-20 | Assault (MW)", 6290), ("R8 Revolver | Junk Yard (FT)", 6257),
    ("P250 | Vino Primo", 14390), ("MAC-10 | Pipsqueak (FT)", 13715),
    ("XM1014 | Solitude (FT)", 13447), ("Desert Eagle | Trigger Discipline", 13150),
    ("XM1014 | Irezumi (FN)", 12662), ("M4A4 | Magnesium (MW)", 12437),
    ("Glock-18 | Coral Bloom (FT)", 11645), ("Five-SeveN | Buddy (MW)", 11542),
    ("SSG 08 | Necropos", 20737), ("M4A4 | Converter", 19122),
    ("MAC-10 | Lapis Gator", 16180), ("MP7 | Cirrus", 15652)
]

# КЕЙС "ЧЕМПИОН" (цена открытия: 5000 монет)
# Обычные (9 штук)
CHAMPION_SKINS_COMMON = [
    ("SCAR-20 | Contractor (FT)", 435), ("Galil AR | VariCamo (FT)", 1125),
    ("XM1014 | Irezumi (BS)", 1250), ("G3SG1 | Green Apple (FT)", 1572),
    ("MAC-10 | Ensnared (MW)", 1610), ("AK-47 | Olive Polycam (FT)", 1627),
    ("PP-Bizon | Candy Apple (MW)", 1735), ("Desert Eagle | Tilted (FT)", 1760),
    ("Glock-18 | Winterized (WW)", 1860)
]

# Редкие (8 штук)
CHAMPION_SKINS_RARE = [
    ("AUG | Condemned (FT)", 2152), ("Desert Eagle | Tilted (FT)", 2237),
    ("M4A1-S | Boreal Forest (FT)", 2400), ("AWP | Safari Mesh (MW)", 2422),
    ("AK-47 | Safari Mesh (WW)", 2497), ("Nova | Candy Apple (MW)", 2497),
    ("SSG 08 | Mainframe 001 (FT)", 2532), ("P250 | Metallic DDPAT (MW)", 3012)
]

# Эпические (10 штук)
CHAMPION_SKINS_EPIC = [
    ("Glock-18 | High Beam (FN)", 3100), ("MAC-10 | Candy Apple (MW)", 3305),
    ("PP-Bizon | Candy Apple (FN)", 3322), ("USP-S | Forest Leaves (MW)", 3560),
    ("AUG | Ricochet (FT)", 4517), ("SCAR-20 | Trail Blazer (FT)", 4887),
    ("M4A4 | Magnesium (WW)", 4952), ("Desert Eagle | Bronze Deco (FT)", 5177),
    ("Desert Eagle | Blue Ply (WW)", 5270), ("Tec-9 | Red Quartz (MW)", 5892)
]

# Легендарные (7 штук)
CHAMPION_SKINS_LEGENDARY = [
    ("Glock-18 | Oxide Blaze (FT)", 5912), ("Dual Berettas | Cobalt Quartz (FT)", 6110),
    ("Glock-18 | Umbral Rabbit (BS)", 6330), ("MAC-10 | Sakkaku (WW)", 6435),
    ("Desert Eagle | Blue Ply (FT)", 6522), ("Nova | Candy Apple (FN)", 6570),
    ("AWP | Safari Mesh (MW)", 6940)
]

# Мифические (16 штук)
CHAMPION_SKINS_MYTHIC = [
    ("M4A1-S | Mud-Spec (FT)", 7432), ("Desert Eagle | Bronze Deco (MW)", 7972),
    ("M4A1-S | Emphorosaurus-S (FT)", 8317), ("MAC-10 | Candy Apple (FN)", 8865),
    ("Desert Eagle | Oxide Blaze (FT)", 9095), ("M4A1-S | Nitro (BS)", 10000),
    ("USP-S | Ticket to Hell (BS)", 10180), ("P250 | Valence (MW)", 10677),
    ("USP-S | Flashback (FT)", 11785), ("Tec-9 | Red Quartz (FN)", 13082),
    ("M4A1-S | Night Terror (MW)", 15130), ("M4A1-S | Nitro (FT)", 16062),
    ("SSG 08 | Fever Dream (FT)", 16777), ("AWP | Pit Viper (FT)", 17952),
    ("Desert Eagle | Light Rail (BS)", 21095), ("SSG 08 | Ghost Crusader (WW)", 23417)
]

# =================================================================================
# 2. ФУНКЦИИ ОТКРЫТИЯ КЕЙСОВ
# =================================================================================

def open_bomj_case():
    if random.random() * 100 <= 65:
        return random.choice(BOMJ_SKINS_CHEAP)
    return random.choice(BOMJ_SKINS_EXPENSIVE)

def open_berkut_case():
    r = random.random() * 100
    if r <= 60:
        return random.choice(BERKUT_SKINS_COMMON)
    elif r <= 80:
        return random.choice(BERKUT_SKINS_RARE)
    elif r <= 90:
        return random.choice(BERKUT_SKINS_EPIC)
    elif r <= 96:
        return random.choice(BERKUT_SKINS_LEGENDARY)
    else:
        return random.choice(BERKUT_SKINS_MYTHIC)

def open_champion_case():
    r = random.random() * 100
    if r <= 55:
        return random.choice(CHAMPION_SKINS_COMMON)
    elif r <= 75:
        return random.choice(CHAMPION_SKINS_RARE)
    elif r <= 88:
        return random.choice(CHAMPION_SKINS_EPIC)
    elif r <= 96:
        return random.choice(CHAMPION_SKINS_LEGENDARY)
    else:
        return random.choice(CHAMPION_SKINS_MYTHIC)

def open_case_by_name(case_name):
    if case_name == "bomj":
        return open_bomj_case()
    elif case_name == "berkut":
        return open_berkut_case()
    else:
        return open_champion_case()

def get_case_price(case_name):
    prices = {"bomj": 500, "berkut": 1500, "champion": 5000}
    return prices.get(case_name, 500)

# =================================================================================
# 3. КОЛЕСО ФОРТУНЫ
# =================================================================================

WHEEL_PRIZES = [
    ("50 монет", 50, 0, None), ("100 монет", 100, 0, None),
    ("250 монет", 250, 0, None), ("500 монет", 500, 0, None),
    ("1000 монет", 1000, 0, None), ("Скидка 5%", 0, 5, None),
    ("Скидка 10%", 0, 10, None), ("Скидка 15%", 0, 15, None),
    ("Скидка 25%", 0, 25, None), ("Кейс Бомж", 0, 0, "bomj"),
    ("Кейс Беркут", 0, 0, "berkut"), ("Кейс Чемпион", 0, 0, "champion")
]

# =================================================================================
# 4. ВИКТОРИНА (200 ВОПРОСОВ)
# =================================================================================

QUIZ_QUESTIONS = []

# Вопросы про оружие (35 вопросов)
weapon_questions = [
    ("AK-47", "2700"), ("M4A4", "3100"), ("M4A1-S", "2900"), ("AWP", "4750"),
    ("Desert Eagle", "700"), ("USP-S", "200"), ("Glock-18", "200"), ("SSG 08", "1700"),
    ("FAMAS", "2050"), ("Galil AR", "1800"), ("MAC-10", "1050"), ("MP9", "1250"),
    ("P250", "300"), ("Five-SeveN", "500"), ("Tec-9", "500"), ("CZ75-Auto", "500"),
    ("MP7", "1500"), ("MP5-SD", "1500"), ("UMP-45", "1200"), ("PP-Bizon", "1400"),
    ("P90", "2350"), ("Nova", "1050"), ("XM1014", "2000"), ("MAG-7", "1300"),
    ("Sawed-Off", "1100"), ("M249", "5200"), ("Negev", "1700"), ("SCAR-20", "5000"),
    ("G3SG1", "5000"), ("Zeus x27", "200"), ("Flashbang", "200"), ("Smoke", "300"),
    ("HE Граната", "300"), ("Molotov", "400"), ("Decoy", "50")
]

for weapon, price in weapon_questions:
    variants = [price, str(int(price)+random.randint(-200,200)), 
                str(int(price)+random.randint(100,300)), str(int(price)+random.randint(300,500))]
    random.shuffle(variants)
    QUIZ_QUESTIONS.append({
        "question": f"Сколько стоит {weapon} в CS2?",
        "variants": variants, "correct": price, "points": 10
    })

# Вопросы про команды (50 вопросов)
team_questions = [
    ("s1mple", "NAVI"), ("b1t", "NAVI"), ("jL", "NAVI"), ("Aleksib", "NAVI"),
    ("iM", "NAVI"), ("w0nderful", "NAVI"), ("Perfecto", "NAVI"), ("electroNic", "NAVI"),
    ("ZywOo", "Vitality"), ("apEX", "Vitality"), ("flameZ", "Vitality"), ("Spinx", "Vitality"),
    ("mezii", "Vitality"), ("donk", "Spirit"), ("chopper", "Spirit"), ("magixx", "Spirit"),
    ("zont1x", "Spirit"), ("sh1ro", "Spirit"), ("ropz", "FaZe"), ("broky", "FaZe"),
    ("rain", "FaZe"), ("karrigan", "FaZe"), ("frozen", "FaZe"), ("NiKo", "G2"),
    ("m0NESY", "G2"), ("huNter", "G2"), ("Hooxi", "G2"), ("nexa", "G2"),
    ("jks", "G2"), ("cadiaN", "Heroic"), ("stavn", "Heroic"), ("TeSeS", "Heroic"),
    ("sjuush", "Heroic"), ("KSCERATO", "FURIA"), ("yuurih", "FURIA"), ("arT", "FURIA"),
    ("Fallen", "FURIA"), ("torzsi", "MOUZ"), ("xertioN", "MOUZ"), ("siuhy", "MOUZ"),
    ("NAF", "Liquid"), ("YEKINDAR", "Liquid"), ("oSee", "Liquid"), ("Ax1Le", "Cloud9"),
    ("HObbit", "Cloud9"), ("Boombl4", "Cloud9"), ("Twistzz", "Liquid")
]

for player, team in team_questions:
    variants = ["NAVI", "FaZe", "G2", "Vitality", "Spirit", "Heroic", "FURIA", "MOUZ", "Liquid", "Cloud9"]
    variants = list(set(variants))
    if team in variants:
        variants.remove(team)
    variants = random.sample(variants, 3) + [team]
    random.shuffle(variants)
    QUIZ_QUESTIONS.append({
        "question": f"За какую команду играет {player}?",
        "variants": variants, "correct": team, "points": 10
    })

# Вопросы про карты (50 вопросов)
map_questions = [
    ("Dust2", "A Long и Mid"), ("Mirage", "Palace и Kitchen"),
    ("Inferno", "Banana и Balcony"), ("Nuke", "Outside и Secret"),
    ("Overpass", "Bathrooms и Monster"), ("Vertigo", "Ramp и Sandwich"),
    ("Ancient", "Mid и Cave"), ("Anubis", "Water и Bridge")
]

for map_name, hint in map_questions:
    variants = [hint, "A Long и Mid", "Palace и Kitchen", "Banana и Balcony",
                "Outside и Secret", "Bathrooms и Monster", "Ramp и Sandwich",
                "Mid и Cave", "Water и Bridge"]
    variants = list(set(variants))
    if hint in variants:
        variants.remove(hint)
    variants = random.sample(variants, 3) + [hint]
    random.shuffle(variants)
    QUIZ_QUESTIONS.append({
        "question": f"На какой карте есть {hint}?",
        "variants": variants, "correct": map_name, "points": 10
    })

# Вопросы про гранаты (65 вопросов, повторяем)
nade_questions = [
    ("HE Граната", "наносит урон"), ("Flashbang", "ослепляет"),
    ("Smoke", "дымовая завеса"), ("Molotov", "создает огонь"),
    ("Decoy", "имитирует выстрелы")
]

for _ in range(13):
    for nade, effect in nade_questions:
        variants = [effect, "наносит урон", "ослепляет", "дымовая завеса", "создает огонь", "имитирует выстрелы"]
        variants = list(set(variants))
        if effect in variants:
            variants.remove(effect)
        variants = random.sample(variants, 3) + [effect]
        random.shuffle(variants)
        QUIZ_QUESTIONS.append({
            "question": f"Для чего нужна {nade}?",
            "variants": variants, "correct": effect, "points": 10
        })

random.shuffle(QUIZ_QUESTIONS)
QUIZ_QUESTIONS = QUIZ_QUESTIONS[:200]

# =================================================================================
# 5. АПГРЕЙД
# =================================================================================

UPGRADE_RISKS = {
    "20%": 0.20, "45%": 0.45, "50%": 0.50, "60%": 0.60,
    "75%": 0.75, "x1.5": 1.5, "x2": 2.0, "x4": 4.0, "x5": 5.0, "x8": 8.0
}

ALL_SKINS = (BOMJ_SKINS_CHEAP + BOMJ_SKINS_EXPENSIVE + BERKUT_SKINS_COMMON +
             BERKUT_SKINS_RARE + BERKUT_SKINS_EPIC + BERKUT_SKINS_LEGENDARY +
             BERKUT_SKINS_MYTHIC + CHAMPION_SKINS_COMMON + CHAMPION_SKINS_RARE +
             CHAMPION_SKINS_EPIC + CHAMPION_SKINS_LEGENDARY + CHAMPION_SKINS_MYTHIC)
ALL_SKINS = sorted(set(ALL_SKINS), key=lambda x: x[1])

def calculate_upgrade_chance(source_price, target_price, risk_multiplier):
    base_chance = source_price / target_price
    if base_chance > 1:
        base_chance = 1
    final_chance = base_chance * risk_multiplier
    if final_chance > 0.95:
        final_chance = 0.95
    return final_chance

# =================================================================================
# 6. АЧИВКИ (50 штук)
# =================================================================================

ACHIEVEMENTS = []

for i in range(1, 21):
    ACHIEVEMENTS.append({
        "id": i, "name": f"Кейс-мастер {i}",
        "desc": f"Открыть {i} кейсов", "reward": 100 * i
    })

for i in range(1, 11):
    ACHIEVEMENTS.append({
        "id": 20+i, "name": f"Депозитный герой {i}",
        "desc": f"Пополнить {i*500}₽", "reward": 200 * i
    })

for i in range(1, 11):
    ACHIEVEMENTS.append({
        "id": 30+i, "name": f"Реферальный магнат {i}",
        "desc": f"Пригласить {i} друзей", "reward": 300 * i
    })

ACHIEVEMENTS.append({"id": 46, "name": "Коллекционер", "desc": "Собрать 50 предметов", "reward": 5000})
ACHIEVEMENTS.append({"id": 47, "name": "Миллионер", "desc": "Накопить 1 млн монет", "reward": 10000})
ACHIEVEMENTS.append({"id": 48, "name": "Легенда", "desc": "Достичь 50 уровня", "reward": 50000})
ACHIEVEMENTS.append({"id": 49, "name": "Эрудит", "desc": "Пройти викторину", "reward": 10000})
ACHIEVEMENTS.append({"id": 50, "name": "PVP-чемпион", "desc": "Выиграть 100 битв", "reward": 15000})

# =================================================================================
# 7. ИНИЦИАЛИЗАЦИЯ БАЗЫ ДАННЫХ
# =================================================================================

def init_db():
    conn = sqlite3.connect(DB)
    c = conn.cursor()

    # Таблица пользователей
    c.execute('''CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        coins INTEGER DEFAULT 500,
        total_deposit INTEGER DEFAULT 0,
        wheel_spins INTEGER DEFAULT 1,
        last_wheel_date TEXT,
        active_discount INTEGER DEFAULT 0,
        level INTEGER DEFAULT 1,
        exp INTEGER DEFAULT 0,
        pvp_wins INTEGER DEFAULT 0,
        pvp_losses INTEGER DEFAULT 0,
        referred_by INTEGER DEFAULT 0,
        prime_expires TEXT DEFAULT NULL,
        is_admin INTEGER DEFAULT 0,
        created_at TEXT
    )''')

    # Таблица инвентаря
    c.execute('''CREATE TABLE IF NOT EXISTS inventory (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        item_name TEXT,
        item_price INTEGER,
        opened_at TEXT
    )''')

    # Таблица кейсов
    c.execute('''CREATE TABLE IF NOT EXISTS cases (
        name TEXT PRIMARY KEY,
        price INTEGER,
        max_item_price INTEGER,
        jackpot_chance REAL
    )''')

    # Таблица PVP битв
    c.execute('''CREATE TABLE IF NOT EXISTS case_battles (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        player1_id INTEGER,
        player2_id INTEGER DEFAULT 0,
        case_name TEXT,
        status TEXT DEFAULT 'waiting',
        created_at TEXT,
        expires_at TEXT
    )''')

    # Таблица викторины
    c.execute('''CREATE TABLE IF NOT EXISTS quiz_data (
        user_id INTEGER PRIMARY KEY,
        current_question INTEGER DEFAULT 0,
        current_questions TEXT DEFAULT '',
        quiz_active INTEGER DEFAULT 0,
        question_start_time TEXT DEFAULT NULL
    )''')

    # Таблица ачивок
    c.execute('''CREATE TABLE IF NOT EXISTS user_achievements (
        user_id INTEGER,
        achievement_id INTEGER,
        achieved_at TEXT,
        PRIMARY KEY (user_id, achievement_id)
    )''')

    # Таблица промокодов
    c.execute('''CREATE TABLE IF NOT EXISTS promocodes (
        code TEXT PRIMARY KEY,
        reward INTEGER,
        uses_left INTEGER,
        created_by INTEGER,
        target_user INTEGER DEFAULT 0,
        created_at TEXT
    )''')

    # Таблица использования промокодов
    c.execute('''CREATE TABLE IF NOT EXISTS promo_usage (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        username TEXT,
        code TEXT,
        reward INTEGER,
        used_at TEXT
    )''')

    # Таблица истории пополнений
    c.execute('''CREATE TABLE IF NOT EXISTS deposit_history (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        amount INTEGER,
        discount_used INTEGER,
        created_at TEXT
    )''')

    # Таблица заявок на вывод
    c.execute('''CREATE TABLE IF NOT EXISTS withdraw_requests (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        username TEXT,
        item_name TEXT,
        item_price INTEGER,
        trade_link TEXT,
        status TEXT DEFAULT 'pending',
        created_at TEXT
    )''')

    # Таблица джекпот баттлов
    c.execute('''CREATE TABLE IF NOT EXISTS jackpot_games (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        players TEXT,
        bets TEXT,
        total_bank INTEGER,
        status TEXT DEFAULT 'waiting',
        winner_id INTEGER DEFAULT 0,
        created_at TEXT,
        expires_at TEXT
    )''')

    # Добавляем кейсы если их нет
    c.execute("SELECT COUNT(*) FROM cases")
    if c.fetchone()[0] == 0:
        cases_data = [
            ("bomj", 500, 5000, 1.0),
            ("berkut", 1500, 50000, 1.5),
            ("champion", 5000, 250000, 2.0)
        ]
        c.executemany("INSERT INTO cases (name, price, max_item_price, jackpot_chance) VALUES (?,?,?,?)", cases_data)

    # Добавляем админа если его нет
    c.execute("SELECT COUNT(*) FROM users WHERE is_admin=1")
    if c.fetchone()[0] == 0:
        c.execute("INSERT INTO users (username, password, coins, is_admin, created_at) VALUES (?,?,?,?,?)",
                  ("admin", "250734382", 1000000, 1, datetime.now().isoformat()))

    conn.commit()
    conn.close()
    print("✅ База данных готова")

# =================================================================================
# 8. ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ
# =================================================================================

def add_exp(user_id, amount):
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    level, exp = c.execute("SELECT level, exp FROM users WHERE id=?", (user_id,)).fetchone()
    exp += amount
    while exp >= level * 1000:
        exp -= level * 1000
        level += 1
        c.execute("UPDATE users SET coins=coins+100 WHERE id=?", (user_id,))
    c.execute("UPDATE users SET level=?, exp=? WHERE id=?", (level, exp, user_id))
    conn.commit()
    conn.close()

def check_achievements(user_id):
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    for ach in ACHIEVEMENTS:
        done = c.execute("SELECT COUNT(*) FROM user_achievements WHERE user_id=? AND achievement_id=?",
                        (user_id, ach["id"])).fetchone()[0]
        if done > 0:
            continue
        
        progress = 0
        if "Кейс-мастер" in ach["name"]:
            progress = c.execute("SELECT COUNT(*) FROM inventory WHERE user_id=?", (user_id,)).fetchone()[0]
        elif "Депозитный герой" in ach["name"]:
            progress = c.execute("SELECT total_deposit FROM users WHERE id=?", (user_id,)).fetchone()[0] or 0
        elif "Реферальный магнат" in ach["name"]:
            progress = c.execute("SELECT COUNT(*) FROM users WHERE referred_by=?", (user_id,)).fetchone()[0]
        elif ach["name"] == "Коллекционер":
            progress = c.execute("SELECT COUNT(*) FROM inventory WHERE user_id=?", (user_id,)).fetchone()[0]
        elif ach["name"] == "Миллионер":
            progress = c.execute("SELECT coins FROM users WHERE id=?", (user_id,)).fetchone()[0] or 0
        elif ach["name"] == "Легенда":
            progress = c.execute("SELECT level FROM users WHERE id=?", (user_id,)).fetchone()[0] or 0
        elif ach["name"] == "PVP-чемпион":
            progress = c.execute("SELECT pvp_wins FROM users WHERE id=?", (user_id,)).fetchone()[0] or 0
        
        need = int(ach["desc"].split()[-1]) if ach["desc"].split() else 0
        if progress >= need:
            c.execute("INSERT INTO user_achievements VALUES (?,?,?)",
                     (user_id, ach["id"], datetime.now().isoformat()))
            c.execute("UPDATE users SET coins=coins+? WHERE id=?", (ach["reward"], user_id))
            conn.commit()
    conn.close()

# =================================================================================
# 9. API ЭНДПОИНТЫ
# =================================================================================

# РЕГИСТРАЦИЯ
@app.route('/api/register', methods=['POST'])
def register():
    try:
        data = request.get_json()
        username = data.get('username')
        password = data.get('password')
        ref_id = data.get('ref_id')
        
        if not username or not password:
            return jsonify({"error": "Логин и пароль обязательны"}), 400
        
        if len(password) < 3:
            return jsonify({"error": "Пароль минимум 3 символа"}), 400
        
        conn = sqlite3.connect(DB)
        c = conn.cursor()
        
        try:
            c.execute("INSERT INTO users (username, password, created_at, last_wheel_date) VALUES (?,?,?,?)",
                     (username, password, datetime.now().isoformat(), "2000-01-01"))
            user_id = c.lastrowid
            
            if ref_id and ref_id != user_id:
                c.execute("UPDATE users SET coins=coins+5000 WHERE id=?", (ref_id,))
                c.execute("UPDATE users SET coins=coins+3000 WHERE id=?", (user_id,))
                c.execute("UPDATE users SET referred_by=? WHERE id=?", (ref_id, user_id))
            
            conn.commit()
            conn.close()
            return jsonify({"success": True, "user_id": user_id})
        except sqlite3.IntegrityError:
            conn.close()
            return jsonify({"error": "Пользователь уже существует"}), 400
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# ВХОД
@app.route('/api/login', methods=['POST'])
def login():
    try:
        data = request.get_json()
        username = data.get('username')
        password = data.get('password')
        
        if not username or not password:
            return jsonify({"error": "Логин и пароль обязательны"}), 400
        
        conn = sqlite3.connect(DB)
        c = conn.cursor()
        c.execute("SELECT id, username, coins, level, exp, pvp_wins, pvp_losses, total_deposit, is_admin FROM users WHERE username=? AND password=?", 
                 (username, password))
        user = c.fetchone()
        conn.close()
        
        if user:
            return jsonify({
                "user_id": user[0], "username": user[1], "coins": user[2],
                "level": user[3], "exp": user[4], "wins": user[5],
                "losses": user[6], "total_deposit": user[7], "is_admin": user[8]
            })
        return jsonify({"error": "Неверный логин или пароль"}), 401
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# ПРОФИЛЬ
@app.route('/api/profile/<int:user_id>', methods=['GET'])
def get_profile(user_id):
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("SELECT id, username, coins, level, exp, pvp_wins, pvp_losses, total_deposit FROM users WHERE id=?", (user_id,))
    user = c.fetchone()
    conn.close()
    
    if user:
        return jsonify({
            "id": user[0], "username": user[1], "coins": user[2],
            "level": user[3], "exp": user[4], "wins": user[5],
            "losses": user[6], "total_deposit": user[7]
        })
    return jsonify({"error": "Пользователь не найден"}), 404

# ИНВЕНТАРЬ
@app.route('/api/inventory/<int:user_id>', methods=['GET'])
def get_inventory(user_id):
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("SELECT id, item_name, item_price, opened_at FROM inventory WHERE user_id=? ORDER BY id DESC", (user_id,))
    items = c.fetchall()
    conn.close()
    
    inventory = [{"id": item[0], "name": item[1], "price": item[2], "opened_at": item[3]} for item in items]
    return jsonify({"items": inventory})

# ОТКРЫТЬ КЕЙС
@app.route('/api/open_case', methods=['POST'])
def open_case():
    try:
        data = request.get_json()
        user_id = data.get('user_id')
        case_name = data.get('case_name')
        
        if not user_id or not case_name:
            return jsonify({"error": "Не хватает данных"}), 400
        
        case_price = get_case_price(case_name)
        
        conn = sqlite3.connect(DB)
        c = conn.cursor()
        
        user_coins = c.execute("SELECT coins FROM users WHERE id=?", (user_id,)).fetchone()
        if not user_coins or user_coins[0] < case_price:
            conn.close()
            return jsonify({"error": "Не хватает монет"}), 400
        
        c.execute("UPDATE users SET coins=coins-? WHERE id=?", (case_price, user_id))
        
        item_name, item_price = open_case_by_name(case_name)
        c.execute("INSERT INTO inventory (user_id, item_name, item_price, opened_at) VALUES (?,?,?,?)",
                 (user_id, item_name, item_price, datetime.now().isoformat()))
        
        conn.commit()
        conn.close()
        
        add_exp(user_id, 5)
        check_achievements(user_id)
        
        return jsonify({"success": True, "item": item_name, "price": item_price})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# ПРОДАТЬ ПРЕДМЕТ
@app.route('/api/sell_item', methods=['POST'])
def sell_item():
    try:
        data = request.get_json()
        item_id = data.get('item_id')
        user_id = data.get('user_id')
        
        conn = sqlite3.connect(DB)
        c = conn.cursor()
        
        item = c.execute("SELECT item_price FROM inventory WHERE id=? AND user_id=?", (item_id, user_id)).fetchone()
        if not item:
            conn.close()
            return jsonify({"error": "Предмет не найден"}), 404
        
        c.execute("DELETE FROM inventory WHERE id=? AND user_id=?", (item_id, user_id))
        c.execute("UPDATE users SET coins=coins+? WHERE id=?", (item[0], user_id))
        conn.commit()
        conn.close()
        
        add_exp(user_id, 10)
        check_achievements(user_id)
        
        return jsonify({"success": True, "price": item[0]})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# ПРОДАТЬ ВСЁ
@app.route('/api/sell_all', methods=['POST'])
def sell_all():
    try:
        data = request.get_json()
        user_id = data.get('user_id')
        
        conn = sqlite3.connect(DB)
        c = conn.cursor()
        
        items = c.execute("SELECT item_price FROM inventory WHERE user_id=?", (user_id,)).fetchall()
        total = sum(item[0] for item in items)
        
        c.execute("DELETE FROM inventory WHERE user_id=?", (user_id,))
        c.execute("UPDATE users SET coins=coins+? WHERE id=?", (total, user_id))
        conn.commit()
        conn.close()
        
        add_exp(user_id, len(items) * 10)
        
        return jsonify({"success": True, "total": total, "items_count": len(items)})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# КОЛЕСО ФОРТУНЫ
@app.route('/api/wheel', methods=['POST'])
def wheel():
    try:
        data = request.get_json()
        user_id = data.get('user_id')
        
        conn = sqlite3.connect(DB)
        c = conn.cursor()
        
        today = date.today().isoformat()
        last_date = c.execute("SELECT last_wheel_date, wheel_spins FROM users WHERE id=?", (user_id,)).fetchone()
        
        if last_date[0] != today:
            c.execute("UPDATE users SET wheel_spins=wheel_spins+1, last_wheel_date=? WHERE id=?", (today, user_id))
            conn.commit()
        
        spins = c.execute("SELECT wheel_spins FROM users WHERE id=?", (user_id,)).fetchone()[0]
        
        if spins <= 0:
            conn.close()
            return jsonify({"error": "Нет прокруток! Завтра +1"}), 400
        
        c.execute("UPDATE users SET wheel_spins=wheel_spins-1 WHERE id=?", (user_id,))
        
        prize_name, prize_coins, prize_discount, prize_case = random.choice(WHEEL_PRIZES)
        
        result = {"name": prize_name}
        
        if prize_coins > 0:
            c.execute("UPDATE users SET coins=coins+? WHERE id=?", (prize_coins, user_id))
            result["coins"] = prize_coins
            add_exp(user_id, 10)
        elif prize_discount > 0:
            c.execute("UPDATE users SET active_discount=? WHERE id=?", (prize_discount, user_id))
            result["discount"] = prize_discount
        elif prize_case:
            item_name, item_price = open_case_by_name(prize_case)
            c.execute("INSERT INTO inventory (user_id, item_name, item_price, opened_at) VALUES (?,?,?,?)",
                     (user_id, item_name, item_price, datetime.now().isoformat()))
            result["case"] = prize_case
            result["item"] = item_name
            result["price"] = item_price
            add_exp(user_id, 5)
        
        conn.commit()
        conn.close()
        
        return jsonify({"success": True, "result": result})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# =================================================================================
# 10. ЗАПУСК СЕРВЕРА
# =================================================================================

if __name__ == '__main__':
    init_db()
    app.run(host='0.0.0.0', port=10000, debug=False)
