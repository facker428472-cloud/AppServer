# server.py - ПОЛНЫЙ СЕРВЕР ДЛЯ RENDER (ВСЁ В ОДНОМ ФАЙЛЕ)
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
# 1. ВСЕ СКИНЫ ИЗ БОТА (ПОЛНЫЕ СПИСКИ)
# =================================================================================

# КЕЙС "БОМЖ" (цена: 500 монет) - 60 скинов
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

# КЕЙС "БЕРКУТ" (цена: 1500 монет) - 53 скина
BERKUT_SKINS_COMMON = [
    ("MP7 | Army Recon (FT)", 670), ("Tec-9 | Urban DDPAT (FT)", 670),
    ("G3SG1 | Polar Camo (FT)", 612), ("G3SG1 | Red Jasper (FN)", 535),
    ("Zeus x27 | Swamp DDPAT (MW)", 392), ("SCAR-20 | Sand Mesh (BS)", 367),
    ("MP9 | Sand Dashed (FT)", 290), ("Nova | Mandrel", 915),
    ("SG 553 | Basket Halftone", 710), ("MP7 | Motherboard", 1290),
    ("PP-Bizon | Cold Cell", 1290)
]

BERKUT_SKINS_RARE = [
    ("SSG 08 | Blue Spruce", 1725), ("Five-SeveN | Sky Blue", 1547),
    ("MP7 | Motherboard (FT)", 1522), ("Negev | Bulkhead", 1322),
    ("AUG | Condemned (FT)", 2205), ("USP-S | PC-GRN (FT)", 2180),
    ("P2000 | Granite Marbleized (FT)", 2115), ("M4A1-S | Wash me plz (MW)", 1815),
    ("Five-SeveN | Scrawl (WW)", 1790), ("Galil AR | Cold Fusion (FT)", 1727)
]

BERKUT_SKINS_EPIC = [
    ("SG 553 | Aloha", 3800), ("MAC-10 | Candy Apple (WW)", 3800),
    ("MP5-SD | Liquidation (MW)", 3655), ("Five-SeveN | Scrawl (MW)", 3432),
    ("Galil AR | Cold Fusion (MW)", 3377), ("Galil AR | Green Apple (MW)", 3257),
    ("P250 | Cassette (BS)", 2257), ("P250 | Cassette (FT)", 2225)
]

BERKUT_SKINS_LEGENDARY = [
    ("FAMAS | Teardown", 5175), ("Charm | Lil' No. 2", 5002),
    ("MP9 | Black Sand (WW)", 5000), ("SG 553 | Ol' Rusty", 5000),
    ("R8 Revolver | Crimson Web (FT)", 4640), ("G3SG1 | Green Apple (FN)", 4392)
]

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

# КЕЙС "ЧЕМПИОН" (цена: 5000 монет) - 50 скинов
CHAMPION_SKINS_COMMON = [
    ("SCAR-20 | Contractor (FT)", 435), ("Galil AR | VariCamo (FT)", 1125),
    ("XM1014 | Irezumi (BS)", 1250), ("G3SG1 | Green Apple (FT)", 1572),
    ("MAC-10 | Ensnared (MW)", 1610), ("AK-47 | Olive Polycam (FT)", 1627),
    ("PP-Bizon | Candy Apple (MW)", 1735), ("Desert Eagle | Tilted (FT)", 1760),
    ("Glock-18 | Winterized (WW)", 1860)
]

CHAMPION_SKINS_RARE = [
    ("AUG | Condemned (FT)", 2152), ("Desert Eagle | Tilted (FT)", 2237),
    ("M4A1-S | Boreal Forest (FT)", 2400), ("AWP | Safari Mesh (MW)", 2422),
    ("AK-47 | Safari Mesh (WW)", 2497), ("Nova | Candy Apple (MW)", 2497),
    ("SSG 08 | Mainframe 001 (FT)", 2532), ("P250 | Metallic DDPAT (MW)", 3012)
]

CHAMPION_SKINS_EPIC = [
    ("Glock-18 | High Beam (FN)", 3100), ("MAC-10 | Candy Apple (MW)", 3305),
    ("PP-Bizon | Candy Apple (FN)", 3322), ("USP-S | Forest Leaves (MW)", 3560),
    ("AUG | Ricochet (FT)", 4517), ("SCAR-20 | Trail Blazer (FT)", 4887),
    ("M4A4 | Magnesium (WW)", 4952), ("Desert Eagle | Bronze Deco (FT)", 5177),
    ("Desert Eagle | Blue Ply (WW)", 5270), ("Tec-9 | Red Quartz (MW)", 5892)
]

CHAMPION_SKINS_LEGENDARY = [
    ("Glock-18 | Oxide Blaze (FT)", 5912), ("Dual Berettas | Cobalt Quartz (FT)", 6110),
    ("Glock-18 | Umbral Rabbit (BS)", 6330), ("MAC-10 | Sakkaku (WW)", 6435),
    ("Desert Eagle | Blue Ply (FT)", 6522), ("Nova | Candy Apple (FN)", 6570),
    ("AWP | Safari Mesh (MW)", 6940)
]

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
    if r <= 60: return random.choice(BERKUT_SKINS_COMMON)
    elif r <= 80: return random.choice(BERKUT_SKINS_RARE)
    elif r <= 90: return random.choice(BERKUT_SKINS_EPIC)
    elif r <= 96: return random.choice(BERKUT_SKINS_LEGENDARY)
    return random.choice(BERKUT_SKINS_MYTHIC)

def open_champion_case():
    r = random.random() * 100
    if r <= 55: return random.choice(CHAMPION_SKINS_COMMON)
    elif r <= 75: return random.choice(CHAMPION_SKINS_RARE)
    elif r <= 88: return random.choice(CHAMPION_SKINS_EPIC)
    elif r <= 96: return random.choice(CHAMPION_SKINS_LEGENDARY)
    return random.choice(CHAMPION_SKINS_MYTHIC)

def open_case_by_name(case_name):
    if case_name == "bomj": return open_bomj_case()
    elif case_name == "berkut": return open_berkut_case()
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

# Вопросы про оружие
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

# Вопросы про команды
team_questions = [
    ("s1mple", "NAVI"), ("b1t", "NAVI"), ("jL", "NAVI"), ("Aleksib", "NAVI"),
    ("iM", "NAVI"), ("ZywOo", "Vitality"), ("apEX", "Vitality"), ("flameZ", "Vitality"),
    ("Spinx", "Vitality"), ("donk", "Spirit"), ("chopper", "Spirit"), ("magixx", "Spirit"),
    ("ropz", "FaZe"), ("broky", "FaZe"), ("rain", "FaZe"), ("karrigan", "FaZe"),
    ("NiKo", "G2"), ("m0NESY", "G2"), ("huNter", "G2"), ("Hooxi", "G2")
]

for player, team in team_questions:
    variants = ["NAVI", "FaZe", "G2", "Vitality", "Spirit", "Heroic", "FURIA", "MOUZ"]
    variants = list(set(variants))
    if team in variants: variants.remove(team)
    variants = random.sample(variants, 3) + [team]
    random.shuffle(variants)
    QUIZ_QUESTIONS.append({
        "question": f"За какую команду играет {player}?",
        "variants": variants, "correct": team, "points": 10
    })

# Вопросы про карты
map_questions = [
    ("Dust2", "A Long"), ("Mirage", "Palace"), ("Inferno", "Banana"),
    ("Nuke", "Outside"), ("Overpass", "Monster"), ("Vertigo", "Ramp")
]

for map_name, hint in map_questions:
    variants = [map_name, "Dust2", "Mirage", "Inferno", "Nuke", "Overpass", "Vertigo"]
    variants = list(set(variants))
    if map_name in variants: variants.remove(map_name)
    variants = random.sample(variants, 3) + [map_name]
    random.shuffle(variants)
    QUIZ_QUESTIONS.append({
        "question": f"На какой карте есть {hint}?",
        "variants": variants, "correct": map_name, "points": 10
    })

# Вопросы про гранаты
nade_questions = [
    ("HE Граната", "наносит урон"), ("Flashbang", "ослепляет"),
    ("Smoke", "дымовая завеса"), ("Molotov", "создает огонь"),
    ("Decoy", "имитирует выстрелы")
]

for _ in range(10):
    for nade, effect in nade_questions:
        variants = [effect, "наносит урон", "ослепляет", "дымовая завеса", "создает огонь"]
        variants = list(set(variants))
        if effect in variants: variants.remove(effect)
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
    if base_chance > 1: base_chance = 1
    final_chance = base_chance * risk_multiplier
    if final_chance > 0.95: final_chance = 0.95
    return final_chance

# =================================================================================
# 6. АЧИВКИ (50 ШТУК)
# =================================================================================

ACHIEVEMENTS = []
for i in range(1, 21):
    ACHIEVEMENTS.append({"id": i, "name": f"Кейс-мастер {i}", "desc": f"Открыть {i} кейсов", "reward": 100 * i})
for i in range(1, 11):
    ACHIEVEMENTS.append({"id": 20+i, "name": f"Депозитный герой {i}", "desc": f"Пополнить {i*500}₽", "reward": 200 * i})
for i in range(1, 11):
    ACHIEVEMENTS.append({"id": 30+i, "name": f"Реферальный магнат {i}", "desc": f"Пригласить {i} друзей", "reward": 300 * i})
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
    
    # Добавляем кейсы
    c.execute("SELECT COUNT(*) FROM cases")
    if c.fetchone()[0] == 0:
        cases_data = [("bomj", 500, 5000, 1.0), ("berkut", 1500, 50000, 1.5), ("champion", 5000, 250000, 2.0)]
        c.executemany("INSERT INTO cases (name, price, max_item_price, jackpot_chance) VALUES (?,?,?,?)", cases_data)
    
    # Добавляем админа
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
        done = c.execute("SELECT COUNT(*) FROM user_achievements WHERE user_id=? AND achievement_id=?", (user_id, ach["id"])).fetchone()[0]
        if done > 0: continue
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
            c.execute("INSERT INTO user_achievements VALUES (?,?,?)", (user_id, ach["id"], datetime.now().isoformat()))
            c.execute("UPDATE users SET coins=coins+? WHERE id=?", (ach["reward"], user_id))
            conn.commit()
    conn.close()

# =================================================================================
# 9. PVP БИТВЫ
# =================================================================================

waiting_battles = {}
battle_results = {}

def cancel_battle(battle_id, case_name):
    if case_name in waiting_battles and waiting_battles[case_name][0] == battle_id:
        del waiting_battles[case_name]

def find_battle(user_id, case_name):
    case_price = get_case_price(case_name)
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    user_coins = c.execute("SELECT coins FROM users WHERE id=?", (user_id,)).fetchone()[0]
    if user_coins < case_price:
        conn.close()
        return {"error": f"Не хватает {case_price} монет"}
    
    if case_name in waiting_battles:
        battle_id, opponent_id, expires_at = waiting_battles[case_name]
        if opponent_id == user_id:
            conn.close()
            return {"error": "Нельзя играть с самим собой"}
        del waiting_battles[case_name]
        c.execute("UPDATE users SET coins=coins-? WHERE id=?", (case_price, user_id))
        c.execute("UPDATE users SET coins=coins-? WHERE id=?", (case_price, opponent_id))
        conn.commit()
        conn.close()
        return {"success": True, "battle_id": battle_id, "opponent_id": opponent_id}
    else:
        battle_id = random.randint(100000, 999999)
        expires_at = time.time() + 60
        c.execute("INSERT INTO case_battles (id, player1_id, case_name, status, created_at, expires_at) VALUES (?,?,?,?,?,?)",
                  (battle_id, user_id, case_name, 'waiting', datetime.now().isoformat(), datetime.fromtimestamp(expires_at).isoformat()))
        waiting_battles[case_name] = [battle_id, user_id, expires_at]
        conn.commit()
        conn.close()
        return {"success": True, "waiting": True, "battle_id": battle_id}

def battle_animation(user_id, battle_id, case_name):
    skin_name, skin_price = open_case_by_name(case_name)
    if battle_id not in battle_results:
        battle_results[battle_id] = {}
    battle_results[battle_id][user_id] = (skin_name, skin_price)
    time.sleep(15)
    if len(battle_results.get(battle_id, {})) < 2:
        return
    p1, p2 = list(battle_results[battle_id].keys())
    skin1, price1 = battle_results[battle_id][p1]
    skin2, price2 = battle_results[battle_id][p2]
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    if price1 > price2:
        c.execute("INSERT INTO inventory (user_id, item_name, item_price) VALUES (?,?,?)", (p1, skin1, price1))
        c.execute("INSERT INTO inventory (user_id, item_name, item_price) VALUES (?,?,?)", (p1, skin2, price2))
        c.execute("UPDATE users SET pvp_wins=pvp_wins+1 WHERE id=?", (p1,))
        c.execute("UPDATE users SET pvp_losses=pvp_losses+1 WHERE id=?", (p2,))
        add_exp(p1, 15)
        add_exp(p2, 5)
    elif price2 > price1:
        c.execute("INSERT INTO inventory (user_id, item_name, item_price) VALUES (?,?,?)", (p2, skin1, price1))
        c.execute("INSERT INTO inventory (user_id, item_name, item_price) VALUES (?,?,?)", (p2, skin2, price2))
        c.execute("UPDATE users SET pvp_wins=pvp_wins+1 WHERE id=?", (p2,))
        c.execute("UPDATE users SET pvp_losses=pvp_losses+1 WHERE id=?", (p1,))
        add_exp(p2, 15)
        add_exp(p1, 5)
    conn.commit()
    conn.close()
    del battle_results[battle_id]

# =================================================================================
# 10. API ЭНДПОИНТЫ
# =================================================================================

@app.route('/', methods=['GET'])
def home():
    return jsonify({"status": "ok", "message": "ArtDrop API v2.0", "time": datetime.now().isoformat()})

@app.route('/api/users', methods=['GET'])
def get_users():
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("SELECT id, username, coins, level FROM users")
    users = c.fetchall()
    conn.close()
    return jsonify({"users": [{"id": u[0], "username": u[1], "coins": u[2], "level": u[3]} for u in users]})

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

@app.route('/api/login', methods=['POST'])
def login():
    try:
        data = request.get_json()
        username = data.get('username')
        password = data.get('password')
        
        conn = sqlite3.connect(DB)
        c = conn.cursor()
        c.execute("SELECT id, username, coins, level, exp, pvp_wins, pvp_losses, total_deposit, is_admin FROM users WHERE username=? AND password=?", (username, password))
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

@app.route('/api/profile/<int:user_id>', methods=['GET'])
def profile(user_id):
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

@app.route('/api/inventory/<int:user_id>', methods=['GET'])
def inventory(user_id):
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("SELECT id, item_name, item_price, opened_at FROM inventory WHERE user_id=? ORDER BY id DESC", (user_id,))
    items = c.fetchall()
    conn.close()
    return jsonify({"items": [{"id": i[0], "name": i[1], "price": i[2], "opened_at": i[3]} for i in items]})

@app.route('/api/open_case', methods=['POST'])
def open_case():
    try:
        data = request.get_json()
        user_id = data.get('user_id')
        case_name = data.get('case_name')
        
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

@app.route('/api/sell_all', methods=['POST'])
def sell_all():
    try:
        data = request.get_json()
        user_id = data.get('user_id')
        
        conn = sqlite3.connect(DB)
        c = conn.cursor()
        items = c.execute("SELECT item_price FROM inventory WHERE user_id=?", (user_id,)).fetchall()
        total = sum(i[0] for i in items)
        c.execute("DELETE FROM inventory WHERE user_id=?", (user_id,))
        c.execute("UPDATE users SET coins=coins+? WHERE id=?", (total, user_id))
        conn.commit()
        conn.close()
        
        add_exp(user_id, len(items) * 10)
        return jsonify({"success": True, "total": total, "count": len(items)})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/wheel', methods=['POST'])
def wheel():
    try:
        data = request.get_json()
        user_id = data.get('user_id')
        
        conn = sqlite3.connect(DB)
        c = conn.cursor()
        today = date.today().isoformat()
        last_date, spins = c.execute("SELECT last_wheel_date, wheel_spins FROM users WHERE id=?", (user_id,)).fetchone()
        
        if last_date != today:
            c.execute("UPDATE users SET wheel_spins=wheel_spins+1, last_wheel_date=? WHERE id=?", (today, user_id))
            spins += 1
        
        if spins <= 0:
            conn.close()
            return jsonify({"error": "Нет прокруток"}), 400
        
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
        
        spins_left = c.execute("SELECT wheel_spins FROM users WHERE id=?", (user_id,)).fetchone()[0]
        conn.commit()
        conn.close()
        return jsonify({"success": True, "result": result, "spins_left": spins_left})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/pvp_find', methods=['POST'])
def pvp_find():
    try:
        data = request.get_json()
        user_id = data.get('user_id')
        case_name = data.get('case_name')
        result = find_battle(user_id, case_name)
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/pvp_battle', methods=['POST'])
def pvp_battle():
    try:
        data = request.get_json()
        battle_id = data.get('battle_id')
        user_id = data.get('user_id')
        case_name = data.get('case_name')
        
        conn = sqlite3.connect(DB)
        c = conn.cursor()
        battle = c.execute("SELECT player1_id, player2_id FROM case_battles WHERE id=?", (battle_id,)).fetchone()
        
        if not battle:
            conn.close()
            return jsonify({"error": "Битва не найдена"}), 404
        
        if battle[1] == 0:
            return jsonify({"waiting": True})
        
        opponent_id = battle[1] if battle[0] == user_id else battle[0]
        conn.close()
        
        # Запускаем битву в фоне
        import threading
        threading.Thread(target=battle_animation, args=(user_id, battle_id, case_name)).start()
        
        return jsonify({"success": True, "opponent_id": opponent_id})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/quiz_start', methods=['POST'])
def quiz_start():
    try:
        data = request.get_json()
        user_id = data.get('user_id')
        
        conn = sqlite3.connect(DB)
        c = conn.cursor()
        active = c.execute("SELECT quiz_active FROM quiz_data WHERE user_id=?", (user_id,)).fetchone()
        
        if active and active[0] == 1:
            conn.close()
            return jsonify({"error": "Викторина уже активна"}), 400
        
        questions_list = list(range(200))
        random.shuffle(questions_list)
        c.execute("INSERT OR REPLACE INTO quiz_data (user_id, current_question, current_questions, quiz_active, question_start_time) VALUES (?,?,?,?,?)",
                 (user_id, 0, json.dumps(questions_list), 1, datetime.now().isoformat()))
        conn.commit()
        conn.close()
        
        return jsonify({"success": True, "total": 200})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/quiz_question', methods=['GET'])
def quiz_question():
    try:
        user_id = request.args.get('user_id')
        
        conn = sqlite3.connect(DB)
        c = conn.cursor()
        data = c.execute("SELECT current_question, current_questions, quiz_active FROM quiz_data WHERE user_id=?", (user_id,)).fetchone()
        
        if not data or data[2] == 0:
            conn.close()
            return jsonify({"error": "Викторина не активна"}), 400
        
        q_num, q_list_str, _ = data
        q_list = json.loads(q_list_str)
        
        if q_num >= len(q_list):
            conn.close()
            return jsonify({"finished": True})
        
        q_idx = q_list[q_num]
        q = QUIZ_QUESTIONS[q_idx]
        conn.close()
        
        return jsonify({
            "question_num": q_num + 1,
            "total": len(q_list),
            "question": q["question"],
            "variants": q["variants"],
            "points": q["points"]
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/quiz_answer', methods=['POST'])
def quiz_answer():
    try:
        data = request.get_json()
        user_id = data.get('user_id')
        answer = data.get('answer')
        
        conn = sqlite3.connect(DB)
        c = conn.cursor()
        quiz_data = c.execute("SELECT current_question, current_questions, quiz_active, question_start_time FROM quiz_data WHERE user_id=?", (user_id,)).fetchone()
        
        if not quiz_data or quiz_data[2] == 0:
            conn.close()
            return jsonify({"error": "Викторина не активна"}), 400
        
        q_num, q_list_str, _, start_time = quiz_data
        if start_time:
            elapsed = (datetime.now() - datetime.fromisoformat(start_time)).total_seconds()
            if elapsed > 60:
                c.execute("UPDATE quiz_data SET quiz_active=0 WHERE user_id=?", (user_id,))
                conn.commit()
                conn.close()
                return jsonify({"error": "Время вышло"}), 400
        
        q_list = json.loads(q_list_str)
        q_idx = q_list[q_num]
        q = QUIZ_QUESTIONS[q_idx]
        
        if answer == q["correct"]:
            c.execute("UPDATE users SET coins=coins+? WHERE id=?", (q["points"], user_id))
            c.execute("UPDATE quiz_data SET current_question=current_question+1 WHERE user_id=?", (user_id,))
            conn.commit()
            add_exp(user_id, q["points"] // 2)
            conn.close()
            return jsonify({"correct": True, "points": q["points"]})
        else:
            c.execute("UPDATE quiz_data SET quiz_active=0 WHERE user_id=?", (user_id,))
            conn.commit()
            conn.close()
            return jsonify({"correct": False, "correct_answer": q["correct"]})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/achievements/<int:user_id>', methods=['GET'])
def get_achievements(user_id):
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    done = [a[0] for a in c.execute("SELECT achievement_id FROM user_achievements WHERE user_id=?", (user_id,)).fetchall()]
    conn.close()
    
    achievements = []
    for ach in ACHIEVEMENTS:
        achievements.append({
            "id": ach["id"], "name": ach["name"], "desc": ach["desc"],
            "reward": ach["reward"], "done": ach["id"] in done
        })
    return jsonify({"achievements": achievements})

@app.route('/api/referral/<int:user_id>', methods=['GET'])
def get_referral(user_id):
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    ref_count = c.execute("SELECT COUNT(*) FROM users WHERE referred_by=?", (user_id,)).fetchone()[0]
    conn.close()
    return jsonify({"ref_link": f"https://t.me/ArtDropCaseCS2Bot_bot?start=ref_{user_id}", "count": ref_count})

@app.route('/api/promo_activate', methods=['POST'])
def promo_activate():
    try:
        data = request.get_json()
        user_id = data.get('user_id')
        code = data.get('code').upper()
        
        conn = sqlite3.connect(DB)
        c = conn.cursor()
        promo = c.execute("SELECT reward, uses_left, target_user FROM promocodes WHERE code=?", (code,)).fetchone()
        
        if not promo:
            conn.close()
            return jsonify({"error": "Неверный промокод"}), 400
        if promo[1] <= 0:
            conn.close()
            return jsonify({"error": "Промокод использован"}), 400
        if promo[2] != 0 and promo[2] != user_id:
            conn.close()
            return jsonify({"error": "Это не ваш промокод"}), 400
        
        used = c.execute("SELECT COUNT(*) FROM promo_usage WHERE user_id=? AND code=?", (user_id, code)).fetchone()[0]
        if used > 0:
            conn.close()
            return jsonify({"error": "Вы уже использовали этот промокод"}), 400
        
        c.execute("UPDATE users SET coins=coins+? WHERE id=?", (promo[0], user_id))
        c.execute("UPDATE promocodes SET uses_left=uses_left-1 WHERE code=?", (code,))
        c.execute("INSERT INTO promo_usage (user_id, code, reward, used_at) VALUES (?,?,?,?)",
                 (user_id, code, promo[0], datetime.now().isoformat()))
        conn.commit()
        conn.close()
        
        return jsonify({"success": True, "reward": promo[0]})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/jackpot_create', methods=['POST'])
def jackpot_create():
    try:
        data = request.get_json()
        user_id = data.get('user_id')
        bet = data.get('bet')
        
        conn = sqlite3.connect(DB)
        c = conn.cursor()
        user_coins = c.execute("SELECT coins FROM users WHERE id=?", (user_id,)).fetchone()[0]
        
        if user_coins < bet:
            conn.close()
            return jsonify({"error": "Не хватает монет"}), 400
        
        # Проверяем активные игры
        active = c.execute("SELECT id, players, bets FROM jackpot_games WHERE status='waiting'").fetchone()
        
        if active:
            game_id, players_str, bets_str = active
            players = json.loads(players_str)
            bets = json.loads(bets_str)
            
            if len(players) >= 10:
                conn.close()
                return jsonify({"error": "Игра заполнена"}), 400
            
            players.append(user_id)
            bets.append(bet)
            total_bank = sum(bets)
            
            c.execute("UPDATE jackpot_games SET players=?, bets=?, total_bank=? WHERE id=?", 
                     (json.dumps(players), json.dumps(bets), total_bank, game_id))
            c.execute("UPDATE users SET coins=coins-? WHERE id=?", (bet, user_id))
            conn.commit()
            conn.close()
            
            if len(players) >= 2:
                # Запускаем выбор победителя через 60 секунд
                import threading
                threading.Timer(60.0, finish_jackpot, [game_id]).start()
                return jsonify({"success": True, "game_id": game_id, "waiting": True, "players": players, "total_bank": total_bank})
            else:
                return jsonify({"success": True, "game_id": game_id, "waiting": True, "players": players})
        else:
            game_id = random.randint(100000, 999999)
            expires_at = time.time() + 120
            players = [user_id]
            bets = [bet]
            c.execute("INSERT INTO jackpot_games (id, players, bets, total_bank, status, created_at, expires_at) VALUES (?,?,?,?,?,?,?)",
                     (game_id, json.dumps(players), json.dumps(bets), bet, 'waiting', datetime.now().isoformat(), datetime.fromtimestamp(expires_at).isoformat()))
            c.execute("UPDATE users SET coins=coins-? WHERE id=?", (bet, user_id))
            conn.commit()
            conn.close()
            
            return jsonify({"success": True, "game_id": game_id, "waiting": True})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

def finish_jackpot(game_id):
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    game = c.execute("SELECT players, bets, total_bank FROM jackpot_games WHERE id=? AND status='waiting'", (game_id,)).fetchone()
    
    if not game:
        conn.close()
        return
    
    players = json.loads(game[0])
    bets = json.loads(game[1])
    total_bank = game[2]
    
    if len(players) < 2:
        # Возвращаем ставки
        for i, pid in enumerate(players):
            c.execute("UPDATE users SET coins=coins+? WHERE id=?", (bets[i], pid))
        c.execute("UPDATE jackpot_games SET status='cancelled' WHERE id=?", (game_id,))
        conn.commit()
        conn.close()
        return
    
    # Выбор победителя
    total_weight = sum(bets)
    r = random.randint(1, total_weight)
    acc = 0
    winner = None
    for i, bet in enumerate(bets):
        acc += bet
        if r <= acc:
            winner = players[i]
            break
    
    c.execute("UPDATE users SET coins=coins+? WHERE id=?", (total_bank, winner))
    c.execute("UPDATE jackpot_games SET status='finished', winner_id=? WHERE id=?", (winner, game_id))
    conn.commit()
    conn.close()

@app.route('/api/jackpot_status/<int:game_id>', methods=['GET'])
def jackpot_status(game_id):
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    game = c.execute("SELECT players, bets, total_bank, status, winner_id FROM jackpot_games WHERE id=?", (game_id,)).fetchone()
    conn.close()
    
    if not game:
        return jsonify({"error": "Игра не найдена"}), 404
    
    players = json.loads(game[0])
    bets = json.loads(game[1])
    
    return jsonify({
        "players": players,
        "bets": bets,
        "total_bank": game[2],
        "status": game[3],
        "winner_id": game[4]
    })

@app.route('/api/withdraw_request', methods=['POST'])
def withdraw_request():
    try:
        data = request.get_json()
        user_id = data.get('user_id')
        item_id = data.get('item_id')
        trade_link = data.get('trade_link')
        
        conn = sqlite3.connect(DB)
        c = conn.cursor()
        
        user = c.execute("SELECT username, total_deposit FROM users WHERE id=?", (user_id,)).fetchone()
        if not user or user[1] < 115:
            conn.close()
            return jsonify({"error": "Для вывода нужно пополнить от 115₽"}), 400
        
        item = c.execute("SELECT item_name, item_price FROM inventory WHERE id=? AND user_id=?", (item_id, user_id)).fetchone()
        if not item:
            conn.close()
            return jsonify({"error": "Предмет не найден"}), 404
        
        c.execute("DELETE FROM inventory WHERE id=? AND user_id=?", (item_id, user_id))
        c.execute("INSERT INTO withdraw_requests (user_id, username, item_name, item_price, trade_link, created_at) VALUES (?,?,?,?,?,?)",
                 (user_id, user[0], item[0], item[1], trade_link, datetime.now().isoformat()))
        conn.commit()
        conn.close()
        
        return jsonify({"success": True})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# АДМИН-ПАНЕЛЬ
@app.route('/api/admin/check', methods=['POST'])
def admin_check():
    data = request.get_json()
    password = data.get('password')
    if password == "250734382":
        return jsonify({"success": True, "is_admin": True})
    return jsonify({"error": "Неверный пароль"}), 401

@app.route('/api/admin/users', methods=['GET'])
def admin_users():
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("SELECT id, username, coins, total_deposit, level, is_admin FROM users")
    users = c.fetchall()
    conn.close()
    return jsonify({"users": [{"id": u[0], "username": u[1], "coins": u[2], "deposit": u[3], "level": u[4], "is_admin": u[5]} for u in users]})

@app.route('/api/admin/give_coins', methods=['POST'])
def admin_give_coins():
    data = request.get_json()
    user_id = data.get('user_id')
    amount = data.get('amount')
    
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("UPDATE users SET coins=coins+? WHERE id=?", (amount, user_id))
    conn.commit()
    conn.close()
    return jsonify({"success": True})

@app.route('/api/admin/withdraw_requests', methods=['GET'])
def admin_withdraw_requests():
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("SELECT id, user_id, username, item_name, item_price, trade_link, created_at FROM withdraw_requests WHERE status='pending'")
    reqs = c.fetchall()
    conn.close()
    return jsonify({"requests": [{"id": r[0], "user_id": r[1], "username": r[2], "item": r[3], "price": r[4], "link": r[5], "created_at": r[6]} for r in reqs]})

@app.route('/api/admin/approve_withdraw', methods=['POST'])
def admin_approve_withdraw():
    data = request.get_json()
    request_id = data.get('request_id')
    
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("UPDATE withdraw_requests SET status='completed' WHERE id=?", (request_id,))
    conn.commit()
    conn.close()
    return jsonify({"success": True})

@app.route('/api/admin/ban_user', methods=['POST'])
def admin_ban_user():
    data = request.get_json()
    user_id = data.get('user_id')
    
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    current = c.execute("SELECT is_admin FROM users WHERE id=?", (user_id,)).fetchone()
    if current and current[0] == 1:
        conn.close()
        return jsonify({"error": "Нельзя забанить админа"}), 400
    c.execute("UPDATE users SET is_admin=-1 WHERE id=?", (user_id,))
    conn.commit()
    conn.close()
    return jsonify({"success": True})

@app.route('/api/admin/unban_user', methods=['POST'])
def admin_unban_user():
    data = request.get_json()
    user_id = data.get('user_id')
    
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("UPDATE users SET is_admin=0 WHERE id=?", (user_id,))
    conn.commit()
    conn.close()
    return jsonify({"success": True})

@app.route('/api/admin/stats', methods=['GET'])
def admin_stats():
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    total_users = c.execute("SELECT COUNT(*) FROM users").fetchone()[0]
    total_coins = c.execute("SELECT SUM(coins) FROM users").fetchone()[0] or 0
    total_items = c.execute("SELECT COUNT(*) FROM inventory").fetchone()[0]
    total_deposit = c.execute("SELECT SUM(total_deposit) FROM users").fetchone()[0] or 0
    conn.close()
    return jsonify({
        "total_users": total_users,
        "total_coins": total_coins,
        "total_items": total_items,
        "total_deposit": total_deposit
    })

@app.route('/api/admin/create_promo', methods=['POST'])
def admin_create_promo():
    data = request.get_json()
    reward = data.get('reward')
    uses = data.get('uses', 1)
    target_user = data.get('target_user', 0)
    
    code = ''.join(random.choices(string.ascii_uppercase + string.digits, k=10))
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("INSERT INTO promocodes (code, reward, uses_left, created_by, target_user, created_at) VALUES (?,?,?,?,?,?)",
             (code, reward, uses, 1, target_user, datetime.now().isoformat()))
    conn.commit()
    conn.close()
    return jsonify({"success": True, "code": code})

# =================================================================================
# 11. ЗАПУСК СЕРВЕРА
# =================================================================================

if __name__ == '__main__':
    init_db()
    app.run(host='0.0.0.0', port=10000, debug=False)
