import sqlite3
import os
import json
import subprocess
import re
from datetime import datetime

DB_DIR = "dbs"

def sanitize_identifier(name):
    return re.sub(r'[^a-zA-Z0-9_]', '', name)

def seed_record(db_name, table, identity, logic, timestamp):
    db_path = os.path.join(DB_DIR, db_name)
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    safe_table = sanitize_identifier(table)
    
    # nosemgrep: python.lang.security.audit.formatted-sql-query.formatted-sql-query, python.sqlalchemy.security.sqlalchemy-execute-raw-query.sqlalchemy-execute-raw-query
    cursor.execute(f'CREATE TABLE IF NOT EXISTS "{safe_table}" (Identity TEXT, Context TEXT, "Core Logic" TEXT, Constraints TEXT, Payload TEXT);')
    
    payload = json.dumps({"last_updated": timestamp, "status": "conflict_test"})
    
    # nosemgrep: python.lang.security.audit.formatted-sql-query.formatted-sql-query, python.sqlalchemy.security.sqlalchemy-execute-raw-query.sqlalchemy-execute-raw-query
    cursor.execute(f'INSERT INTO "{safe_table}" (Identity, Context, "Core Logic", Constraints, Payload) VALUES (?, ?, ?, ?, ?)', 
                   (identity, "security:test", logic, "Nessuno", payload))
    conn.commit()
    conn.close()
    print(f"[*] Seeded: {db_name} (Data: {timestamp})")

def run_test():
    print("\n[STEP 1] Creazione dei record in conflitto...")
    # Record A: Vecchio
    seed_record("workdb.db", "tasks", "Protocollo-Sicurezza", "Logica VECCHIA: usa password semplici.", "2026-03-10T10:00:00")
    # Record B: Nuovo
    seed_record("pippo.db", "items", "Protocollo-Sicurezza", "Logica NUOVA: usa MFA e chiavi hardware.", "2026-03-17T12:00:00")

    print("\n[STEP 2] Esecuzione del Conflict Resolver...")
    result = subprocess.run(["python", "scripts/conflict-resolver.py", "--strategy", "latest"], capture_output=True, text=True)
    print(result.stdout)

if __name__ == "__main__":
    run_test()
