import sqlite3
import os
import json
from datetime import datetime

DBS_DIR = "dbs"

def get_table_count(db_path):
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT count(*) FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' AND name NOT LIKE '_metadata'")
        count = cursor.fetchone()[0]
        conn.close()
        return count
    except:
        return 0

def get_total_records(db_path):
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' AND name NOT LIKE '_metadata'")
        tables = cursor.fetchall()
        total = 0
        for table in tables:
            cursor.execute(f"SELECT count(*) FROM {table[0]}")
            total += cursor.fetchone()[0]
        conn.close()
        return total
    except:
        return 0

def get_link_count(db_path):
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT count(*) FROM associations")
        count = cursor.fetchone()[0]
        conn.close()
        return count
    except:
        return 0

def generate_report():
    print("="*60)
    print(f" SECONDBRAIN STATUS REPORT - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*60)
    
    if not os.path.exists(DBS_DIR):
        print(f"[ERROR] Directory {DBS_DIR} non trovata.")
        return

    db_files = [f for f in os.listdir(DBS_DIR) if f.endswith('.db')]
    
    master_dbs = [f for f in db_files if not f.endswith('_link.db')]
    link_dbs = [f for f in db_files if f.endswith('_link.db')]
    
    print(f"\n[DATABASES CORE] ({len(master_dbs)})")
    print("-" * 40)
    total_records = 0
    for db in master_dbs:
        path = os.path.join(DBS_DIR, db)
        tables = get_table_count(path)
        records = get_total_records(path)
        total_records += records
        status = "OK" if os.path.getsize(path) > 0 else "EMPTY"
        print(f" {db:<20} | Tables: {tables:>2} | Records: {records:>4} | Status: {status}")

    print(f"\n[DATABASES LINK (UMLS)] ({len(link_dbs)})")
    print("-" * 40)
    total_links = 0
    for db in link_dbs:
        path = os.path.join(DBS_DIR, db)
        links = get_link_count(path)
        total_links += links
        print(f" {db:<20} | Associations: {links:>4}")

    print("\n" + "="*60)
    print(f" SUMMARY")
    print(f" Total Records: {total_records}")
    print(f" Total Links (UMLS): {total_links}")
    print(f" Connectivity Density: {total_links/total_records if total_records > 0 else 0:.2f} links/record")
    print("="*60)

if __name__ == "__main__":
    generate_report()
