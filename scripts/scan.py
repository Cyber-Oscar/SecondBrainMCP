import sqlite3
import os
import json
import argparse

DB_DIR = "dbs"

def scan_databases(query=None):
    results = {
        "databases_found": 0,
        "tables_found": 0,
        "matches": []
    }
    
    if not os.path.exists(DB_DIR):
        return results

    db_files = [f for f in os.listdir(DB_DIR) if f.endswith('.db') and not f.endswith('_link.db') and f != 'semantic_vectors.db']
    results["databases_found"] = len(db_files)

    for f in db_files:
        db_path = os.path.join(DB_DIR, f)
        db_name = f.replace(".db", "")
        try:
            conn = sqlite3.connect(db_path)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            # Trova tutte le tabelle
            tables = cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' AND name NOT LIKE '_metadata'").fetchall()
            results["tables_found"] += len(tables)
            
            for table_row in tables:
                table_name = table_row[0]
                
                # Se c'è una query, cerca nei record
                if query:
                    # Verifica colonne disponibili
                    cursor.execute(f"PRAGMA table_info('{table_name}')")
                    cols = [c[1].lower() for c in cursor.fetchall()]
                    
                    search_cols = [c for c in cols if c in ["identity", "context", "core logic", "core_logic", "payload"]]
                    if not search_cols: continue
                    
                    # Costruisci query di ricerca dinamica
                    where_clauses = [f'"{col}" LIKE ?' for col in search_cols]
                    sql = f"SELECT * FROM '{table_name}' WHERE {' OR '.join(where_clauses)}"
                    params = [f"%{query}%"] * len(search_cols)
                    
                    cursor.execute(sql, params)
                    rows = cursor.fetchall()
                    for row in rows:
                        results["matches"].append({
                            "db": db_name,
                            "table": table_name,
                            "uri": f"{db_name}:{table_name}:{row[0] if len(row)>0 else 'unknown'}",
                            "data": dict(row)
                        })
                else:
                    # Altrimenti elenca solo le tabelle come "potenziali"
                    results["matches"].append({
                        "db": db_name,
                        "table": table_name,
                        "type": "table_entry"
                    })
            conn.close()
        except: pass
        
    return results

def main():
    parser = argparse.ArgumentParser(description="Scout per la scoperta di dati nel SecondBrain.")
    parser.add_argument("query", nargs="?", help="Termine di ricerca opzionale.")
    args = parser.parse_args()
    
    print(f"\n[*] Avvio scansione prateria...")
    if args.query:
        print(f"[*] Ricerca termine: '{args.query}'")
    
    report = scan_databases(args.query)
    
    print("-" * 50)
    print(f" Database setacciati: {report['databases_found']}")
    print(f" Tabelle analizzate:  {report['tables_found']}")
    print(f" Corrispondenze:      {len(report['matches'])}")
    print("-" * 50)
    
    if report['matches']:
        for m in report['matches'][:15]: # Limitiamo l'output
            if "data" in m:
                print(f" [{m['db']}:{m['table']}] -> {m['data'].get('Identity', m['data'].get('identity', '???'))}")
            else:
                print(f" [TABELLA] {m['db']}:{m['table']}")
        if len(report['matches']) > 15:
            print(f"... e altri {len(report['matches']) - 15} risultati.")
    else:
        print("[!] Nessuna traccia trovata.")
    print("-" * 50 + "\n")

if __name__ == "__main__":
    main()
