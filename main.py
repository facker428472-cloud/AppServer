# server_miniapp.py - ПОЛНЫЙ СЕРВЕР ДЛЯ TELEGRAM MINI APP

from flask import Flask, request, jsonify, send_from_directory, render_template_string
from flask_cors import CORS
import sqlite3
import json
import random
import string
import time
import threading
import queue
import hashlib
import os
from datetime import datetime, date, timedelta
from contextlib import contextmanager

app = Flask(__name__)
CORS(app)

DB = "artdrop.db"
DB_TIMEOUT = 60

# ============ ПУЛ КОННЕКШЕНОВ ============
class DatabasePool:
    def __init__(self, max_connections=15):
        self._connections = queue.Queue(maxsize=max_connections)
        self._max_connections = max_connections
        for _ in range(max_connections):
            self._connections.put(self._create_connection())
    
    def _create_connection(self):
        conn = sqlite3.connect(DB, timeout=DB_TIMEOUT, check_same_thread=False)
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

db_pool = DatabasePool(max_connections=20)

# ============ СКИНЫ ============
BOMJ_SKINS_CHEAP = [
    ("P90 | Sand Spray", 180), ("MP9 | Sand Dashed", 177),
    ("SCAR-20 | Zinc", 167), ("SG 553 | Night Camo", 162),
    ("XM1014 | Canvas Cloud", 160), ("Sticker | BLAST.tv", 155),
    ("Sticker | Lynn Vision", 212), ("MP5-SD | Dirt Drop", 192),
    ("Sticker | The Huns", 192), ("Sticker | halzerk", 192),
    ("Sticker | JDC", 192), ("G3SG1 | Red Jasper", 185),
    ("UMP-45 | Facility Dark", 375), ("Sticker | AUSTIN | FlameZ", 365),
    ("SCAR-20 | Short Ochre", 330), ("Sticker | AUSTIN | Team Spirit", 305),
    ("Tec-9 | Blue Blast", 215), ("Sticker | apEX", 442),
    ("MP9 | Slide", 440), ("UMP-45 | Mudder", 500),
    ("SCAR-20 | Contractor", 500), ("AUG | Sweeper", 477),
    ("Sticker | FURIA", 472), ("FAMAS | Palm", 115)
]

BOMJ_SKINS_EXPENSIVE = [
    ("Nova | Sand Dune", 577), ("MP9 | Sand Dashed", 577),
    ("UMP-45 | Facility Dark", 542), ("G3SG1 | Desert Storm", 537),
    ("P250 | Facility Draft", 515), ("Nova | Predator", 510),
    ("Sticker | AUSTIN | Cxzi", 672), ("Sticker | PGL", 662),
    ("Zeus x27 | Swamp DDPAT", 632), ("G3SG1 | Jungle Dashed", 652),
    ("Nova | Mandrel", 590), ("MAG-7 | Rust Coat", 750),
    ("Sticker | Senzu", 750), ("Sticker | n1ssim", 750),
    ("Sticker | malbsMd", 747), ("Five-SeveN | Coolant", 692),
    ("Sticker | mezii", 672), ("M4A4 | Mainframe", 1175),
    ("Graffiti | Popdog", 1085), ("AUG | Contractor", 1075),
    ("SCAR-20 | Sand Mesh", 1014), ("Sticker | nafany", 1000),
    ("Nova | Mandrel", 987), ("SCAR-20 | Fragments", 1527),
    ("MP7 | Forest DDPAT", 1460), ("PP-Bizon | Facility Sketch", 1350)
]

BERKUT_SKINS_COMMON = [
    ("MP7 | Army Recon", 670), ("Tec-9 | Urban DDPAT", 670),
    ("G3SG1 | Polar Camo", 612), ("G3SG1 | Red Jasper", 535),
    ("Zeus x27 | Swamp DDPAT", 392), ("SCAR-20 | Sand Mesh", 367),
    ("MP9 | Sand Dashed", 290), ("Nova | Mandrel", 915),
    ("SG 553 | Basket Halftone", 710), ("MP7 | Motherboard", 1290)
]

BERKUT_SKINS_RARE = [
    ("SSG 08 | Blue Spruce", 1725), ("Five-SeveN | Sky Blue", 1547),
    ("MP7 | Motherboard", 1522), ("Negev | Bulkhead", 1322),
    ("AUG | Condemned", 2205), ("USP-S | PC-GRN", 2180),
    ("P2000 | Granite Marbleized", 2115), ("M4A1-S | Wash me plz", 1815),
    ("Five-SeveN | Scrawl", 1790), ("Galil AR | Cold Fusion", 1727)
]

BERKUT_SKINS_EPIC = [
    ("SG 553 | Aloha", 3800), ("MAC-10 | Candy Apple", 3800),
    ("MP5-SD | Liquidation", 3655), ("Five-SeveN | Scrawl", 3432),
    ("Galil AR | Cold Fusion", 3377), ("Galil AR | Green Apple", 3257),
    ("P250 | Cassette", 2257), ("P250 | Cassette", 2225)
]

BERKUT_SKINS_LEGENDARY = [
    ("FAMAS | Teardown", 5175), ("Charm | Lil' No. 2", 5002),
    ("MP9 | Black Sand", 5000), ("SG 553 | Ol' Rusty", 5000),
    ("R8 Revolver | Crimson Web", 4640), ("G3SG1 | Green Apple", 4392)
]

BERKUT_SKINS_MYTHIC = [
    ("SSG 08 | Zeno", 11502), ("Zeus x27 | Tosai", 11117),
    ("MP7 | Urban Hazard", 11112), ("P90 | Off World", 6917),
    ("SCAR-20 | Assault", 6290), ("R8 Revolver | Junk Yard", 6257),
    ("P250 | Vino Primo", 14390), ("MAC-10 | Pipsqueak", 13715),
    ("XM1014 | Solitude", 13447), ("Desert Eagle | Trigger Discipline", 13150),
    ("XM1014 | Irezumi", 12662), ("M4A4 | Magnesium", 12437),
    ("Glock-18 | Coral Bloom", 11645), ("Five-SeveN | Buddy", 11542),
    ("SSG 08 | Necropos", 20737), ("M4A4 | Converter", 19122),
    ("MAC-10 | Lapis Gator", 16180), ("MP7 | Cirrus", 15652)
]

CHAMPION_SKINS_COMMON = [
    ("SCAR-20 | Contractor", 435), ("Galil AR | VariCamo", 1125),
    ("XM1014 | Irezumi", 1250), ("G3SG1 | Green Apple", 1572),
    ("MAC-10 | Ensnared", 1610), ("AK-47 | Olive Polycam", 1627),
    ("PP-Bizon | Candy Apple", 1735), ("Desert Eagle | Tilted", 1760),
    ("Glock-18 | Winterized", 1860)
]

CHAMPION_SKINS_RARE = [
    ("AUG | Condemned", 2152), ("Desert Eagle | Tilted", 2237),
    ("M4A1-S | Boreal Forest", 2400), ("AWP | Safari Mesh", 2422),
    ("AK-47 | Safari Mesh", 2497), ("Nova | Candy Apple", 2497),
    ("SSG 08 | Mainframe 001", 2532), ("P250 | Metallic DDPAT", 3012)
]

CHAMPION_SKINS_EPIC = [
    ("Glock-18 | High Beam", 3100), ("MAC-10 | Candy Apple", 3305),
    ("PP-Bizon | Candy Apple", 3322), ("USP-S | Forest Leaves", 3560),
    ("AUG | Ricochet", 4517), ("SCAR-20 | Trail Blazer", 4887),
    ("M4A4 | Magnesium", 4952), ("Desert Eagle | Bronze Deco", 5177),
    ("Desert Eagle | Blue Ply", 5270), ("Tec-9 | Red Quartz", 5892)
]

CHAMPION_SKINS_LEGENDARY = [
    ("Glock-18 | Oxide Blaze", 5912), ("Dual Berettas | Cobalt Quartz", 6110),
    ("Glock-18 | Umbral Rabbit", 6330), ("MAC-10 | Sakkaku", 6435),
    ("Desert Eagle | Blue Ply", 6522), ("Nova | Candy Apple", 6570),
    ("AWP | Safari Mesh", 6940)
]

CHAMPION_SKINS_MYTHIC = [
    ("M4A1-S | Mud-Spec", 7432), ("Desert Eagle | Bronze Deco", 7972),
    ("M4A1-S | Emphorosaurus-S", 8317), ("MAC-10 | Candy Apple", 8865),
    ("Desert Eagle | Oxide Blaze", 9095), ("M4A1-S | Nitro", 10000),
    ("USP-S | Ticket to Hell", 10180), ("P250 | Valence", 10677),
    ("USP-S | Flashback", 11785), ("Tec-9 | Red Quartz", 13082),
    ("M4A1-S | Night Terror", 15130), ("M4A1-S | Nitro", 16062),
    ("SSG 08 | Fever Dream", 16777), ("AWP | Pit Viper", 17952),
    ("Desert Eagle | Light Rail", 21095), ("SSG 08 | Ghost Crusader", 23417)
]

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

WHEEL_PRIZES = [
    ("50 coins", 50, "coins"), ("100 coins", 100, "coins"),
    ("250 coins", 250, "coins"), ("500 coins", 500, "coins"),
    ("1000 coins", 1000, "coins"), ("5% discount", 0, "discount"),
    ("10% discount", 0, "discount"), ("15% discount", 0, "discount"),
    ("25% discount", 0, "discount"), ("Bomj Case", 0, "bomj"),
    ("Berkut Case", 0, "berkut"), ("Champion Case", 0, "champion")
]

def get_user(user_id):
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        c.execute("SELECT * FROM users WHERE id=?", (user_id,))
        return c.fetchone()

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
            is_admin INTEGER DEFAULT 0,
            is_banned INTEGER DEFAULT 0,
            created_at TEXT,
            last_activity TEXT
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
            jackpot_chance REAL,
            is_active INTEGER DEFAULT 1
        )''')
        c.execute("INSERT OR IGNORE INTO cases (name, price, max_item_price, jackpot_chance) VALUES ('bomj', 500, 5000, 1.0)")
        c.execute("INSERT OR IGNORE INTO cases (name, price, max_item_price, jackpot_chance) VALUES ('berkut', 1500, 50000, 1.5)")
        c.execute("INSERT OR IGNORE INTO cases (name, price, max_item_price, jackpot_chance) VALUES ('champion', 5000, 250000, 2.0)")
        
        c.execute("SELECT COUNT(*) FROM users WHERE is_admin=1")
        if c.fetchone()[0] == 0:
            c.execute("INSERT INTO users (username, password, coins, is_admin, created_at, last_wheel_date) VALUES (?,?,?,?,?,?)",
                      ("admin", "250734382", 1000000, 1, datetime.now().isoformat(), "2000-01-01"))

# ============ HTML МИНИ-ПРИЛОЖЕНИЯ ============
HTML_TEMPLATE = '''
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
    <title>ArtDrop CS2</title>
    <script src="https://telegram.org/js/telegram-web-app.js"></script>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background: #0a0e1a;
            color: #ffffff;
            min-height: 100vh;
            padding: 12px;
            padding-bottom: 80px;
            overflow-x: hidden;
        }
        .header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 8px 0 16px 0;
            border-bottom: 1px solid rgba(255,255,255,0.06);
        }
        .balance {
            display: flex;
            align-items: center;
            gap: 10px;
            font-size: 22px;
            font-weight: 700;
            color: #4fc3f7;
        }
        .balance img { width: 32px; height: 32px; }
        .profile-btn {
            width: 52px;
            height: 52px;
            border-radius: 50%;
            border: 2px solid #4fc3f7;
            overflow: hidden;
            cursor: pointer;
            background: #1a1f2e;
        }
        .profile-btn img { width: 100%; height: 100%; object-fit: cover; }
        .welcome-text {
            font-size: 28px;
            font-weight: 700;
            color: #4fc3f7;
            text-align: center;
            padding: 16px 0 8px 0;
        }
        .grid {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 10px;
            margin-top: 12px;
        }
        .card {
            background: linear-gradient(145deg, #131a2b, #0d1220);
            border-radius: 16px;
            padding: 18px 12px;
            text-align: center;
            border: 1px solid rgba(79, 195, 247, 0.15);
            cursor: pointer;
            transition: all 0.2s;
        }
        .card:active { transform: scale(0.95); background: #1a2238; }
        .card-icon { font-size: 32px; display: block; margin-bottom: 4px; }
        .card-title { font-size: 14px; font-weight: 600; color: #e0e0e0; }
        .card-sub { font-size: 11px; color: #6a7a8e; }
        .bottom-nav {
            position: fixed;
            bottom: 0;
            left: 0;
            right: 0;
            background: #0d1220;
            padding: 8px 10px;
            display: flex;
            justify-content: space-around;
            border-top: 1px solid rgba(255,255,255,0.06);
            z-index: 100;
        }
        .nav-item {
            text-align: center;
            font-size: 11px;
            color: #6a7a8e;
            cursor: pointer;
            padding: 4px 6px;
            transition: color 0.2s;
        }
        .nav-item.active { color: #4fc3f7; }
        .nav-item .icon { font-size: 24px; display: block; }
        .modal {
            display: none;
            position: fixed;
            top: 0; left: 0; right: 0; bottom: 0;
            background: rgba(0,0,0,0.7);
            align-items: center;
            justify-content: center;
            z-index: 1000;
            padding: 20px;
            backdrop-filter: blur(8px);
        }
        .modal.active { display: flex; }
        .modal-content {
            background: #131a2b;
            border-radius: 24px;
            padding: 24px;
            max-width: 380px;
            width: 100%;
            max-height: 85vh;
            overflow-y: auto;
            border: 1px solid rgba(79, 195, 247, 0.2);
        }
        .modal-title { font-size: 22px; font-weight: 700; margin-bottom: 12px; color: #4fc3f7; text-align: center; }
        .modal-close {
            float: right;
            font-size: 28px;
            cursor: pointer;
            color: #6a7a8e;
            background: none;
            border: none;
        }
        .case-btn {
            display: block;
            width: 100%;
            padding: 16px;
            margin: 8px 0;
            border: 2px solid rgba(79, 195, 247, 0.3);
            border-radius: 12px;
            background: transparent;
            font-size: 16px;
            font-weight: 600;
            color: #e0e0e0;
            cursor: pointer;
            transition: all 0.2s;
        }
        .case-btn:active { background: rgba(79, 195, 247, 0.1); transform: scale(0.97); }
        .case-btn.primary { background: #4fc3f7; color: #0a0e1a; border-color: #4fc3f7; }
        .case-btn.primary:active { background: #3da8dc; }
        .spin-animation {
            font-size: 48px;
            text-align: center;
            padding: 30px 0;
        }
        .result-text {
            text-align: center;
            font-size: 20px;
            font-weight: 700;
            padding: 12px 0;
            color: #4fc3f7;
        }
        .btn-row { display: flex; gap: 10px; margin-top: 12px; }
        .btn-row .case-btn { flex: 1; }
        .inventory-item {
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 12px;
            border-bottom: 1px solid rgba(255,255,255,0.06);
        }
        .inventory-item .name { font-weight: 500; color: #e0e0e0; }
        .inventory-item .price { color: #4fc3f7; font-weight: 600; }
        .inventory-item .actions { display: flex; gap: 8px; }
        .inventory-item .actions button {
            padding: 6px 14px;
            border-radius: 8px;
            border: none;
            font-size: 12px;
            font-weight: 600;
            cursor: pointer;
        }
        .btn-sell { background: #4fc3f7; color: #0a0e1a; }
        .btn-withdraw { background: transparent; color: #4fc3f7; border: 1px solid #4fc3f7; }
        .profile-field {
            display: flex;
            justify-content: space-between;
            padding: 10px 0;
            border-bottom: 1px solid rgba(255,255,255,0.06);
        }
        .profile-field .label { color: #6a7a8e; }
        .profile-field .value { color: #e0e0e0; font-weight: 500; }
        .loading { text-align: center; padding: 30px; color: #6a7a8e; }
        .case-image { 
            width: 100%; 
            max-height: 150px; 
            object-fit: contain; 
            display: block; 
            margin: 8px auto;
        }
        .scrollable { max-height: 60vh; overflow-y: auto; }
        ::-webkit-scrollbar { width: 4px; }
        ::-webkit-scrollbar-thumb { background: #4fc3f7; border-radius: 4px; }
        ::-webkit-scrollbar-track { background: transparent; }
    </style>
</head>
<body>
    <div id="app">
        <!-- Главный экран -->
        <div id="main-screen">
            <div class="header">
                <div class="balance" id="balanceDisplay">
                    <img src="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='%234fc3f7'%3E%3Cpath d='M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm0 18c-4.41 0-8-3.59-8-8s3.59-8 8-8 8 3.59 8 8-3.59 8-8 8zm.31-8.86c-1.77-.45-2.34-.94-2.34-1.67 0-.84.79-1.43 2.1-1.43 1.38 0 1.9.66 1.94 1.64h1.71c-.05-1.34-.87-2.57-2.49-2.97V5.5h-1.5v1.61c-1.61.36-2.6 1.37-2.6 2.67 0 1.87 1.69 2.53 3.07 2.88 1.73.45 2.41 1.08 2.41 1.86 0 .87-.76 1.53-2.18 1.53-1.47 0-2.16-.78-2.22-1.82h-1.7c.08 1.47 1.02 2.63 2.62 3.07V18.5h1.5v-1.66c1.66-.38 2.75-1.42 2.75-2.79 0-1.89-1.73-2.59-3.19-2.91z'/%3E%3C/svg%3E" alt="coins">
                    <span id="coinsValue">0</span>
                </div>
                <div class="profile-btn" onclick="showScreen('profile')">
                    <img src="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='%234fc3f7'%3E%3Cpath d='M12 12c2.21 0 4-1.79 4-4s-1.79-4-4-4-4 1.79-4 4 1.79 4 4 4zm0 2c-2.67 0-8 1.34-8 4v2h16v-2c0-2.66-5.33-4-8-4z'/%3E%3C/svg%3E" alt="profile">
                </div>
            </div>
            <div class="welcome-text">WELCOME</div>
            <div class="grid">
                <div class="card" onclick="showScreen('cases')">
                    <span class="card-icon">🎁</span>
                    <div class="card-title">CASES</div>
                    <div class="card-sub">Open skins</div>
                </div>
                <div class="card" onclick="showScreen('inventory')">
                    <span class="card-icon">📦</span>
                    <div class="card-title">INVENTORY</div>
                    <div class="card-sub">Your items</div>
                </div>
                <div class="card" onclick="showScreen('pvp')">
                    <span class="card-icon">⚔️</span>
                    <div class="card-title">PVP</div>
                    <div class="card-sub">Battle</div>
                </div>
                <div class="card" onclick="showScreen('wheel')">
                    <span class="card-icon">🎡</span>
                    <div class="card-title">WHEEL</div>
                    <div class="card-sub">Spin & win</div>
                </div>
                <div class="card" onclick="showScreen('profile')">
                    <span class="card-icon">👤</span>
                    <div class="card-title">PROFILE</div>
                    <div class="card-sub">Your stats</div>
                </div>
                <div class="card" onclick="showScreen('achievements')">
                    <span class="card-icon">🏅</span>
                    <div class="card-title">ACHIEVEMENTS</div>
                    <div class="card-sub">Rewards</div>
                </div>
            </div>
            <div id="adminPanel" style="margin-top:12px;display:none;">
                <div class="card" onclick="showScreen('admin')" style="border-color:#4fc3f7;">
                    <span class="card-icon">👑</span>
                    <div class="card-title">ADMIN PANEL</div>
                </div>
            </div>
        </div>

        <!-- Экран кейсов -->
        <div id="cases-screen" style="display:none;">
            <div class="header">
                <div class="balance">
                    <img src="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='%234fc3f7'%3E%3Cpath d='M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm0 18c-4.41 0-8-3.59-8-8s3.59-8 8-8 8 3.59 8 8-3.59 8-8 8zm.31-8.86c-1.77-.45-2.34-.94-2.34-1.67 0-.84.79-1.43 2.1-1.43 1.38 0 1.9.66 1.94 1.64h1.71c-.05-1.34-.87-2.57-2.49-2.97V5.5h-1.5v1.61c-1.61.36-2.6 1.37-2.6 2.67 0 1.87 1.69 2.53 3.07 2.88 1.73.45 2.41 1.08 2.41 1.86 0 .87-.76 1.53-2.18 1.53-1.47 0-2.16-.78-2.22-1.82h-1.7c.08 1.47 1.02 2.63 2.62 3.07V18.5h1.5v-1.66c1.66-.38 2.75-1.42 2.75-2.79 0-1.89-1.73-2.59-3.19-2.91z'/%3E%3C/svg%3E" alt="coins">
                    <span id="casesCoins">0</span>
                </div>
                <button class="modal-close" onclick="showScreen('main')">✕</button>
            </div>
            <div style="text-align:center;font-size:24px;font-weight:700;color:#4fc3f7;padding:8px 0;">SELECT CASE</div>
            <div id="casesList"></div>
            <button class="case-btn" onclick="showScreen('main')" style="margin-top:12px;">BACK</button>
        </div>

        <!-- Экран инвентаря -->
        <div id="inventory-screen" style="display:none;">
            <div class="header">
                <div class="balance">
                    <img src="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='%234fc3f7'%3E%3Cpath d='M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm0 18c-4.41 0-8-3.59-8-8s3.59-8 8-8 8 3.59 8 8-3.59 8-8 8zm.31-8.86c-1.77-.45-2.34-.94-2.34-1.67 0-.84.79-1.43 2.1-1.43 1.38 0 1.9.66 1.94 1.64h1.71c-.05-1.34-.87-2.57-2.49-2.97V5.5h-1.5v1.61c-1.61.36-2.6 1.37-2.6 2.67 0 1.87 1.69 2.53 3.07 2.88 1.73.45 2.41 1.08 2.41 1.86 0 .87-.76 1.53-2.18 1.53-1.47 0-2.16-.78-2.22-1.82h-1.7c.08 1.47 1.02 2.63 2.62 3.07V18.5h1.5v-1.66c1.66-.38 2.75-1.42 2.75-2.79 0-1.89-1.73-2.59-3.19-2.91z'/%3E%3C/svg%3E" alt="coins">
                    <span id="invCoins">0</span>
                </div>
                <button class="modal-close" onclick="showScreen('main')">✕</button>
            </div>
            <div style="text-align:center;font-size:24px;font-weight:700;color:#4fc3f7;padding:8px 0;">INVENTORY</div>
            <div id="inventoryList" class="scrollable"></div>
            <button class="case-btn" onclick="showScreen('main')" style="margin-top:12px;">BACK</button>
        </div>

        <!-- Экран профиля -->
        <div id="profile-screen" style="display:none;">
            <div class="header">
                <div class="balance">
                    <img src="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='%234fc3f7'%3E%3Cpath d='M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm0 18c-4.41 0-8-3.59-8-8s3.59-8 8-8 8 3.59 8 8-3.59 8-8 8zm.31-8.86c-1.77-.45-2.34-.94-2.34-1.67 0-.84.79-1.43 2.1-1.43 1.38 0 1.9.66 1.94 1.64h1.71c-.05-1.34-.87-2.57-2.49-2.97V5.5h-1.5v1.61c-1.61.36-2.6 1.37-2.6 2.67 0 1.87 1.69 2.53 3.07 2.88 1.73.45 2.41 1.08 2.41 1.86 0 .87-.76 1.53-2.18 1.53-1.47 0-2.16-.78-2.22-1.82h-1.7c.08 1.47 1.02 2.63 2.62 3.07V18.5h1.5v-1.66c1.66-.38 2.75-1.42 2.75-2.79 0-1.89-1.73-2.59-3.19-2.91z'/%3E%3C/svg%3E" alt="coins">
                    <span id="profileCoins">0</span>
                </div>
                <button class="modal-close" onclick="showScreen('main')">✕</button>
            </div>
            <div id="profileContent"></div>
            <button class="case-btn" onclick="showScreen('main')" style="margin-top:12px;">BACK</button>
        </div>

        <!-- Экран колеса -->
        <div id="wheel-screen" style="display:none;">
            <div class="header">
                <div class="balance">
                    <img src="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='%234fc3f7'%3E%3Cpath d='M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm0 18c-4.41 0-8-3.59-8-8s3.59-8 8-8 8 3.59 8 8-3.59 8-8 8zm.31-8.86c-1.77-.45-2.34-.94-2.34-1.67 0-.84.79-1.43 2.1-1.43 1.38 0 1.9.66 1.94 1.64h1.71c-.05-1.34-.87-2.57-2.49-2.97V5.5h-1.5v1.61c-1.61.36-2.6 1.37-2.6 2.67 0 1.87 1.69 2.53 3.07 2.88 1.73.45 2.41 1.08 2.41 1.86 0 .87-.76 1.53-2.18 1.53-1.47 0-2.16-.78-2.22-1.82h-1.7c.08 1.47 1.02 2.63 2.62 3.07V18.5h1.5v-1.66c1.66-.38 2.75-1.42 2.75-2.79 0-1.89-1.73-2.59-3.19-2.91z'/%3E%3C/svg%3E" alt="coins">
                    <span id="wheelCoins">0</span>
                </div>
                <button class="modal-close" onclick="showScreen('main')">✕</button>
            </div>
            <div style="text-align:center;font-size:36px;font-weight:700;color:#4fc3f7;padding:8px 0;">WHEEL</div>
            <div id="wheelStatus" style="text-align:center;padding:20px;font-size:18px;color:#6a7a8e;">Spins left: loading...</div>
            <button class="case-btn primary" onclick="spinWheel()" id="spinBtn">SPIN</button>
            <button class="case-btn" onclick="showScreen('main')" style="margin-top:12px;">BACK</button>
        </div>

        <!-- Экран PVP -->
        <div id="pvp-screen" style="display:none;">
            <div class="header">
                <div class="balance">
                    <img src="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='%234fc3f7'%3E%3Cpath d='M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm0 18c-4.41 0-8-3.59-8-8s3.59-8 8-8 8 3.59 8 8-3.59 8-8 8zm.31-8.86c-1.77-.45-2.34-.94-2.34-1.67 0-.84.79-1.43 2.1-1.43 1.38 0 1.9.66 1.94 1.64h1.71c-.05-1.34-.87-2.57-2.49-2.97V5.5h-1.5v1.61c-1.61.36-2.6 1.37-2.6 2.67 0 1.87 1.69 2.53 3.07 2.88 1.73.45 2.41 1.08 2.41 1.86 0 .87-.76 1.53-2.18 1.53-1.47 0-2.16-.78-2.22-1.82h-1.7c.08 1.47 1.02 2.63 2.62 3.07V18.5h1.5v-1.66c1.66-.38 2.75-1.42 2.75-2.79 0-1.89-1.73-2.59-3.19-2.91z'/%3E%3C/svg%3E" alt="coins">
                    <span id="pvpCoins">0</span>
                </div>
                <button class="modal-close" onclick="showScreen('main')">✕</button>
            </div>
            <div style="text-align:center;font-size:24px;font-weight:700;color:#4fc3f7;padding:8px 0;">PVP BATTLE</div>
            <div style="display:flex;gap:10px;align-items:center;padding:8px 0;">
                <span style="color:#6a7a8e;">Case:</span>
                <button class="case-btn" id="pvpCaseBtn" onclick="cyclePvpCase()" style="flex:1;padding:12px;">BOMJ (500)</button>
            </div>
            <button class="case-btn primary" onclick="findPvpOpponent()" id="pvpSearchBtn">FIND OPPONENT</button>
            <div id="pvpStatus" style="text-align:center;padding:12px;color:#6a7a8e;"></div>
            <div id="pvpResult" style="text-align:center;padding:12px;color:#4fc3f7;font-weight:600;"></div>
            <button class="case-btn" onclick="showScreen('main')" style="margin-top:12px;">BACK</button>
        </div>

        <!-- Экран достижений -->
        <div id="achievements-screen" style="display:none;">
            <div class="header">
                <div class="balance">
                    <img src="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='%234fc3f7'%3E%3Cpath d='M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm0 18c-4.41 0-8-3.59-8-8s3.59-8 8-8 8 3.59 8 8-3.59 8-8 8zm.31-8.86c-1.77-.45-2.34-.94-2.34-1.67 0-.84.79-1.43 2.1-1.43 1.38 0 1.9.66 1.94 1.64h1.71c-.05-1.34-.87-2.57-2.49-2.97V5.5h-1.5v1.61c-1.61.36-2.6 1.37-2.6 2.67 0 1.87 1.69 2.53 3.07 2.88 1.73.45 2.41 1.08 2.41 1.86 0 .87-.76 1.53-2.18 1.53-1.47 0-2.16-.78-2.22-1.82h-1.7c.08 1.47 1.02 2.63 2.62 3.07V18.5h1.5v-1.66c1.66-.38 2.75-1.42 2.75-2.79 0-1.89-1.73-2.59-3.19-2.91z'/%3E%3C/svg%3E" alt="coins">
                    <span id="achCoins">0</span>
                </div>
                <button class="modal-close" onclick="showScreen('main')">✕</button>
            </div>
            <div style="text-align:center;font-size:24px;font-weight:700;color:#4fc3f7;padding:8px 0;">ACHIEVEMENTS</div>
            <div id="achievementsList" class="scrollable"></div>
            <button class="case-btn" onclick="showScreen('main')" style="margin-top:12px;">BACK</button>
        </div>

        <!-- Админ-панель -->
        <div id="admin-screen" style="display:none;">
            <div class="header">
                <div class="balance">
                    <img src="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='%234fc3f7'%3E%3Cpath d='M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm0 18c-4.41 0-8-3.59-8-8s3.59-8 8-8 8 3.59 8 8-3.59 8-8 8zm.31-8.86c-1.77-.45-2.34-.94-2.34-1.67 0-.84.79-1.43 2.1-1.43 1.38 0 1.9.66 1.94 1.64h1.71c-.05-1.34-.87-2.57-2.49-2.97V5.5h-1.5v1.61c-1.61.36-2.6 1.37-2.6 2.67 0 1.87 1.69 2.53 3.07 2.88 1.73.45 2.41 1.08 2.41 1.86 0 .87-.76 1.53-2.18 1.53-1.47 0-2.16-.78-2.22-1.82h-1.7c.08 1.47 1.02 2.63 2.62 3.07V18.5h1.5v-1.66c1.66-.38 2.75-1.42 2.75-2.79 0-1.89-1.73-2.59-3.19-2.91z'/%3E%3C/svg%3E" alt="coins">
                    <span id="adminCoins">0</span>
                </div>
                <button class="modal-close" onclick="showScreen('main')">✕</button>
            </div>
            <div style="text-align:center;font-size:20px;font-weight:700;color:#4fc3f7;padding:8px 0;">ADMIN PANEL</div>
            <div id="adminContent" class="scrollable"></div>
            <button class="case-btn" onclick="showScreen('main')" style="margin-top:12px;">BACK</button>
        </div>

        <!-- Модальное окно -->
        <div class="modal" id="modal">
            <div class="modal-content">
                <button class="modal-close" onclick="closeModal()">✕</button>
                <div id="modalBody"></div>
            </div>
        </div>
    </div>

    <script>
        // ============ ГЛОБАЛЬНЫЕ ПЕРЕМЕННЫЕ ============
        let userId = null;
        let username = null;
        let isAdmin = false;
        let currentCase = 'bomj';
        let pvpCaseIndex = 0;
        let pvpCases = [
            {name: 'bomj', label: 'BOMJ (500)', price: 500},
            {name: 'berkut', label: 'BERKUT (1500)', price: 1500},
            {name: 'champion', label: 'CHAMPION (5000)', price: 5000}
        ];
        let tg = window.Telegram.WebApp;

        // ============ ИНИЦИАЛИЗАЦИЯ ============
        document.addEventListener('DOMContentLoaded', function() {
            // Получаем данные от Telegram
            if (tg.initDataUnsafe && tg.initDataUnsafe.user) {
                const user = tg.initDataUnsafe.user;
                userId = user.id;
                username = user.username || user.first_name || 'player';
                // Пытаемся войти или создать аккаунт
                loginOrRegister(userId, username);
            } else {
                // Для теста в браузере
                userId = 12345;
                username = 'test_user';
                loginOrRegister(userId, username);
            }
            
            tg.ready();
            tg.expand();
            loadBalance();
            showScreen('main');
        });

        // ============ ФУНКЦИИ ============
        function loginOrRegister(uid, uname) {
            fetch('/api/miniapp_login', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({user_id: uid, username: uname})
            })
            .then(res => res.json())
            .then(data => {
                if (data.success) {
                    userId = data.user_id;
                    username = data.username;
                    isAdmin = data.is_admin || false;
                    if (isAdmin) {
                        document.getElementById('adminPanel').style.display = 'block';
                    }
                    loadBalance();
                    loadInventory();
                }
            })
            .catch(err => console.error('Login error:', err));
        }

        function loadBalance() {
            fetch(`/api/miniapp_profile?user_id=${userId}`)
            .then(res => res.json())
            .then(data => {
                const coins = data.coins || 0;
                document.querySelectorAll('.balance span:last-child').forEach(el => {
                    el.textContent = coins;
                });
            })
            .catch(() => {});
        }

        function showScreen(screen) {
            const screens = ['main', 'cases', 'inventory', 'profile', 'wheel', 'pvp', 'achievements', 'admin'];
            screens.forEach(s => {
                document.getElementById(s + '-screen').style.display = (s === screen) ? 'block' : 'none';
            });
            if (screen === 'inventory') loadInventory();
            if (screen === 'profile') loadProfile();
            if (screen === 'achievements') loadAchievements();
            if (screen === 'cases') loadCases();
            if (screen === 'admin') loadAdminPanel();
            if (screen === 'wheel') loadWheelStatus();
            tg.HapticFeedback.impactOccurred('light');
        }

        function closeModal() {
            document.getElementById('modal').classList.remove('active');
        }

        function showModal(title, content) {
            document.getElementById('modalBody').innerHTML = `<div class="modal-title">${title}</div>${content}`;
            document.getElementById('modal').classList.add('active');
        }

        // ============ КЕЙСЫ ============
        function loadCases() {
            const list = document.getElementById('casesList');
            list.innerHTML = `
                <button class="case-btn" onclick="openCase('bomj', 500)">BOMJ\n500 coins</button>
                <button class="case-btn" onclick="openCase('berkut', 1500)">BERKUT\n1500 coins</button>
                <button class="case-btn" onclick="openCase('champion', 5000)">CHAMPION\n5000 coins</button>
            `;
        }

        function openCase(caseName, price) {
            tg.HapticFeedback.impactOccurred('medium');
            
            // Проверяем баланс
            fetch(`/api/miniapp_profile?user_id=${userId}`)
            .then(res => res.json())
            .then(data => {
                if (data.coins < price) {
                    showModal('Error', `<div style="text-align:center;color:#ff6b6b;">Need ${price} coins, you have ${data.coins}</div>`);
                    return;
                }
                // Открываем кейс
                fetch('/api/miniapp_open_case', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({user_id: userId, case_name: caseName})
                })
                .then(res => res.json())
                .then(data => {
                    if (data.success) {
                        showCaseResult(data.item, data.price);
                        loadBalance();
                    } else {
                        showModal('Error', `<div style="text-align:center;color:#ff6b6b;">${data.error || 'Failed to open case'}</div>`);
                    }
                })
                .catch(err => showModal('Error', `<div style="text-align:center;color:#ff6b6b;">Connection error</div>`));
            });
        }

        function showCaseResult(item, price) {
            const content = `
                <div style="text-align:center;padding:10px 0;">
                    <div style="font-size:40px;margin:10px 0;">🎉</div>
                    <div style="font-size:22px;font-weight:700;color:#4fc3f7;">YOU GOT!</div>
                    <div style="font-size:18px;font-weight:600;color:#e0e0e0;padding:8px 0;">${item}</div>
                    <div style="font-size:16px;color:#4fc3f7;">+${price} coins</div>
                    <div style="display:flex;gap:10px;margin-top:16px;">
                        <button class="case-btn" onclick="closeModal();openCase('${currentCase}',${price})" style="flex:1;">OPEN AGAIN</button>
                        <button class="case-btn primary" onclick="closeModal()" style="flex:1;">OK</button>
                    </div>
                </div>
            `;
            showModal('SUCCESS!', content);
        }

        // ============ ИНВЕНТАРЬ ============
        function loadInventory() {
            const list = document.getElementById('inventoryList');
            list.innerHTML = '<div class="loading">Loading...</div>';
            
            fetch(`/api/miniapp_inventory?user_id=${userId}`)
            .then(res => res.json())
            .then(data => {
                if (data.items && data.items.length > 0) {
                    let html = '';
                    let total = 0;
                    data.items.forEach(item => {
                        html += `
                            <div class="inventory-item">
                                <span class="name">${item.name}</span>
                                <span class="price">${item.price}💰</span>
                                <div class="actions">
                                    <button class="btn-sell" onclick="sellItem(${item.id}, ${item.price})">SELL</button>
                                    <button class="btn-withdraw" onclick="withdrawItem(${item.id}, '${item.name}', ${item.price})">WITHDRAW</button>
                                </div>
                            </div>
                        `;
                        total += item.price;
                    });
                    html += `
                        <div style="padding:12px;text-align:center;">
                            <button class="case-btn primary" onclick="sellAll()">SELL ALL (${total}💰)</button>
                        </div>
                    `;
                    list.innerHTML = html;
                } else {
                    list.innerHTML = '<div style="text-align:center;color:#6a7a8e;padding:30px 0;">No items! Open some cases!</div>';
                }
            })
            .catch(() => {
                list.innerHTML = '<div style="text-align:center;color:#ff6b6b;padding:30px 0;">Connection error</div>';
            });
        }

        function sellItem(itemId, price) {
            tg.HapticFeedback.impactOccurred('light');
            fetch('/api/miniapp_sell_item', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({user_id: userId, item_id: itemId})
            })
            .then(res => res.json())
            .then(data => {
                if (data.success) {
                    loadBalance();
                    loadInventory();
                    showModal('SOLD', `<div style="text-align:center;color:#4fc3f7;">+${price} coins</div>`);
                }
            });
        }

        function sellAll() {
            tg.HapticFeedback.impactOccurred('medium');
            fetch('/api/miniapp_sell_all', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({user_id: userId})
            })
            .then(res => res.json())
            .then(data => {
                if (data.success) {
                    loadBalance();
                    loadInventory();
                    showModal('SOLD ALL', `<div style="text-align:center;color:#4fc3f7;">+${data.total} coins for ${data.count} items</div>`);
                }
            });
        }

        function withdrawItem(itemId, name, price) {
            showModal('WITHDRAW', `<div style="text-align:center;">
                <div>Withdraw ${name}</div>
                <div style="color:#4fc3f7;padding:8px 0;">${price} coins</div>
                <div style="color:#6a7a8e;font-size:14px;padding:8px 0;">Contact support: @ArtCSbotSupp</div>
                <button class="case-btn primary" onclick="closeModal()">OK</button>
            </div>`);
        }

        // ============ ПРОФИЛЬ ============
        function loadProfile() {
            const content = document.getElementById('profileContent');
            content.innerHTML = '<div class="loading">Loading...</div>';
            
            fetch(`/api/miniapp_profile?user_id=${userId}`)
            .then(res => res.json())
            .then(data => {
                content.innerHTML = `
                    <div style="text-align:center;font-size:32px;font-weight:700;color:#4fc3f7;padding:8px 0;">${username}</div>
                    <div style="text-align:center;font-size:24px;font-weight:700;color:#4fc3f7;padding:4px 0;">${data.coins} coins</div>
                    <div class="profile-field"><span class="label">Level</span><span class="value">${data.level}</span></div>
                    <div class="profile-field"><span class="label">XP</span><span class="value">${data.exp}/${data.level * 1000}</span></div>
                    <div class="profile-field"><span class="label">PVP Wins</span><span class="value">${data.wins}</span></div>
                    <div class="profile-field"><span class="label">PVP Losses</span><span class="value">${data.losses}</span></div>
                    <div class="profile-field"><span class="label">Referrals</span><span class="value">${data.referrals || 0}</span></div>
                    <div style="margin-top:12px;display:flex;flex-direction:column;gap:8px;">
                        <button class="case-btn" onclick="showDeposit()">DEPOSIT</button>
                        <button class="case-btn" onclick="showReferral()">REFERRAL LINK</button>
                        <button class="case-btn" onclick="showSupport()">SUPPORT</button>
                        <button class="case-btn" onclick="showScreen('settings')">SETTINGS</button>
                        <button class="case-btn" onclick="logout()">LOGOUT</button>
                    </div>
                `;
            })
            .catch(() => {
                content.innerHTML = '<div style="text-align:center;color:#ff6b6b;padding:30px 0;">Connection error</div>';
            });
        }

        function showDeposit() {
            showModal('DEPOSIT', `
                <div style="text-align:center;">
                    <div>Phone: +7-911-971-41-08</div>
                    <div>Receiver: Аэлита.С.</div>
                    <div style="color:#4fc3f7;padding:8px 0;">Rate: 25000 coins = 115 RUB</div>
                    <div style="color:#6a7a8e;font-size:14px;">After transfer send receipt to support</div>
                    <button class="case-btn primary" onclick="closeModal()">OK</button>
                </div>
            `);
        }

        function showReferral() {
            const link = `https://appartdropservice250734382.onrender.com/api/register?ref=${userId}`;
            showModal('REFERRAL LINK', `
                <div style="text-align:center;">
                    <div style="word-break:break-all;font-size:14px;padding:8px;background:#0d1220;border-radius:8px;">${link}</div>
                    <button class="case-btn primary" onclick="copyText('${link}')">COPY</button>
                    <button class="case-btn" onclick="closeModal()">CLOSE</button>
                </div>
            `);
        }

        function showSupport() {
            showModal('SUPPORT', `
                <div style="text-align:center;">
                    <div>Contacts: @ArtCSbotSupp</div>
                    <button class="case-btn primary" onclick="closeModal()">OK</button>
                </div>
            `);
        }

        function copyText(text) {
            if (navigator.clipboard) {
                navigator.clipboard.writeText(text);
            }
            tg.HapticFeedback.impactOccurred('light');
            closeModal();
            showModal('COPIED', '<div style="text-align:center;color:#4fc3f7;">Link copied to clipboard!</div>');
        }

        function logout() {
            tg.close();
        }

        // ============ КОЛЕСО ============
        function loadWheelStatus() {
            fetch(`/api/miniapp_profile?user_id=${userId}`)
            .then(res => res.json())
            .then(data => {
                document.getElementById('wheelStatus').textContent = `Spins left: ${data.wheel_spins || 0}`;
            });
        }

        function spinWheel() {
            const btn = document.getElementById('spinBtn');
            btn.disabled = true;
            btn.textContent = 'SPINNING...';
            tg.HapticFeedback.impactOccurred('medium');

            fetch('/api/miniapp_wheel', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({user_id: userId})
            })
            .then(res => res.json())
            .then(data => {
                if (data.success) {
                    const prize = data.result;
                    let msg = '';
                    if (prize.coins) msg = `You won ${prize.coins} coins!`;
                    else if (prize.discount) msg = `You won ${prize.discount}% discount!`;
                    else if (prize.case) msg = `You won ${prize.case} case!`;
                    showModal('🎉 WHEEL', `<div style="text-align:center;font-size:24px;color:#4fc3f7;">${msg}</div>`);
                    loadBalance();
                    loadWheelStatus();
                } else {
                    showModal('Error', `<div style="text-align:center;color:#ff6b6b;">${data.error || 'Failed to spin'}</div>`);
                }
                btn.disabled = false;
                btn.textContent = 'SPIN';
            })
            .catch(() => {
                btn.disabled = false;
                btn.textContent = 'SPIN';
                showModal('Error', '<div style="text-align:center;color:#ff6b6b;">Connection error</div>');
            });
        }

        // ============ PVP ============
        function cyclePvpCase() {
            pvpCaseIndex = (pvpCaseIndex + 1) % pvpCases.length;
            const c = pvpCases[pvpCaseIndex];
            document.getElementById('pvpCaseBtn').textContent = c.label;
        }

        function findPvpOpponent() {
            const btn = document.getElementById('pvpSearchBtn');
            btn.disabled = true;
            btn.textContent = 'SEARCHING...';
            tg.HapticFeedback.impactOccurred('medium');
            document.getElementById('pvpStatus').textContent = 'Searching for opponent...';
            document.getElementById('pvpResult').textContent = '';

            const caseName = pvpCases[pvpCaseIndex].name;
            const price = pvpCases[pvpCaseIndex].price;

            fetch('/api/miniapp_pvp_find', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({user_id: userId, case_name: caseName})
            })
            .then(res => res.json())
            .then(data => {
                if (data.waiting) {
                    document.getElementById('pvpStatus').textContent = 'Waiting for opponent...';
                    // Ждём 60 секунд
                    let attempts = 0;
                    const interval = setInterval(() => {
                        attempts++;
                        if (attempts > 20) {
                            clearInterval(interval);
                            btn.disabled = false;
                            btn.textContent = 'FIND OPPONENT';
                            document.getElementById('pvpStatus').textContent = 'No opponent found, try again';
                            return;
                        }
                        fetch(`/api/miniapp_pvp_status?battle_id=${data.battle_id}`)
                        .then(res => res.json())
                        .then(status => {
                            if (status.status === 'active') {
                                clearInterval(interval);
                                startPvpBattle(data.battle_id);
                            }
                        });
                    }, 3000);
                } else if (data.success) {
                    startPvpBattle(data.battle_id);
                } else {
                    btn.disabled = false;
                    btn.textContent = 'FIND OPPONENT';
                    document.getElementById('pvpStatus').textContent = data.error || 'Error';
                }
            })
            .catch(() => {
                btn.disabled = false;
                btn.textContent = 'FIND OPPONENT';
                document.getElementById('pvpStatus').textContent = 'Connection error';
            });
        }

        function startPvpBattle(battleId) {
            document.getElementById('pvpStatus').textContent = 'Battle starting...';
            
            fetch('/api/miniapp_pvp_start', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({
                    battle_id: battleId,
                    user_id: userId,
                    case_name: pvpCases[pvpCaseIndex].name
                })
            })
            .then(res => res.json())
            .then(data => {
                document.getElementById('pvpStatus').textContent = `Your skin: ${data.skin} (${data.price}💰)`;
                
                // Ожидаем результат
                let attempts = 0;
                const interval = setInterval(() => {
                    attempts++;
                    if (attempts > 30) {
                        clearInterval(interval);
                        document.getElementById('pvpSearchBtn').disabled = false;
                        document.getElementById('pvpSearchBtn').textContent = 'FIND OPPONENT';
                        document.getElementById('pvpStatus').textContent = 'Battle timeout';
                        return;
                    }
                    fetch(`/api/miniapp_pvp_status?battle_id=${battleId}`)
                    .then(res => res.json())
                    .then(status => {
                        if (status.winner_id) {
                            clearInterval(interval);
                            document.getElementById('pvpSearchBtn').disabled = false;
                            document.getElementById('pvpSearchBtn').textContent = 'FIND OPPONENT';
                            if (status.winner_id == userId) {
                                document.getElementById('pvpResult').textContent = '🏆 VICTORY! +' + status.price2 + ' coins!';
                                loadBalance();
                            } else {
                                document.getElementById('pvpResult').textContent = '💔 DEFEAT! You lost your skin';
                                loadBalance();
                            }
                        }
                    });
                }, 1000);
            });
        }

        // ============ АЧИВКИ ============
        function loadAchievements() {
            const list = document.getElementById('achievementsList');
            list.innerHTML = '<div class="loading">Loading...</div>';
            
            fetch(`/api/miniapp_achievements?user_id=${userId}`)
            .then(res => res.json())
            .then(data => {
                if (data.achievements && data.achievements.length > 0) {
                    let html = '';
                    data.achievements.forEach(ach => {
                        const status = ach.done ? '✅' : '🔒';
                        html += `
                            <div class="inventory-item">
                                <span>${status} ${ach.name}</span>
                                <span style="color:#4fc3f7;">+${ach.reward}</span>
                            </div>
                        `;
                    });
                    list.innerHTML = html;
                } else {
                    list.innerHTML = '<div style="text-align:center;color:#6a7a8e;padding:30px 0;">No achievements yet</div>';
                }
            })
            .catch(() => {
                list.innerHTML = '<div style="text-align:center;color:#ff6b6b;padding:30px 0;">Connection error</div>';
            });
        }

        // ============ АДМИНКА ============
        function loadAdminPanel() {
            if (!isAdmin) {
                document.getElementById('adminContent').innerHTML = '<div style="text-align:center;color:#ff6b6b;">Access denied</div>';
                return;
            }
            const content = document.getElementById('adminContent');
            content.innerHTML = `
                <div style="display:flex;flex-direction:column;gap:6px;">
                    <button class="case-btn" onclick="adminUsers()">Users List</button>
                    <button class="case-btn" onclick="adminGiveCoins()">Give Coins</button>
                    <button class="case-btn" onclick="adminRemoveCoins()">Remove Coins</button>
                    <button class="case-btn" onclick="adminBan()">Ban User</button>
                    <button class="case-btn" onclick="adminUnban()">Unban User</button>
                    <button class="case-btn" onclick="adminStats()">Statistics</button>
                </div>
                <div id="adminInfo" style="margin-top:12px;color:#6a7a8e;font-size:13px;"></div>
            `;
        }

        function adminUsers() {
            fetch('/api/admin/users')
            .then(res => res.json())
            .then(data => {
                let html = '';
                data.users.slice(0, 20).forEach(u => {
                    html += `<div class="inventory-item"><span>${u.username}</span><span>${u.coins}💰</span></div>`;
                });
                document.getElementById('adminInfo').innerHTML = html;
            });
        }

        function adminGiveCoins() {
            const uid = prompt('Enter user ID:');
            if (!uid) return;
            const amount = prompt('Enter amount:');
            if (!amount) return;
            fetch('/api/admin/give_coins', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({user_id: parseInt(uid), amount: parseInt(amount)})
            })
            .then(res => res.json())
            .then(data => {
                document.getElementById('adminInfo').textContent = data.success ? '✅ Done!' : '❌ Error';
            });
        }

        function adminRemoveCoins() {
            const uid = prompt('Enter user ID:');
            if (!uid) return;
            const amount = prompt('Enter amount:');
            if (!amount) return;
            fetch('/api/admin/remove_coins', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({user_id: parseInt(uid), amount: parseInt(amount)})
            })
            .then(res => res.json())
            .then(data => {
                document.getElementById('adminInfo').textContent = data.success ? '✅ Done!' : '❌ Error';
            });
        }

        function adminBan() {
            const uid = prompt('Enter user ID:');
            if (!uid) return;
            const reason = prompt('Enter reason:');
            if (!reason) return;
            fetch('/api/admin/ban_user', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({user_id: parseInt(uid), reason: reason})
            })
            .then(res => res.json())
            .then(data => {
                document.getElementById('adminInfo').textContent = data.success ? '✅ Banned!' : '❌ Error';
            });
        }

        function adminUnban() {
            const uid = prompt('Enter user ID:');
            if (!uid) return;
            fetch('/api/admin/unban_user', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({user_id: parseInt(uid)})
            })
            .then(res => res.json())
            .then(data => {
                document.getElementById('adminInfo').textContent = data.success ? '✅ Unbanned!' : '❌ Error';
            });
        }

        function adminStats() {
            fetch('/api/admin/stats')
            .then(res => res.json())
            .then(data => {
                document.getElementById('adminInfo').innerHTML = `
                    <div>Users: ${data.total_users}</div>
                    <div>Total Coins: ${data.total_coins}</div>
                    <div>Items: ${data.total_items}</div>
                    <div>Deposits: ${data.total_deposit} RUB</div>
                `;
            });
        }

        // ============ API ЭНДПОИНТЫ ДЛЯ MINI APP ============
        // Они будут добавлены в server.py
    </script>
</body>
</html>
    '''

# ============ API ЭНДПОИНТЫ ДЛЯ MINI APP ============

@app.route('/miniapp')
def miniapp_view():
    return render_template_string(HTML_TEMPLATE)

@app.route('/api/miniapp_login', methods=['POST'])
def miniapp_login():
    try:
        data = request.get_json()
        user_id = data.get('user_id')
        username = data.get('username')
        
        with db_pool.get_connection() as conn:
            c = conn.cursor()
            user = c.execute("SELECT id, username, is_admin FROM users WHERE id=?", (user_id,)).fetchone()
            if user:
                c.execute("UPDATE users SET last_activity=?, username=? WHERE id=?", 
                         (datetime.now().isoformat(), username, user_id))
                return jsonify({"success": True, "user_id": user_id, "username": username, "is_admin": user[2]})
            else:
                c.execute("INSERT INTO users (id, username, created_at, last_wheel_date, last_activity) VALUES (?,?,?,?,?)",
                         (user_id, username, datetime.now().isoformat(), "2000-01-01", datetime.now().isoformat()))
                return jsonify({"success": True, "user_id": user_id, "username": username, "is_admin": False})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/miniapp_profile', methods=['GET'])
def miniapp_profile():
    try:
        user_id = request.args.get('user_id')
        with db_pool.get_connection() as conn:
            c = conn.cursor()
            c.execute("SELECT coins, level, exp, pvp_wins, pvp_losses, wheel_spins FROM users WHERE id=?", (user_id,))
            user = c.fetchone()
            if user:
                referrals = c.execute("SELECT COUNT(*) FROM users WHERE referred_by=?", (user_id,)).fetchone()[0]
                return jsonify({
                    "coins": user[0], "level": user[1], "exp": user[2],
                    "wins": user[3], "losses": user[4], "wheel_spins": user[5],
                    "referrals": referrals
                })
            return jsonify({"error": "User not found"}), 404
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/miniapp_inventory', methods=['GET'])
def miniapp_inventory():
    try:
        user_id = request.args.get('user_id')
        with db_pool.get_connection() as conn:
            c = conn.cursor()
            c.execute("SELECT id, item_name, item_price FROM inventory WHERE user_id=? ORDER BY id DESC", (user_id,))
            items = c.fetchall()
            return jsonify({"items": [{"id": i[0], "name": i[1], "price": i[2]} for i in items]})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/miniapp_open_case', methods=['POST'])
def miniapp_open_case():
    try:
        data = request.get_json()
        user_id = data.get('user_id')
        case_name = data.get('case_name')
        price = get_case_price(case_name)
        
        with db_pool.get_connection() as conn:
            c = conn.cursor()
            coins = c.execute("SELECT coins FROM users WHERE id=?", (user_id,)).fetchone()
            if not coins or coins[0] < price:
                return jsonify({"error": f"Need {price} coins"}), 400
            
            c.execute("UPDATE users SET coins=coins-? WHERE id=?", (price, user_id))
            item_name, item_price = open_case_by_name(case_name)
            c.execute("INSERT INTO inventory (user_id, item_name, item_price, opened_at) VALUES (?,?,?,?)",
                     (user_id, item_name, item_price, datetime.now().isoformat()))
        
        add_exp(user_id, 5)
        return jsonify({"success": True, "item": item_name, "price": item_price})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/miniapp_sell_item', methods=['POST'])
def miniapp_sell_item():
    try:
        data = request.get_json()
        user_id = data.get('user_id')
        item_id = data.get('item_id')
        
        with db_pool.get_connection() as conn:
            c = conn.cursor()
            item = c.execute("SELECT item_price FROM inventory WHERE id=? AND user_id=?", (item_id, user_id)).fetchone()
            if not item:
                return jsonify({"error": "Item not found"}), 404
            c.execute("DELETE FROM inventory WHERE id=? AND user_id=?", (item_id, user_id))
            c.execute("UPDATE users SET coins=coins+? WHERE id=?", (item[0], user_id))
        
        add_exp(user_id, 10)
        return jsonify({"success": True, "price": item[0]})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/miniapp_sell_all', methods=['POST'])
def miniapp_sell_all():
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

@app.route('/api/miniapp_wheel', methods=['POST'])
def miniapp_wheel():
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
            prize_name, prize_value, prize_type = random.choice(WHEEL_PRIZES)
            result = {}
            
            if prize_type == "coins":
                c.execute("UPDATE users SET coins=coins+? WHERE id=?", (prize_value, user_id))
                result = {"name": prize_name, "coins": prize_value}
                add_exp(user_id, 10)
            elif prize_type == "discount":
                c.execute("UPDATE users SET active_discount=? WHERE id=?", (prize_value, user_id))
                result = {"name": prize_name, "discount": prize_value}
            else:  # case
                item_name, item_price = open_case_by_name(prize_type)
                c.execute("INSERT INTO inventory (user_id, item_name, item_price, opened_at) VALUES (?,?,?,?)",
                         (user_id, item_name, item_price, datetime.now().isoformat()))
                result = {"name": prize_name, "case": prize_type, "item": item_name, "price": item_price}
                add_exp(user_id, 5)
            
            return jsonify({"success": True, "result": result})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/miniapp_achievements', methods=['GET'])
def miniapp_achievements():
    try:
        user_id = request.args.get('user_id')
        with db_pool.get_connection() as conn:
            c = conn.cursor()
            # Простая заглушка для ачивок
            achievements = [
                {"id": 1, "name": "First Case", "reward": 100, "done": True},
                {"id": 2, "name": "10 Cases", "reward": 500, "done": False},
                {"id": 3, "name": "50 Cases", "reward": 2000, "done": False},
                {"id": 4, "name": "100 Cases", "reward": 5000, "done": False},
                {"id": 5, "name": "First Win", "reward": 200, "done": True},
            ]
            return jsonify({"achievements": achievements})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/miniapp_pvp_find', methods=['POST'])
def miniapp_pvp_find():
    try:
        data = request.get_json()
        user_id = data.get('user_id')
        case_name = data.get('case_name')
        price = get_case_price(case_name)
        
        with db_pool.get_connection() as conn:
            c = conn.cursor()
            coins = c.execute("SELECT coins FROM users WHERE id=?", (user_id,)).fetchone()
            if not coins or coins[0] < price:
                return jsonify({"error": f"Need {price} coins"}), 400
        
        # Простая заглушка PVP - всегда возвращает ожидание
        battle_id = random.randint(100000, 999999)
        return jsonify({"waiting": True, "battle_id": battle_id})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/miniapp_pvp_start', methods=['POST'])
def miniapp_pvp_start():
    try:
        data = request.get_json()
        user_id = data.get('user_id')
        case_name = data.get('case_name')
        
        item_name, item_price = open_case_by_name(case_name)
        return jsonify({"skin": item_name, "price": item_price})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/miniapp_pvp_status', methods=['GET'])
def miniapp_pvp_status():
    try:
        battle_id = request.args.get('battle_id')
        # Заглушка
        return jsonify({"status": "active", "winner_id": None})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# ============ ЗАПУСК ============
if __name__ == '__main__':
    init_db()
    app.run(host='0.0.0.0', port=10000, debug=False, threaded=True)
