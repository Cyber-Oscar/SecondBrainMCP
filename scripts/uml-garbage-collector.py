import sqlite3
import os
import json
import re
from datetime import datetime

DBS_DIR = "dbs"

def sanitize_identifier(name):
    """Permette solo caratteri alfanumerici e underscore per nomi tabelle/colonne."""
    return re.sub(r'[^a-zA-Z0-9_]', '', name)

def parse_uri(uri):
    # Formato standard UMLS: db_name:table_name:identity
    parts = uri.split(':')
    if len(parts) >= 3:
        return parts[0], parts[1], ":".join(parts[2:])
    return None, None, None

def check_record_exists(db_name, table_name, identity):
    if db_name == "unknown":
        return False
        
    db_path = os.path.join(DBS_DIR, f"{db_name}.db")
    if not os.path.exists(db_path):
        return False
        
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        safe_table = sanitize_identifier(table_name)
        
        query = f'SELECT 1 FROM "{safe_table}" WHERE identity = ? LIMIT 1'
        # nosemgrep: python.lang.security.audit.formatted-sql-query.formatted-sql-query, python.sqlalchemy.security.sqlalchemy-execute-raw-query.sqlalchemy-execute-raw-query
        cursor.execute(query, (identity,))
        exists = cursor.fetchone() is not None
        conn.close()
        return exists
    except:
        return False

def collect_garbage():
    print("="*60)
    print(f" UML GARBAGE COLLECTOR - AVVIO MANUTENZIONE: {datetime.now()}")
    print("="*60)
    
    if not os.path.exists(DBS_DIR):
        print(f"[ERROR] Directory {DBS_DIR} non trovata.")
        return

    link_dbs = [f for f in os.listdir(DBS_DIR) if f.endswith('_link.db')]
    
    stats = {
        "scanned": 0,
        "broken_removed": 0,
        "duplicates_removed": 0,
        "healed": 0
    }

    for ldb in link_dbs:
        ldb_path = os.path.join(DBS_DIR, ldb)
        print(f"\nAnalisi database collegamenti: {ldb}")
        
        conn = sqlite3.connect(ldb_path)
        cursor = conn.cursor()
        
        # 1. Rimozione Duplicati (Stessa sorgente, stessa destinazione)
        cursor.execute("""
            DELETE FROM associations 
            WHERE id NOT IN (
                SELECT MIN(id) 
                FROM associations 
                GROUP BY concept, argument
            )
        """)
        stats["duplicates_removed"] += conn.total_changes
        
        # 2. Scansione per link rotti o da riparare
        cursor.execute("SELECT id, concept, argument FROM associations")
        links = cursor.fetchall()
        
        ids_to_remove = []
        
        for row in links:
            l_id, concept, argument = row
            stats["scanned"] += 1
            
            c_db, c_tab, c_id = parse_uri(concept)
            a_db, a_tab, a_id = parse_uri(argument)
            
            # Verifica sorgente (concept)
            if c_db and not check_record_exists(c_db, c_tab, c_id):
                print(f"  [!] Sorgente inesistente: {concept} -> Segnato per rimozione.")
                ids_to_remove.append(l_id)
                continue
                
            # Verifica destinazione (argument)
            if a_db == "unknown":
                # Tenta riparazione (Heal) scansionando tutti i database core
                print(f"  [*] Tentativo riparazione per orfano: {argument}...")
                found = False
                core_dbs = [f for f in os.listdir(DBS_DIR) if f.endswith('.db') and not f.endswith('_link.db')]
                for cdb in core_dbs:
                    cdb_name = cdb.replace('.db', '')
                    try:
                        temp_conn = sqlite3.connect(os.path.join(DBS_DIR, cdb))
                        t_cursor = temp_conn.cursor()
                        t_cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")
                        tables = t_cursor.fetchall()
                        for t in tables:
                            if check_record_exists(cdb_name, t[0], a_id):
                                new_uri = f"{cdb_name}:{t[0]}:{a_id}"
                                cursor.execute("UPDATE associations SET argument = ? WHERE id = ?", (new_uri, l_id))
                                print(f"    [+] RIPARATO: {argument} -> {new_uri}")
                                stats["healed"] += 1
                                found = True
                                break
                        temp_conn.close()
                        if found: break
                    except: continue
                
                if not found:
                    print(f"    [?] Destinazione non ancora risolta per: {a_id}")
            elif a_db:
                if not check_record_exists(a_db, a_tab, a_id):
                    print(f"  [!] Destinazione inesistente: {argument} -> Segnato per rimozione.")
                    ids_to_remove.append(l_id)

        # 3. Esecuzione rimozioni
        for r_id in ids_to_remove:
            cursor.execute("DELETE FROM associations WHERE id = ?", (r_id,))
            stats["broken_removed"] += 1
            
        conn.commit()
        conn.close()

    print("\n" + "="*60)
    print(" REPORT MANUTENZIONE UMLS")
    print(f" Link Scansionati: {stats['scanned']}")
    print(f" Link Rotti Rimossi: {stats['broken_removed']}")
    print(f" Duplicati Rimossi: {stats['duplicates_removed']}")
    print(f" Link Riparati (Healed): {stats['healed']}")
    print("="*60)

if __name__ == "__main__":
    collect_garbage()
