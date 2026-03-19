import sqlite3
import os
import json
import re
from datetime import datetime
import argparse

DB_DIR = "dbs"
REQUIRED_COLUMNS = ["Identity", "Context", "Core Logic", "Constraints", "Payload"]

def sanitize_identifier(name):
    """Permette solo caratteri alfanumerici e underscore per nomi tabelle/colonne."""
    return re.sub(r'[^a-zA-Z0-9_]', '', name)

def get_databases():
    if not os.path.exists(DB_DIR):
        return []
    return [f for f in os.listdir(DB_DIR) if f.endswith(".db") and "_link" not in f and f != "master_brain.db"]

def get_records(db_path):
    full_path = os.path.join(DB_DIR, db_path)
    if not os.path.exists(full_path):
        return {}
        
    conn = sqlite3.connect(full_path)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    records = {}
    try:
        tables_data = cursor.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
        for table in [t[0] for t in tables_data]:
            safe_table = sanitize_identifier(table)
            
            # nosemgrep: python.lang.security.audit.formatted-sql-query.formatted-sql-query, python.sqlalchemy.security.sqlalchemy-execute-raw-query.sqlalchemy-execute-raw-query
            cursor.execute(f"PRAGMA table_info('{safe_table}')")
            cols = [c[1] for c in cursor.fetchall()]
            
            if all(c in cols for c in REQUIRED_COLUMNS):
                # nosemgrep: python.lang.security.audit.formatted-sql-query.formatted-sql-query, python.sqlalchemy.security.sqlalchemy-execute-raw-query.sqlalchemy-execute-raw-query
                cursor.execute(f'SELECT rowid, * FROM "{safe_table}"')
                rows = cursor.fetchall()
                for row in rows:
                    # Usiamo Identity come chiave unica per il confronto
                    records[row["Identity"]] = {
                        "db": db_path,
                        "table": table,
                        "rowid": row["rowid"],
                        "data": dict(row)
                    }
    except sqlite3.Error as e:
        print(f"Errore in {db_path}: {e}")
    finally:
        conn.close()
    return records

def resolve_conflict(rec1, rec2, strategy="latest"):
    """
    Risolve il conflitto tra due record con la stessa Identity.
    """
    data1 = rec1["data"]
    data2 = rec2["data"]
    
    # Estrazione timestamp dal Payload (se presente)
    def get_ts(payload_str):
        try:
            p = json.loads(payload_str)
            return datetime.fromisoformat(p.get("last_updated", "1970-01-01T00:00:00"))
        except (json.JSONDecodeError, ValueError, TypeError):
            return datetime.fromisoformat("1970-01-01T00:00:00")

    ts1 = get_ts(data1["Payload"])
    ts2 = get_ts(data2["Payload"])

    if strategy == "latest":
        return rec1 if ts1 > ts2 else rec2
    
    return None # Altre strategie implementabili

def main():
    parser = argparse.ArgumentParser(description="SecondBrain Conflict Resolver.")
    parser.add_argument("--strategy", choices=["latest", "report"], default="latest", help="Strategia di risoluzione.")
    args = parser.parse_args()

    print("[*] Inizio analisi dei conflitti...")
    all_dbs = get_databases()
    master_index = {}
    conflicts = []

    for db in all_dbs:
        db_records = get_records(db)
        for identity, info in db_records.items():
            if identity in master_index:
                # Abbiamo un potenziale conflitto
                existing = master_index[identity]
                if existing["data"]["Core Logic"] != info["data"]["Core Logic"] or \
                   existing["data"]["Payload"] != info["data"]["Payload"]:
                    conflicts.append((existing, info))
            else:
                master_index[identity] = info

    if not conflicts:
        print("[+] Nessun conflitto rilevato. Il cervello è coerente.")
        return

    print(f"[!] Rilevati {len(conflicts)} conflitti di identità.")

    for rec1, rec2 in conflicts:
        print(f"\n--- CONFLITTO: {rec1['data']['Identity']} ---")
        print(f"Versione A: {rec1['db']}:{rec1['table']} (Logic: {rec1['data']['Core Logic'][:50]}...)")
        print(f"Versione B: {rec2['db']}:{rec2['table']} (Logic: {rec2['data']['Core Logic'][:50]}...)")
        
        if args.strategy == "latest":
            winner = resolve_conflict(rec1, rec2, strategy="latest")
            print(f"[*] Risoluzione (Latest Wins): Mantenuta versione in {winner['db']}")
            # Qui si potrebbe implementare l'aggiornamento fisico del record perdente
        else:
            print("[?] Richiesto intervento manuale o report.")

if __name__ == "__main__":
    main()
