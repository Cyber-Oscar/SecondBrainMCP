import sqlite3
import os
import json
from datetime import datetime

<<<<<<< HEAD
DB_DIR = "dbs"
BACKUP_DIR = "backups"
SETTINGS_FILE = os.path.join("configs", "settings.json")

def get_size_format(b, factor=1024, suffix="B"):
    for unit in ["", "K", "M", "G", "T", "P"]:
        if b < factor:
            return f"{b:.2f}{unit}{suffix}"
        b /= factor

def get_db_stats():
    stats = {
        "total_dbs": 0,
        "total_links_dbs": 0,
        "total_tables": 0,
        "total_records": 0,
        "total_associations": 0,
        "db_sizes": 0
    }
    
    for f in os.listdir(DB_DIR):
        if not f.endswith(".db"): continue
        
        path = os.path.join(DB_DIR, f)
        stats["db_sizes"] += os.path.getsize(path)
        
        if f.endswith("_link.db"):
            stats["total_links_dbs"] += 1
            conn = sqlite3.connect(path)
            try:
                res = conn.execute("SELECT count(*) FROM associations").fetchone()
                stats["total_associations"] += res[0]
            except sqlite3.Error: pass
            conn.close()
        else:
            stats["total_dbs"] += 1
            conn = sqlite3.connect(path)
            try:
                tables = conn.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'").fetchall()
                stats["total_tables"] += len(tables)
                for table in tables:
                    res = conn.execute(f"SELECT count(*) FROM '{table[0]}'").fetchone()
                    stats["total_records"] += res[0]
            except sqlite3.Error: pass
            conn.close()
            
    return stats

def get_last_backup():
    if not os.path.exists(BACKUP_DIR): return "Nessuno"
    backups = [f for f in os.listdir(BACKUP_DIR) if f.endswith(".db")]
    if not backups: return "Nessuno"
    # Estraiamo il timestamp più recente (formato yyyyMMdd_HHmmss)
    timestamps = sorted([f.split("_")[0] + "_" + f.split("_")[1] for f in backups], reverse=True)
    return timestamps[0] if timestamps else "Nessuno"

def main():
    print("\n" + "="*50)
    print(" SECONDBRAIN - DASHBOARD DI RIEPILOGO ".center(50, "="))
    print("="*50)
    
    stats = get_db_stats()
    last_backup = get_last_backup()
    
    # Carichiamo i settings per la soglia attuale
    threshold = 0.3
    if os.path.exists(SETTINGS_FILE):
        with open(SETTINGS_FILE, "r") as f:
            settings = json.load(f)
            threshold = settings.get("preferences", {}).get("default_threshold", 0.3)

    print(f"\n[DENSITÀ DI CONOSCENZA]")
    print(f" 📂 Database Attivi:   {stats['total_dbs']}")
    print(f" 📑 Tabelle Totali:    {stats['total_tables']}")
    print(f" 💎 Record Atomici:    {stats['total_records']}")
    
    print(f"\n[CONNETTIVITÀ (UMLS)]")
    print(f" 🔗 Database Link:     {stats['total_links_dbs']}")
    print(f" 🤝 Associazioni:      {stats['total_associations']}")
    print(f" 🧠 Soglia Match:      {threshold}")
    
    print(f"\n[STATO DEL SISTEMA]")
    print(f" 💾 Spazio su Disco:   {get_size_format(stats['db_sizes'])}")
    print(f" 🛡️ Ultimo Snapshot:   {last_backup}")
    print(f" 📅 Data Odierna:      {datetime.now().strftime('%d/%m/%Y %H:%M')}")
    
    print("\n" + "="*50)
    print(" Fine Report ".center(50, "="))
    print("="*50 + "\n")

if __name__ == "__main__":
    main()
=======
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
>>>>>>> feature/MarkDownToBrain
