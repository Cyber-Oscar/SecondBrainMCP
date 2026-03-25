import sqlite3
import json
import os
import argparse
from datetime import datetime

DB_PATH = os.path.join("dbs", "master_brain.db")

def get_connection():
    return sqlite3.connect(DB_PATH)

def set_state(key, value, status="active"):
    conn = get_connection()
    cursor = conn.cursor()
    value_json = json.dumps(value)
    try:
        cursor.execute("""
            INSERT INTO session_state (key, value, status, timestamp)
            VALUES (?, ?, ?, CURRENT_TIMESTAMP)
            ON CONFLICT(key) DO UPDATE SET
                value = excluded.value,
                status = excluded.status,
                timestamp = CURRENT_TIMESTAMP
        """, (key, value_json, status))
        conn.commit()
        print(f"Stato salvato: {key}")
    except Exception as e:
        conn.rollback()
        print(f"Errore nel salvataggio dello stato: {e}")
    finally:
        conn.close()

def get_state(key):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT value, status, timestamp FROM session_state WHERE key = ?", (key,))
        row = cursor.fetchone()
        if row:
            return {
                "key": key,
                "value": json.loads(row[0]),
                "status": row[1],
                "timestamp": row[2]
            }
        return None
    except Exception as e:
        print(f"Errore nel recupero dello stato: {e}")
        return None
    finally:
        conn.close()

def list_states():
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT key, status, timestamp FROM session_state")
        rows = cursor.fetchall()
        states = []
        for row in rows:
            states.append({"key": row[0], "status": row[1], "timestamp": row[2]})
        return states
    finally:
        conn.close()

def clear_state(key=None):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        if key:
            cursor.execute("DELETE FROM session_state WHERE key = ?", (key,))
            print(f"Stato eliminato: {key}")
        else:
            cursor.execute("DELETE FROM session_state")
            print("Tutti gli stati sono stati ripuliti.")
        conn.commit()
    except Exception as e:
        conn.rollback()
        print(f"Errore nella pulizia dello stato: {e}")
    finally:
        conn.close()

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Manager della persistenza dello stato per SecondBrain.")
    parser.add_argument("action", choices=["set", "get", "list", "clear"], help="Azione da eseguire")
    parser.add_argument("--key", help="Chiave dello stato")
    parser.add_argument("--value", help="Valore dello stato (stringa o JSON)")
    parser.add_argument("--status", default="active", help="Stato (active/archived/failed)")

    args = parser.parse_args()

    if args.action == "set":
        if not args.key or not args.value:
            print("Errore: --key e --value sono obbligatori per l'azione 'set'.")
        else:
            try:
                val = json.loads(args.value)
            except:
                val = args.value
            set_state(args.key, val, args.status)
    elif args.action == "get":
        if not args.key:
            print("Errore: --key è obbligatoria per l'azione 'get'.")
        else:
            res = get_state(args.key)
            print(json.dumps(res, indent=2) if res else "Stato non trovato.")
    elif args.action == "list":
        states = list_states()
        print(json.dumps(states, indent=2))
    elif args.action == "clear":
        clear_state(args.key)
