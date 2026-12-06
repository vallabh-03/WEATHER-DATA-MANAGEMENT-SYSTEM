import sqlite3
from werkzeug.security import generate_password_hash
from config import Config

try:
    import mysql.connector
except ImportError:
    mysql = None


def get_connection():
    if Config.DB_ENGINE == "mysql" and mysql is not None:
        return mysql.connector.connect(
            host=Config.MYSQL_HOST,
            port=Config.MYSQL_PORT,
            user=Config.MYSQL_USER,
            password=Config.MYSQL_PASSWORD,
            database=Config.MYSQL_DATABASE,
        )
    conn = sqlite3.connect(Config.SQLITE_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def placeholder():
    return "%s" if Config.DB_ENGINE == "mysql" else "?"


def fetch_all(query, params=()):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(query, params)
    cols = [d[0] for d in cur.description]
    rows = [dict(zip(cols, r)) for r in cur.fetchall()]
    cur.close()
    conn.close()
    return rows


def fetch_one(query, params=()):
    rows = fetch_all(query, params)
    return rows[0] if rows else None


def execute_query(query, params=()):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(query, params)
    last_id = cur.lastrowid
    conn.commit()
    cur.close()
    conn.close()
    return last_id


def init_db():
    if Config.DB_ENGINE == "mysql":
        return
    conn = sqlite3.connect(Config.SQLITE_PATH)
    cur = conn.cursor()
    cur.executescript(
        '''
        CREATE TABLE IF NOT EXISTS User (
            user_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'registered_user'
        );
        CREATE TABLE IF NOT EXISTS Location (
            location_id INTEGER PRIMARY KEY AUTOINCREMENT,
            city TEXT NOT NULL,
            state TEXT,
            country TEXT,
            latitude REAL,
            longitude REAL
        );
        CREATE TABLE IF NOT EXISTS Weather_Record (
            record_id INTEGER PRIMARY KEY AUTOINCREMENT,
            location_id INTEGER NOT NULL,
            temperature REAL NOT NULL,
            humidity REAL NOT NULL,
            wind_speed REAL NOT NULL,
            pressure REAL NOT NULL,
            rainfall REAL DEFAULT 0.0,
            weather_condition TEXT NOT NULL,
            recorded_at TEXT NOT NULL DEFAULT (datetime('now')),
            FOREIGN KEY (location_id) REFERENCES Location(location_id)
        );
        CREATE TABLE IF NOT EXISTS Forecast (
            forecast_id INTEGER PRIMARY KEY AUTOINCREMENT,
            location_id INTEGER NOT NULL,
            forecast_date TEXT NOT NULL,
            min_temperature REAL NOT NULL,
            max_temperature REAL NOT NULL,
            weather_condition TEXT NOT NULL,
            retrieved_at TEXT NOT NULL DEFAULT (datetime('now')),
            FOREIGN KEY (location_id) REFERENCES Location(location_id)
        );
        CREATE TABLE IF NOT EXISTS Data_Source_Log (
            log_id INTEGER PRIMARY KEY AUTOINCREMENT,
            source_name TEXT NOT NULL,
            request_status TEXT NOT NULL,
            message TEXT,
            retrieved_at TEXT NOT NULL DEFAULT (datetime('now'))
        );
        '''
    )
    # Seed default users & illustrative Rajampeta record from project specification
    cur.execute("SELECT COUNT(*) FROM User")
    if cur.fetchone()[0] == 0:
        cur.execute(
            "INSERT INTO User (name, email, password_hash, role) VALUES (?, ?, ?, ?)",
            ("System Admin", "admin@vvitu.ac.in", generate_password_hash("admin123"), "administrator"),
        )
        cur.execute(
            "INSERT INTO User (name, email, password_hash, role) VALUES (?, ?, ?, ?)",
            ("Student User", "user@vvitu.ac.in", generate_password_hash("user123"), "registered_user"),
        )
    cur.execute("SELECT COUNT(*) FROM Location")
    if cur.fetchone()[0] == 0:
        cur.execute(
            "INSERT INTO Location (city, state, country, latitude, longitude) VALUES (?, ?, ?, ?, ?)",
            ("Rajampeta", "Andhra Pradesh", "IN", 14.1950, 79.1580),
        )
        loc_id = cur.lastrowid
        cur.execute(
            '''INSERT INTO Weather_Record
               (location_id, temperature, humidity, wind_speed, pressure, rainfall, weather_condition, recorded_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)''',
            (loc_id, 28.0, 65.0, 12.0, 1012.0, 0.0, "Partly Cloudy", "2026-11-11 10:00:00"),
        )
    conn.commit()
    conn.close()
