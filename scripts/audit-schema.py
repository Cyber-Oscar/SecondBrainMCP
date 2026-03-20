import sqlite3
import os

DB_DIR = "dbs"
REQUIRED = ["identity", "context", "core logic", "constraints", "payload"]

def audit():
    print("\n" + "="*70)
    print(" AUDIT DELLO SCHEMA MODULARE UNIVERSALE ".center(70, "="))
    print("="*70)
    
    if not os.path.exists(DB_DIR):
        print("[!] Cartella dbs/ non trovata.")
        return

    db_files = [f for f in os.listdir(DB_DIR) if f.endswith('.db') and not f.endswith('_link.db') and f != 'semantic_vectors.db' and f != 'master_brain.db']
    
    for db_file in sorted(db_files):
        db_path = os.path.join(DB_DIR, db_file)
        db_name = db_file.replace('.db', '')
        
        try:
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()
            tables = cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' AND name NOT LIKE '_metadata'").fetchall()
            
            for table_row in tables:
                table_name = table_row[0]
                cursor.execute(f"PRAGMA table_info('{table_name}')")
                cols = [c[1].lower().replace("_", " ") for c in cursor.fetchall()]
                
                missing = [r for r in REQUIRED if r not in cols]
                
                if missing:
                    print(f" [❌ REBEL]  {db_name:<15} | Tab: {table_name:<20} | Mancano: {', '.join(missing)}")
                else:
                    print(f" [✅ OK]     {db_name:<15} | Tab: {table_name:<20} | Schema conforme")
            conn.close()
        except Exception as e:
            print(f" [⚠️ ERROR]  {db_name:<15} | Errore: {e}")

    print("="*70 + "\n")

if __name__ == "__main__":
    audit()
