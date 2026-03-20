import sqlite3
import os
import json
from datetime import datetime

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
        "db_sizes": 0,
        "details": []
    }
    
    if not os.path.exists(DB_DIR):
        return stats

    db_files = [f for f in os.listdir(DB_DIR) if f.endswith('.db')]
    
    for f in db_files:
        path = os.path.join(DB_DIR, f)
        stats["db_sizes"] += os.path.getsize(path)
        
        if f.endswith("_link.db"):
            stats["total_links_dbs"] += 1
            try:
                conn = sqlite3.connect(path)
                res = conn.execute("SELECT count(*) FROM associations").fetchone()
                stats["total_associations"] += res[0]
                conn.close()
            except: pass
        else:
            stats["total_dbs"] += 1
            try:
                conn = sqlite3.connect(path)
                tables = conn.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' AND name NOT LIKE '_metadata'").fetchall()
                db_tables_count = len(tables)
                db_records_count = 0
                for table in tables:
                    res = conn.execute(f"SELECT count(*) FROM '{table[0]}'").fetchone()
                    db_records_count += res[0]
                
                stats["total_tables"] += db_tables_count
                stats["total_records"] += db_records_count
                
                stats["details"].append({
                    "name": f,
                    "tables": db_tables_count,
                    "records": db_records_count,
                    "size": os.path.getsize(path)
                })
                conn.close()
            except: pass
            
    return stats

def get_last_backup():
    if not os.path.exists(BACKUP_DIR): return "Nessuno"
    backups = [f for f in os.listdir(BACKUP_DIR) if f.endswith(".db")]
    if not backups: return "Nessuno"
    try:
        timestamps = sorted([f.split("_")[0] + "_" + f.split("_")[1] for f in backups], reverse=True)
        return timestamps[0] if timestamps else "Nessuno"
    except:
        return "Nessuno"

def main():
    print("\n" + "="*70)
    print(" SECONDBRAIN - DASHBOARD DI RIEPILOGO ".center(70, "="))
    print("="*70)
    
    stats = get_db_stats()
    last_backup = get_last_backup()
    
    # Carichiamo i settings per la soglia attuale
    threshold = 0.3
    if os.path.exists(SETTINGS_FILE):
        try:
            with open(SETTINGS_FILE, "r") as f:
                settings = json.load(f)
                threshold = settings.get("preferences", {}).get("default_threshold", 0.3)
        except: pass

    print(f"\n[DATABASES CORE] ({stats['total_dbs']})")
    print("-" * 65)
    print(f" {'Nome Database':<25} | {'Tabs':>4} | {'Recs':>5} | {'Peso':>10}")
    print("-" * 65)
    for db in sorted(stats["details"], key=lambda x: x['name']):
        print(f" {db['name']:<25} | {db['tables']:>4} | {db['records']:>5} | {get_size_format(db['size']):>10}")

    print(f"\n[CONNETTIVITÀ (UMLS)]")
    print(f" 🔗 Database Link:     {stats['total_links_dbs']}")
    print(f" 🤝 Associazioni:      {stats['total_associations']}")
    print(f" 🧠 Soglia Match:      {threshold}")
    print(f" 📈 Densità:           {stats['total_associations']/stats['total_records'] if stats['total_records'] > 0 else 0:.2f} links/record")
    
    print(f"\n[STATO DEL SISTEMA]")
    print(f" 📂 Record Totali:     {stats['total_records']}")
    print(f" 💾 Spazio su Disco:   {get_size_format(stats['db_sizes'])}")
    print(f" 🛡️ Ultimo Snapshot:   {last_backup}")
    print(f" 📅 Data Odierna:      {datetime.now().strftime('%d/%m/%Y %H:%M')}")
    
    print("\n" + "="*70)
    print(" Fine Report ".center(70, "="))
    print("="*70 + "\n")

if __name__ == "__main__":
    main()
