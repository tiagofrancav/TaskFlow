import sqlite3
from datetime import datetime
import hashlib
import os

def init_db():
    conn = sqlite3.connect('todo.db')
    c = conn.cursor()
    
    # Tabela de usuários (DROP se existir para recriar)
    c.execute('DROP TABLE IF EXISTS users')
    c.execute('''CREATE TABLE users
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                 username TEXT UNIQUE NOT NULL,
                 password_hash TEXT NOT NULL,
                 email TEXT UNIQUE,
                 created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')
    
    # Tabela de tasks (DROP se existir para recriar)
    c.execute('DROP TABLE IF EXISTS tasks')
    c.execute('''CREATE TABLE tasks
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                 title TEXT NOT NULL,
                 description TEXT,
                 user_id INTEGER NOT NULL,
                 created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                 completed BOOLEAN DEFAULT FALSE,
                 FOREIGN KEY (user_id) REFERENCES users (id))''')
    
    conn.commit()
    conn.close()
    print("✅ Banco de dados recriado com sucesso!")

def get_db_connection():
    conn = sqlite3.connect('todo.db')
    conn.row_factory = sqlite3.Row
    return conn

# Funções de hash para senhas
def hash_password(password):
    salt = os.urandom(32)
    key = hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt, 100000)
    return salt + key

def verify_password(stored_password, provided_password):
    salt = stored_password[:32]
    stored_key = stored_password[32:]
    key = hashlib.pbkdf2_hmac('sha256', provided_password.encode('utf-8'), salt, 100000)
    return key == stored_key

# Função para verificar a estrutura do banco
def check_db_structure():
    conn = get_db_connection()
    tables = conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
    print("📊 Tabelas no banco:")
    for table in tables:
        print(f"  - {table['name']}")
        columns = conn.execute(f"PRAGMA table_info({table['name']})").fetchall()
        for column in columns:
            print(f"    → {column['name']} ({column['type']})")
    conn.close()