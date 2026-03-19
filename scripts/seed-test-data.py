import sqlite3
import os
import re

DB_DIR = "dbs"

def sanitize_identifier(name):
    return re.sub(r'[^a-zA-Z0-9_]', '', name)

def seed_db(db_name, table_name, record):
    db_path = os.path.join(DB_DIR, db_name)
    if not os.path.exists(DB_DIR):
        os.makedirs(DB_DIR)
        
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    safe_table = sanitize_identifier(table_name)
    
    # nosemgrep: python.lang.security.audit.formatted-sql-query.formatted-sql-query, python.sqlalchemy.security.sqlalchemy-execute-raw-query.sqlalchemy-execute-raw-query
    cursor.execute(f'CREATE TABLE IF NOT EXISTS "{safe_table}" (Identity TEXT, Context TEXT, "Core Logic" TEXT, Constraints TEXT, Payload TEXT);')
    
    # nosemgrep: python.lang.security.audit.formatted-sql-query.formatted-sql-query, python.sqlalchemy.security.sqlalchemy-execute-raw-query.sqlalchemy-execute-raw-query
    cursor.execute(f'INSERT INTO "{safe_table}" (Identity, Context, "Core Logic", Constraints, Payload) VALUES (?, ?, ?, ?, ?);', record)
    conn.commit()
    conn.close()
    print(f"Record inserito in {db_name}:{safe_table}")

# Record 1: Guida SQL per MCP
seed_db("mcp_toolbox.db", "docs", (
    "sql-mcp-guide", 
    "dev:sql:mcp", 
    "SELECT * FROM table WHERE condition;", 
    "Richiede SQLite 3.0+", 
    '{"author": "admin"}'
))

# Record 2: Analisi SQL Giudiziaria
seed_db("mani_pulite.db", "judicial_queries", (
    "judicial-sql-search", 
    "law:analysis:sql", 
    'SELECT name FROM subjects WHERE crime = "corruption";', 
    "Dati sensibili, accesso ristretto.", 
    '{"source": "archivio_storico"}'
))
