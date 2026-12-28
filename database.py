"""
MediSync - Database Access Layer
Supports MySQL (via PyMySQL / MySQLdb) with automatic seamless SQLite fallback.
Provides parameterized query execution, dictionary results, and automatic table seeding.
"""

import os
import sqlite3
import re
import datetime
from config import Config

# Attempt to import PyMySQL if available
try:
    import pymysql
    import pymysql.cursors
    HAS_PYMYSQL = True
except ImportError:
    HAS_PYMYSQL = False

_ACTIVE_BACKEND = None  # 'mysql' or 'sqlite'

def get_active_backend():
    global _ACTIVE_BACKEND
    if _ACTIVE_BACKEND is not None:
        return _ACTIVE_BACKEND

    if Config.DB_MODE in ('mysql', 'auto') and HAS_PYMYSQL:
        try:
            # Test MySQL connection
            conn = pymysql.connect(
                host=Config.MYSQL_HOST,
                port=Config.MYSQL_PORT,
                user=Config.MYSQL_USER,
                password=Config.MYSQL_PASSWORD,
                charset='utf8mb4',
                cursorclass=pymysql.cursors.DictCursor,
                connect_timeout=2
            )
            # Check or create database
            with conn.cursor() as cursor:
                cursor.execute(f"CREATE DATABASE IF NOT EXISTS `{Config.MYSQL_DB}` DEFAULT CHARACTER SET utf8mb4;")
            conn.select_db(Config.MYSQL_DB)
            conn.close()
            _ACTIVE_BACKEND = 'mysql'
            print(f"[MediSync DB] Successfully connected to MySQL server (Database: {Config.MYSQL_DB})")
            return _ACTIVE_BACKEND
        except Exception as e:
            print(f"[MediSync DB] MySQL not available or connection error: {e}")
            if Config.DB_MODE == 'mysql':
                print("[MediSync DB] WARNING: Strict MySQL mode requested, but MySQL connection failed.")
                raise e
    
    # Fallback to SQLite
    _ACTIVE_BACKEND = 'sqlite'
    print(f"[MediSync DB] Running with SQLite storage at: {Config.SQLITE_PATH}")
    return _ACTIVE_BACKEND

def get_connection():
    """Get a raw connection based on the active backend."""
    backend = get_active_backend()
    if backend == 'mysql':
        conn = pymysql.connect(
            host=Config.MYSQL_HOST,
            port=Config.MYSQL_PORT,
            user=Config.MYSQL_USER,
            password=Config.MYSQL_PASSWORD,
            database=Config.MYSQL_DB,
            charset='utf8mb4',
            cursorclass=pymysql.cursors.DictCursor,
            autocommit=True
        )
        return conn
    else:
        conn = sqlite3.connect(Config.SQLITE_PATH)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON;")
        return conn

def _normalize_row(row):
    """Convert sqlite3.Row or dict to standard dict, normalizing MySQL TIME values to 'HH:MM'."""
    if row is None:
        return None
    d = row if isinstance(row, dict) else dict(row)
    for k, v in d.items():
        if isinstance(v, datetime.timedelta):
            total_seconds = int(v.total_seconds())
            hours, remainder = divmod(total_seconds, 3600)
            minutes = remainder // 60
            d[k] = f"{hours:02d}:{minutes:02d}"
        elif isinstance(v, datetime.time):
            d[k] = v.strftime('%H:%M')
    return d

def dict_from_row(row):
    """Convert sqlite3.Row or dict to standard Python dictionary."""
    return _normalize_row(row)

def query_db(query, args=(), one=False):
    """
    Execute a SELECT query and return rows as dictionaries.
    Uses %s placeholder syntax; auto-converts to ? when SQLite is active.
    """
    backend = get_active_backend()
    conn = get_connection()
    try:
        if backend == 'sqlite':
            # Convert %s placeholder to ?
            sqlite_query = query.replace('%s', '?')
            cur = conn.cursor()
            cur.execute(sqlite_query, args)
            rv = cur.fetchall()
            cur.close()
            results = [_normalize_row(r) for r in rv]
            return (results[0] if results else None) if one else results
        else:
            with conn.cursor() as cur:
                cur.execute(query, args)
                rv = cur.fetchall()
                results = [_normalize_row(r) for r in rv]
                return (results[0] if results else None) if one else results
    finally:
        conn.close()

def execute_db(query, args=()):
    """
    Execute an INSERT, UPDATE, or DELETE query.
    Returns the last inserted id for INSERTs, or affected rows for UPDATE/DELETE.
    """
    backend = get_active_backend()
    conn = get_connection()
    try:
        if backend == 'sqlite':
            sqlite_query = query.replace('%s', '?')
            cur = conn.cursor()
            cur.execute(sqlite_query, args)
            conn.commit()
            last_id = cur.lastrowid
            row_count = cur.rowcount
            cur.close()
            return last_id if last_id else row_count
        else:
            with conn.cursor() as cur:
                cur.execute(query, args)
                last_id = cur.lastrowid
                row_count = cur.rowcount
                return last_id if last_id else row_count
    finally:
        conn.close()

def _split_sql_statements(sql_content):
    """Split a SQL script into individual statements on ';' outside quotes and comments."""
    statements = []
    current = []
    in_single = False
    i = 0
    length = len(sql_content)
    while i < length:
        ch = sql_content[i]
        # Skip single-line '--' comments when not inside quotes
        if not in_single and ch == '-' and i + 1 < length and sql_content[i + 1] == '-':
            newline_idx = sql_content.find('\n', i)
            if newline_idx == -1:
                break
            i = newline_idx + 1
            continue
        if ch == "'":
            # Handle escaped single quotes ('')
            if in_single and i + 1 < length and sql_content[i + 1] == "'":
                current.append("''")
                i += 2
                continue
            in_single = not in_single
        if ch == ';' and not in_single:
            stmt = ''.join(current).strip()
            if stmt:
                statements.append(stmt)
            current = []
        else:
            current.append(ch)
        i += 1
    tail = ''.join(current).strip()
    if tail:
        statements.append(tail)
    return statements

def init_db(force_reinit=False):
    """
    Initializes tables and seeds initial data if not already done.
    """
    backend = get_active_backend()
    base_dir = os.path.dirname(os.path.abspath(__file__))
    
    if backend == 'sqlite':
        db_path = Config.SQLITE_PATH
        needs_init = force_reinit or not os.path.exists(db_path) or os.path.getsize(db_path) == 0
        
        # Also check if tables exist
        if not needs_init:
            try:
                check = query_db("SELECT name FROM sqlite_master WHERE type='table' AND name='admin';", one=True)
                if not check:
                    needs_init = True
            except Exception:
                needs_init = True
                
        if needs_init:
            print("[MediSync DB] Initializing SQLite database schema and seed data...")
            schema_file = os.path.join(base_dir, 'schema_sqlite.sql')
            seed_file = os.path.join(base_dir, 'seed_data.sql')
            
            conn = sqlite3.connect(db_path)
            conn.execute("PRAGMA foreign_keys = ON;")
            with open(schema_file, 'r', encoding='utf-8') as f:
                conn.executescript(f.read())
            with open(seed_file, 'r', encoding='utf-8') as f:
                conn.executescript(f.read())
            conn.commit()
            conn.close()
            print("[MediSync DB] SQLite initialization complete with seed data!")
    else:
        # MySQL initialization
        try:
            check = query_db("SHOW TABLES LIKE 'admin';", one=True)
            if not check or force_reinit:
                print("[MediSync DB] Initializing MySQL tables and seed data...")
                schema_file = os.path.join(base_dir, 'schema_mysql.sql')
                seed_file = os.path.join(base_dir, 'seed_data.sql')
                
                conn = get_connection()
                with conn.cursor() as cur:
                    with open(schema_file, 'r', encoding='utf-8') as f:
                        for stmt in _split_sql_statements(f.read()):
                            if not stmt.upper().startswith('CREATE DATABASE') and not stmt.upper().startswith('USE '):
                                cur.execute(stmt)
                    with open(seed_file, 'r', encoding='utf-8') as f:
                        for stmt in _split_sql_statements(f.read()):
                            cur.execute(stmt)
                conn.close()
                print("[MediSync DB] MySQL initialization complete with seed data!")
        except Exception as err:
            print(f"[MediSync DB] Error during MySQL schema init: {err}")
