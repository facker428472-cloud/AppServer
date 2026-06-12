# server.py - ПОЛНЫЙ СЕРВЕР С WAL-РЕЖИМОМ, АПГРЕЙДОМ, PVP И СТАБИЛЬНОСТЬЮ
from flask import Flask, request, jsonify
from flask_cors import CORS
import sqlite3
import json
import random
import string
import time
import threading
import queue
from datetime import datetime, date, timedelta
from contextlib import contextmanager
import hashlib
import hmac

app = Flask(__name__)
CORS(app)

DB = "artdrop.db"
DB_TIMEOUT = 60
DB_CACHE_SIZE = -20000

# ============ ПУЛ КОННЕКШЕНОВ ДЛЯ АСИНХРОННОСТИ ============
class DatabasePool:
    def __init__(self, max_connections=10):
        self._connections = queue.Queue(maxsize=max_connections)
        self._max_connections = max_connections
        for _ in range(max_connections):
            self._connections.put(self._create_connection())
    
    def _create_connection(self):
        conn = sqlite3.connect(DB, timeout=DB_TIMEOUT, check_same_thread=False)
        conn.execute(f'PRAGMA cache_size={DB_CACHE_SIZE}')
        conn.execute('PRAGMA journal_mode=WAL')
        conn.execute('PRAGMA synchronous=NORMAL')
        conn.execute('PRAGMA busy_timeout=60000')
        conn.row_factory = sqlite3.Row
        return conn
    
    @contextmanager
    def get_connection(self):
        conn = self._connections.get()
        try:
            yield conn
            conn.commit()
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            self._connections.put(conn)

db_pool = DatabasePool(max_connections=15)

# ============ ВСЕ СКИНЫ ИЗ БОТА ============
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

# ============ ФУНКЦИИ КЕЙСОВ ============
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

# ============ КОЛЕСО ФОРТУНЫ ============
WHEEL_PRIZES = [
    ("50 coins", 50, 0, None), ("100 coins", 100, 0, None),
    ("250 coins", 250, 0, None), ("500 coins", 500, 0, None),
    ("1000 coins", 1000, 0, None), ("5% discount", 0, 5, None),
    ("10% discount", 0, 10, None), ("15% discount", 0, 15, None),
    ("25% discount", 0, 25, None), ("Bomj Case", 0, 0, "bomj"),
    ("Berkut Case", 0, 0, "berkut"), ("Champion Case", 0, 0, "champion")
]

# ============ ВИКТОРИНА ============
QUIZ_QUESTIONS = []
for i in range(1, 51):
    QUIZ_QUESTIONS.append({
        "question": f"Question {i}: How much does AK-47 cost in CS2?",
        "variants": ["2700", "3100", "2900", "4750"],
        "correct": "2700", "points": 10
    })
for i in range(51, 101):
    QUIZ_QUESTIONS.append({
        "question": f"Question {i}: Which team does s1mple play for?",
        "variants": ["NAVI", "G2", "FaZe", "Vitality"],
        "correct": "NAVI", "points": 10
    })
for i in range(101, 151):
    QUIZ_QUESTIONS.append({
        "question": f"Question {i}: Which map has Banana?",
        "variants": ["Inferno", "Dust2", "Mirage", "Nuke"],
        "correct": "Inferno", "points": 10
    })
random.shuffle(QUIZ_QUESTIONS)

# ============ АПГРЕЙД ============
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

# ============ АЧИВКИ ============
ACHIEVEMENTS = []
for i in range(1, 21):
    ACHIEVEMENTS.append({"id": i, "name": f"Case Master {i}", "desc": f"Open {i} cases", "reward": 100 * i})
for i in range(1, 11):
    ACHIEVEMENTS.append({"id": 20+i, "name": f"Deposit Hero {i}", "desc": f"Deposit {i*500} RUB", "reward": 200 * i})
for i in range(1, 11):
    ACHIEVEMENTS.append({"id": 30+i, "name": f"Referral Magnate {i}", "desc": f"Invite {i} friends", "reward": 300 * i})
ACHIEVEMENTS.append({"id": 46, "name": "Collector", "desc": "Collect 50 items", "reward": 5000})
ACHIEVEMENTS.append({"id": 47, "name": "Millionaire", "desc": "Get 1M coins", "reward": 10000})
ACHIEVEMENTS.append({"id": 48, "name": "Legend", "desc": "Reach level 50", "reward": 50000})
ACHIEVEMENTS.append({"id": 49, "name": "Scholar", "desc": "Complete quiz", "reward": 10000})
ACHIEVEMENTS.append({"id": 50, "name": "PVP Champion", "desc": "Win 100 PVP battles", "reward": 15000})

# ============ PVP БИТВЫ ============
waiting_battles = {}
battle_results = {}
battle_lock = threading.Lock()

def find_pvp_battle(user_id, case_name):
    with battle_lock:
        case_price = get_case_price(case_name)
        if case_name in waiting_battles:
            battle_id, opponent_id = waiting_battles[case_name]
            del waiting_battles[case_name]
            return {"success": True, "battle_id": battle_id, "opponent_id": opponent_id, "case_name": case_name, "price": case_price}
        else:
            battle_id = random.randint(100000, 999999)
            waiting_battles[case_name] = (battle_id, user_id)
            return {"waiting": True, "battle_id": battle_id}

def get_pvp_result(battle_id):
    with battle_lock:
        if battle_id in battle_results:
            return battle_results[battle_id]
    return None

def set_pvp_result(battle_id, user1_id, user2_id, winner_id, skin1, price1, skin2, price2):
    with battle_lock:
        battle_results[battle_id] = {
            "user1_id": user1_id, "user2_id": user2_id,
            "winner_id": winner_id, "skin1": skin1, "price1": price1,
            "skin2": skin2, "price2": price2
        }

# ============ ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ ============
def add_exp(user_id, amount):
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        level, exp = c.execute("SELECT level, exp FROM users WHERE id=?", (user_id,)).fetchone()
        exp += amount
        while exp >= level * 1000:
            exp -= level * 1000
            level += 1
            c.execute("UPDATE users SET coins=coins+100 WHERE id=?", (user_id,))
        c.execute("UPDATE users SET level=?, exp=? WHERE id=?", (level, exp, user_id))

def check_achievements(user_id):
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        for ach in ACHIEVEMENTS:
            done = c.execute("SELECT COUNT(*) FROM user_achievements WHERE user_id=? AND achievement_id=?", (user_id, ach["id"])).fetchone()[0]
            if done > 0:
                continue
            progress = 0
            if "Case Master" in ach["name"]:
                progress = c.execute("SELECT COUNT(*) FROM inventory WHERE user_id=?", (user_id,)).fetchone()[0]
            elif "Deposit Hero" in ach["name"]:
                progress = c.execute("SELECT total_deposit FROM users WHERE id=?", (user_id,)).fetchone()[0] or 0
            elif "Referral Magnate" in ach["name"]:
                progress = c.execute("SELECT COUNT(*) FROM users WHERE referred_by=?", (user_id,)).fetchone()[0]
            elif ach["name"] == "Collector":
                progress = c.execute("SELECT COUNT(*) FROM inventory WHERE user_id=?", (user_id,)).fetchone()[0]
            elif ach["name"] == "Millionaire":
                progress = c.execute("SELECT coins FROM users WHERE id=?", (user_id,)).fetchone()[0] or 0
            elif ach["name"] == "Legend":
                progress = c.execute("SELECT level FROM users WHERE id=?", (user_id,)).fetchone()[0] or 0
            elif ach["name"] == "PVP Champion":
                progress = c.execute("SELECT pvp_wins FROM users WHERE id=?", (user_id,)).fetchone()[0] or 0
            need = int(ach["desc"].split()[-1]) if ach["desc"].split() else 0
            if progress >= need:
                c.execute("INSERT INTO user_achievements VALUES (?,?,?)", (user_id, ach["id"], datetime.now().isoformat()))
                c.execute("UPDATE users SET coins=coins+? WHERE id=?", (ach["reward"], user_id))

# ============ ИНИЦИАЛИЗАЦИЯ БД ============
def init_db():
    with db_pool.get_connection() as conn:
        c = conn.cursor()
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
        c.execute('''CREATE TABLE IF NOT EXISTS inventory (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            item_name TEXT,
            item_price INTEGER,
            opened_at TEXT
        )''')
        c.execute('''CREATE TABLE IF NOT EXISTS cases (
            name TEXT PRIMARY KEY,
            price INTEGER,
            max_item_price INTEGER,
            jackpot_chance REAL
        )''')
        c.execute('''CREATE TABLE IF NOT EXISTS case_battles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            player1_id INTEGER,
            player2_id INTEGER DEFAULT 0,
            case_name TEXT,
            status TEXT DEFAULT 'waiting',
            created_at TEXT,
            expires_at TEXT
        )''')
        c.execute('''CREATE TABLE IF NOT EXISTS quiz_data (
            user_id INTEGER PRIMARY KEY,
            current_question INTEGER DEFAULT 0,
            current_questions TEXT DEFAULT '',
            quiz_active INTEGER DEFAULT 0,
            question_start_time TEXT DEFAULT NULL
        )''')
        c.execute('''CREATE TABLE IF NOT EXISTS user_achievements (
            user_id INTEGER,
            achievement_id INTEGER,
            achieved_at TEXT,
            PRIMARY KEY (user_id, achievement_id)
        )''')
        c.execute('''CREATE TABLE IF NOT EXISTS promocodes (
            code TEXT PRIMARY KEY,
            reward INTEGER,
            uses_left INTEGER,
            created_by INTEGER,
            target_user INTEGER DEFAULT 0,
            created_at TEXT
        )''')
        c.execute('''CREATE TABLE IF NOT EXISTS promo_usage (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            username TEXT,
            code TEXT,
            reward INTEGER,
            used_at TEXT
        )''')
        c.execute('''CREATE TABLE IF NOT EXISTS deposit_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            amount INTEGER,
            discount_used INTEGER,
            created_at TEXT
        )''')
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
        c.execute("SELECT COUNT(*) FROM cases")
        if c.fetchone()[0] == 0:
            cases_data = [("bomj", 500, 5000, 1.0), ("berkut", 1500, 50000, 1.5), ("champion", 5000, 250000, 2.0)]
            c.executemany("INSERT INTO cases (name, price, max_item_price, jackpot_chance) VALUES (?,?,?,?)", cases_data)
        c.execute("SELECT COUNT(*) FROM users WHERE is_admin=1")
        if c.fetchone()[0] == 0:
            c.execute("INSERT INTO users (username, password, coins, is_admin, created_at) VALUES (?,?,?,?,?)",
                      ("admin", "250734382", 1000000, 1, datetime.now().isoformat()))
        c.execute("SELECT COUNT(*) FROM users WHERE username='test'")
        if c.fetchone()[0] == 0:
            c.execute("INSERT INTO users (username, password, coins, created_at, last_wheel_date) VALUES (?,?,?,?,?)",
                      ("test", "123", 10000, datetime.now().isoformat(), "2000-01-01"))

# ============ API ЭНДПОИНТЫ ============
@app.route('/')
def home():
    return jsonify({"status": "ok", "message": "ArtDrop API v3.0", "time": datetime.now().isoformat()})

@app.route('/api/users', methods=['GET'])
def get_users():
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        c.execute("SELECT id, username, coins, level FROM users")
        users = c.fetchall()
        return jsonify({"users": [{"id": u[0], "username": u[1], "coins": u[2], "level": u[3]} for u in users]})

@app.route('/api/register', methods=['POST'])
def register():
    try:
        data = request.get_json()
        username = data.get('username')
        password = data.get('password')
        ref_id = data.get('ref_id')
        if not username or not password:
            return jsonify({"error": "Login and password required"}), 400
        if len(password) < 3:
            return jsonify({"error": "Password min 3 characters"}), 400
        with db_pool.get_connection() as conn:
            c = conn.cursor()
            try:
                c.execute("INSERT INTO users (username, password, created_at, last_wheel_date) VALUES (?,?,?,?)",
                         (username, password, datetime.now().isoformat(), "2000-01-01"))
                user_id = c.lastrowid
                if ref_id and ref_id != user_id:
                    c.execute("UPDATE users SET coins=coins+5000 WHERE id=?", (ref_id,))
                    c.execute("UPDATE users SET coins=coins+3000 WHERE id=?", (user_id,))
                    c.execute("UPDATE users SET referred_by=? WHERE id=?", (ref_id, user_id))
                return jsonify({"success": True, "user_id": user_id})
            except sqlite3.IntegrityError:
                return jsonify({"error": "User already exists"}), 400
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/login', methods=['POST'])
def login():
    try:
        data = request.get_json()
        username = data.get('username')
        password = data.get('password')
        with db_pool.get_connection() as conn:
            c = conn.cursor()
            c.execute("SELECT id, username, coins, level, exp, pvp_wins, pvp_losses, total_deposit, is_admin FROM users WHERE username=? AND password=?", (username, password))
            user = c.fetchone()
            if user:
                return jsonify({
                    "user_id": user[0], "username": user[1], "coins": user[2],
                    "level": user[3], "exp": user[4], "wins": user[5],
                    "losses": user[6], "total_deposit": user[7], "is_admin": user[8]
                })
            return jsonify({"error": "Invalid login or password"}), 401
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/profile/<int:user_id>', methods=['GET'])
def profile(user_id):
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        c.execute("SELECT id, username, coins, level, exp, pvp_wins, pvp_losses, total_deposit, wheel_spins FROM users WHERE id=?", (user_id,))
        user = c.fetchone()
        if user:
            return jsonify({
                "id": user[0], "username": user[1], "coins": user[2],
                "level": user[3], "exp": user[4], "wins": user[5],
                "losses": user[6], "total_deposit": user[7], "wheel_spins": user[8]
            })
        return jsonify({"error": "User not found"}), 404

@app.route('/api/inventory/<int:user_id>', methods=['GET'])
def inventory(user_id):
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        c.execute("SELECT id, item_name, item_price, opened_at FROM inventory WHERE user_id=? ORDER BY id DESC", (user_id,))
        items = c.fetchall()
        return jsonify({"items": [{"id": i[0], "name": i[1], "price": i[2], "opened_at": i[3]} for i in items]})

@app.route('/api/open_case', methods=['POST'])
def open_case():
    try:
        data = request.get_json()
        user_id = data.get('user_id')
        case_name = data.get('case_name')
        case_price = get_case_price(case_name)
        with db_pool.get_connection() as conn:
            c = conn.cursor()
            user_coins = c.execute("SELECT coins FROM users WHERE id=?", (user_id,)).fetchone()
            if not user_coins or user_coins[0] < case_price:
                return jsonify({"error": "Not enough coins"}), 400
            c.execute("UPDATE users SET coins=coins-? WHERE id=?", (case_price, user_id))
            item_name, item_price = open_case_by_name(case_name)
            c.execute("INSERT INTO inventory (user_id, item_name, item_price, opened_at) VALUES (?,?,?,?)",
                     (user_id, item_name, item_price, datetime.now().isoformat()))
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
        with db_pool.get_connection() as conn:
            c = conn.cursor()
            item = c.execute("SELECT item_price FROM inventory WHERE id=? AND user_id=?", (item_id, user_id)).fetchone()
            if not item:
                return jsonify({"error": "Item not found"}), 404
            c.execute("DELETE FROM inventory WHERE id=? AND user_id=?", (item_id, user_id))
            c.execute("UPDATE users SET coins=coins+? WHERE id=?", (item[0], user_id))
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
        with db_pool.get_connection() as conn:
            c = conn.cursor()
            items = c.execute("SELECT item_price FROM inventory WHERE user_id=?", (user_id,)).fetchall()
            total = sum(i[0] for i in items)
            c.execute("DELETE FROM inventory WHERE user_id=?", (user_id,))
            c.execute("UPDATE users SET coins=coins+? WHERE id=?", (total, user_id))
        add_exp(user_id, len(items) * 10)
        return jsonify({"success": True, "total": total, "count": len(items)})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/wheel', methods=['POST'])
def wheel():
    try:
        data = request.get_json()
        user_id = data.get('user_id')
        with db_pool.get_connection() as conn:
            c = conn.cursor()
            today = date.today().isoformat()
            last_date, spins = c.execute("SELECT last_wheel_date, wheel_spins FROM users WHERE id=?", (user_id,)).fetchone()
            if last_date != today:
                c.execute("UPDATE users SET wheel_spins=wheel_spins+1, last_wheel_date=? WHERE id=?", (today, user_id))
                spins += 1
            if spins <= 0:
                return jsonify({"error": "No spins left"}), 400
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
            return jsonify({"success": True, "result": result, "spins_left": spins_left})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/quiz_start', methods=['POST'])
def quiz_start():
    try:
        data = request.get_json()
        user_id = data.get('user_id')
        with db_pool.get_connection() as conn:
            c = conn.cursor()
            active = c.execute("SELECT quiz_active FROM quiz_data WHERE user_id=?", (user_id,)).fetchone()
            if active and active[0] == 1:
                return jsonify({"error": "Quiz already active"}), 400
            questions_list = list(range(200))
            random.shuffle(questions_list)
            c.execute("INSERT OR REPLACE INTO quiz_data (user_id, current_question, current_questions, quiz_active, question_start_time) VALUES (?,?,?,?,?)",
                     (user_id, 0, json.dumps(questions_list), 1, datetime.now().isoformat()))
        return jsonify({"success": True, "total": 200})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/quiz_question', methods=['GET'])
def quiz_question():
    try:
        user_id = request.args.get('user_id')
        with db_pool.get_connection() as conn:
            c = conn.cursor()
            data = c.execute("SELECT current_question, current_questions, quiz_active FROM quiz_data WHERE user_id=?", (user_id,)).fetchone()
            if not data or data[2] == 0:
                return jsonify({"error": "Quiz not active"}), 400
            q_num, q_list_str, _ = data
            q_list = json.loads(q_list_str)
            if q_num >= len(q_list):
                return jsonify({"finished": True})
            q_idx = q_list[q_num]
            q = QUIZ_QUESTIONS[q_idx]
            return jsonify({
                "question_num": q_num + 1, "total": len(q_list),
                "question": q["question"], "variants": q["variants"], "points": q["points"]
            })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/quiz_answer', methods=['POST'])
def quiz_answer():
    try:
        data = request.get_json()
        user_id = data.get('user_id')
        answer = data.get('answer')
        with db_pool.get_connection() as conn:
            c = conn.cursor()
            quiz_data = c.execute("SELECT current_question, current_questions, quiz_active, question_start_time FROM quiz_data WHERE user_id=?", (user_id,)).fetchone()
            if not quiz_data or quiz_data[2] == 0:
                return jsonify({"error": "Quiz not active"}), 400
            q_num, q_list_str, _, start_time = quiz_data
            if start_time:
                elapsed = (datetime.now() - datetime.fromisoformat(start_time)).total_seconds()
                if elapsed > 60:
                    c.execute("UPDATE quiz_data SET quiz_active=0 WHERE user_id=?", (user_id,))
                    return jsonify({"error": "Time expired"}), 400
            q_list = json.loads(q_list_str)
            q_idx = q_list[q_num]
            q = QUIZ_QUESTIONS[q_idx]
            if answer == q["correct"]:
                c.execute("UPDATE users SET coins=coins+? WHERE id=?", (q["points"], user_id))
                c.execute("UPDATE quiz_data SET current_question=current_question+1 WHERE user_id=?", (user_id,))
                add_exp(user_id, q["points"] // 2)
                return jsonify({"correct": True, "points": q["points"]})
            else:
                c.execute("UPDATE quiz_data SET quiz_active=0 WHERE user_id=?", (user_id,))
                return jsonify({"correct": False, "correct_answer": q["correct"]})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/achievements/<int:user_id>', methods=['GET'])
def get_achievements(user_id):
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        done = [a[0] for a in c.execute("SELECT achievement_id FROM user_achievements WHERE user_id=?", (user_id,)).fetchall()]
        achievements = []
        for ach in ACHIEVEMENTS:
            achievements.append({"id": ach["id"], "name": ach["name"], "desc": ach["desc"], "reward": ach["reward"], "done": ach["id"] in done})
        return jsonify({"achievements": achievements})

@app.route('/api/referral/<int:user_id>', methods=['GET'])
def get_referral(user_id):
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        ref_count = c.execute("SELECT COUNT(*) FROM users WHERE referred_by=?", (user_id,)).fetchone()[0]
        return jsonify({"ref_link": f"https://appartdropservice250734382.onrender.com/api/register?ref={user_id}", "count": ref_count})

@app.route('/api/withdraw_request', methods=['POST'])
def withdraw_request():
    try:
        data = request.get_json()
        user_id = data.get('user_id')
        item_id = data.get('item_id')
        trade_link = data.get('trade_link')
        with db_pool.get_connection() as conn:
            c = conn.cursor()
            user = c.execute("SELECT username, total_deposit FROM users WHERE id=?", (user_id,)).fetchone()
            if not user or user[1] < 115:
                return jsonify({"error": "Minimum deposit 115 RUB required"}), 400
            item = c.execute("SELECT item_name, item_price FROM inventory WHERE id=? AND user_id=?", (item_id, user_id)).fetchone()
            if not item:
                return jsonify({"error": "Item not found"}), 404
            c.execute("DELETE FROM inventory WHERE id=? AND user_id=?", (item_id, user_id))
            c.execute("INSERT INTO withdraw_requests (user_id, username, item_name, item_price, trade_link, created_at) VALUES (?,?,?,?,?,?)",
                     (user_id, user[0], item[0], item[1], trade_link, datetime.now().isoformat()))
        return jsonify({"success": True})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# ============ PVP ЭНДПОИНТЫ ============
@app.route('/api/pvp_find', methods=['POST'])
def pvp_find():
    try:
        data = request.get_json()
        user_id = data.get('user_id')
        case_name = data.get('case_name')
        case_price = get_case_price(case_name)
        with db_pool.get_connection() as conn:
            c = conn.cursor()
            user_coins = c.execute("SELECT coins FROM users WHERE id=?", (user_id,)).fetchone()[0]
            if user_coins < case_price:
                return jsonify({"error": f"Need {case_price} coins"}), 400
        result = find_pvp_battle(user_id, case_name)
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/pvp_start', methods=['POST'])
def pvp_start():
    try:
        data = request.get_json()
        battle_id = data.get('battle_id')
        user_id = data.get('user_id')
        case_name = data.get('case_name')
        case_price = get_case_price(case_name)
        with db_pool.get_connection() as conn:
            c = conn.cursor()
            c.execute("UPDATE users SET coins=coins-? WHERE id=?", (case_price, user_id))
            item_name, item_price = open_case_by_name(case_name)
            c.execute("INSERT INTO inventory (user_id, item_name, item_price, opened_at) VALUES (?,?,?,?)",
                     (user_id, item_name, item_price, datetime.now().isoformat()))
            return jsonify({"skin": item_name, "price": item_price})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/pvp_result', methods=['POST'])
def pvp_result():
    try:
        data = request.get_json()
        battle_id = data.get('battle_id')
        winner_id = data.get('winner_id')
        skin1 = data.get('skin1')
        price1 = data.get('price1')
        skin2 = data.get('skin2')
        price2 = data.get('price2')
        user1_id = data.get('user1_id')
        user2_id = data.get('user2_id')
        set_pvp_result(battle_id, user1_id, user2_id, winner_id, skin1, price1, skin2, price2)
        with db_pool.get_connection() as conn:
            c = conn.cursor()
            if winner_id == user1_id:
                c.execute("INSERT INTO inventory (user_id, item_name, item_price) VALUES (?,?,?)", (user1_id, skin2, price2))
                c.execute("UPDATE users SET pvp_wins=pvp_wins+1 WHERE id=?", (user1_id,))
                c.execute("UPDATE users SET pvp_losses=pvp_losses+1 WHERE id=?", (user2_id,))
                add_exp(user1_id, 15)
                add_exp(user2_id, 5)
            else:
                c.execute("INSERT INTO inventory (user_id, item_name, item_price) VALUES (?,?,?)", (user2_id, skin1, price1))
                c.execute("UPDATE users SET pvp_wins=pvp_wins+1 WHERE id=?", (user2_id,))
                c.execute("UPDATE users SET pvp_losses=pvp_losses+1 WHERE id=?", (user1_id,))
                add_exp(user2_id, 15)
                add_exp(user1_id, 5)
        check_achievements(user1_id)
        check_achievements(user2_id)
        return jsonify({"success": True})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/pvp_status/<int:battle_id>', methods=['GET'])
def pvp_status(battle_id):
    result = get_pvp_result(battle_id)
    if result:
        return jsonify(result)
    return jsonify({"status": "waiting"})

# ============ АПГРЕЙД ЭНДПОИНТЫ ============
@app.route('/api/upgrade_skins', methods=['GET'])
def upgrade_skins():
    return jsonify({"skins": [{"name": s[0], "price": s[1]} for s in ALL_SKINS]})

@app.route('/api/upgrade_calculate', methods=['POST'])
def upgrade_calculate():
    try:
        data = request.get_json()
        source_price = data.get('source_price')
        target_price = data.get('target_price')
        risk_key = data.get('risk')
        risk_multiplier = UPGRADE_RISKS.get(risk_key, 1.0)
        chance = calculate_upgrade_chance(source_price, target_price, risk_multiplier)
        return jsonify({"chance": chance, "percent": int(chance * 100)})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/upgrade_perform', methods=['POST'])
def upgrade_perform():
    try:
        data = request.get_json()
        user_id = data.get('user_id')
        source_id = data.get('source_id')
        target_name = data.get('target_name')
        target_price = data.get('target_price')
        chance = data.get('chance', 0.5)
        success = random.random() < chance
        with db_pool.get_connection() as conn:
            c = conn.cursor()
            source = c.execute("SELECT item_name, item_price FROM inventory WHERE id=? AND user_id=?", (source_id, user_id)).fetchone()
            if not source:
                return jsonify({"error": "Source item not found"}), 404
            c.execute("DELETE FROM inventory WHERE id=? AND user_id=?", (source_id, user_id))
            if success:
                c.execute("INSERT INTO inventory (user_id, item_name, item_price, opened_at) VALUES (?,?,?,?)",
                         (user_id, target_name, target_price, datetime.now().isoformat()))
        if success:
            add_exp(user_id, 10)
            return jsonify({"success": True, "new_name": target_name, "new_price": target_price})
        else:
            return jsonify({"success": False, "lost_name": source[0]})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# ============ АДМИН ЭНДПОИНТЫ ============
@app.route('/api/admin/stats', methods=['GET'])
def admin_stats():
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        total_users = c.execute("SELECT COUNT(*) FROM users").fetchone()[0]
        total_coins = c.execute("SELECT SUM(coins) FROM users").fetchone()[0] or 0
        total_items = c.execute("SELECT COUNT(*) FROM inventory").fetchone()[0]
        total_deposit = c.execute("SELECT SUM(total_deposit) FROM users").fetchone()[0] or 0
        return jsonify({"total_users": total_users, "total_coins": total_coins, "total_items": total_items, "total_deposit": total_deposit})

@app.route('/api/admin/users', methods=['GET'])
def admin_users():
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        c.execute("SELECT id, username, coins, total_deposit, level, is_admin FROM users")
        users = c.fetchall()
        return jsonify({"users": [{"id": u[0], "username": u[1], "coins": u[2], "deposit": u[3], "level": u[4], "is_admin": u[5]} for u in users]})

@app.route('/api/admin/give_coins', methods=['POST'])
def admin_give_coins():
    try:
        data = request.get_json()
        user_id = data.get('user_id')
        amount = data.get('amount')
        with db_pool.get_connection() as conn:
            c = conn.cursor()
            c.execute("UPDATE users SET coins=coins+? WHERE id=?", (amount, user_id))
        return jsonify({"success": True})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/admin/give_item', methods=['POST'])
def admin_give_item():
    try:
        data = request.get_json()
        user_id = data.get('user_id')
        item_name = data.get('item_name')
        item_price = data.get('item_price')
        with db_pool.get_connection() as conn:
            c = conn.cursor()
            c.execute("INSERT INTO inventory (user_id, item_name, item_price, opened_at) VALUES (?,?,?,?)",
                     (user_id, item_name, item_price, datetime.now().isoformat()))
        return jsonify({"success": True})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/admin/withdraw_requests', methods=['GET'])
def admin_withdraw_requests():
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        c.execute("SELECT id, user_id, username, item_name, item_price, trade_link, created_at FROM withdraw_requests WHERE status='pending'")
        reqs = c.fetchall()
        return jsonify({"requests": [{"id": r[0], "user_id": r[1], "username": r[2], "item": r[3], "price": r[4], "trade_link": r[5], "created_at": r[6]} for r in reqs]})

@app.route('/api/admin/accept_withdraw', methods=['POST'])
def admin_accept_withdraw():
    try:
        data = request.get_json()
        request_id = data.get('request_id')
        with db_pool.get_connection() as conn:
            c = conn.cursor()
            c.execute("UPDATE withdraw_requests SET status='completed' WHERE id=?", (request_id,))
        return jsonify({"success": True})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/admin/broadcast', methods=['POST'])
def admin_broadcast():
    try:
        data = request.get_json()
        message = data.get('message')
        with db_pool.get_connection() as conn:
            c = conn.cursor()
            users = c.execute("SELECT id FROM users").fetchall()
        return jsonify({"success": True, "count": len(users)})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    init_db()
    app.run(host='0.0.0.0', port=10000, debug=False, threaded=True)
