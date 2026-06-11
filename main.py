from flask import Flask, request, jsonify
from flask_cors import CORS
import sqlite3
import random
from datetime import datetime

app = Flask(__name__)
CORS(app)
DB = "artdrop.db"

# СОЗДАЁМ БАЗУ ДАННЫХ
def init_db():
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        coins INTEGER DEFAULT 500,
        level INTEGER DEFAULT 1,
        exp INTEGER DEFAULT 0,
        created_at TEXT
    )''')
    c.execute('''CREATE TABLE IF NOT EXISTS inventory (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        item_name TEXT,
        item_price INTEGER,
        opened_at TEXT
    )''')
    conn.commit()
    conn.close()
    print("✅ База данных готова")

init_db()

# СКИНЫ
SKINS = {
    'bomj': [('P90 Sand Spray', 180), ('MP9 Sand Dashed', 177), ('Nova Sand Dune', 577)],
    'berkut': [('MP7 Army Recon', 670), ('SSG Blue Spruce', 1725), ('SG Aloha', 3800)],
    'champion': [('SCAR-20 Contractor', 435), ('AUG Condemned', 2152), ('Glock High Beam', 3100)]
}
PRICES = {'bomj': 500, 'berkut': 1500, 'champion': 5000}

# API: РЕГИСТРАЦИЯ
@app.route('/api/register', methods=['POST'])
def register():
    data = request.json
    username = data.get('username')
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("INSERT INTO users (username, created_at) VALUES (?,?)", (username, datetime.now().isoformat()))
    user_id = c.lastrowid
    conn.commit()
    conn.close()
    return jsonify({"user_id": user_id, "coins": 500})

# API: ПРОФИЛЬ
@app.route('/api/profile', methods=['GET'])
def profile():
    user_id = request.args.get('user_id')
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("SELECT username, coins, level, exp FROM users WHERE id=?", (user_id,))
    row = c.fetchone()
    conn.close()
    if row:
        return jsonify({"username": row[0], "coins": row[1], "level": row[2], "exp": row[3]})
    return jsonify({"error": "User not found"}), 404

# API: ИНВЕНТАРЬ
@app.route('/api/inventory', methods=['GET'])
def inventory():
    user_id = request.args.get('user_id')
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("SELECT id, item_name, item_price FROM inventory WHERE user_id=?", (user_id,))
    items = [{"id": r[0], "name": r[1], "price": r[2]} for r in c.fetchall()]
    conn.close()
    return jsonify({"items": items})

# API: ОТКРЫТЬ КЕЙС
@app.route('/api/open_case', methods=['POST'])
def open_case():
    data = request.json
    user_id = data.get('user_id')
    case_name = data.get('case_name')
    price = PRICES.get(case_name)
    if not price:
        return jsonify({"error": "Invalid case"}), 400
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("SELECT coins FROM users WHERE id=?", (user_id,))
    row = c.fetchone()
    if not row or row[0] < price:
        conn.close()
        return jsonify({"error": "Not enough coins"}), 400
    c.execute("UPDATE users SET coins = coins - ?, exp = exp + 5 WHERE id=?", (price, user_id))
    item_name, item_price = random.choice(SKINS[case_name])
    c.execute("INSERT INTO inventory (user_id, item_name, item_price, opened_at) VALUES (?,?,?,?)", 
              (user_id, item_name, item_price, datetime.now().isoformat()))
    conn.commit()
    conn.close()
    return jsonify({"success": True, "item": item_name, "price": item_price})

# API: ПРОДАТЬ
@app.route('/api/sell_item', methods=['POST'])
def sell_item():
    data = request.json
    user_id = data.get('user_id')
    item_id = data.get('item_id')
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("SELECT item_price FROM inventory WHERE id=? AND user_id=?", (item_id, user_id))
    row = c.fetchone()
    if not row:
        conn.close()
        return jsonify({"error": "Item not found"}), 404
    price = row[0]
    c.execute("DELETE FROM inventory WHERE id=?", (item_id,))
    c.execute("UPDATE users SET coins = coins + ? WHERE id=?", (price, user_id))
    conn.commit()
    conn.close()
    return jsonify({"success": True})

# API: ВСЕ ПОЛЬЗОВАТЕЛИ (для админа)
@app.route('/api/users', methods=['GET'])
def users():
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("SELECT id, username, coins, level FROM users ORDER BY coins DESC")
    users_list = [{"id": r[0], "username": r[1], "coins": r[2], "level": r[3]} for r in c.fetchall()]
    conn.close()
    return jsonify({"users": users_list})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
