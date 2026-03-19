import sqlite3
import os
import json
import argparse
import re
from datetime import datetime
from itertools import combinations

# Configurazione percorsi
DB_DIR = "dbs"
LINK_SUFFIX = "_link.db"
REQUIRED_COLUMNS = ["Identity", "Context", "Core Logic", "Constraints", "Payload"]

def sanitize_identifier(name):
    """Permette solo caratteri alfanumerici e underscore per nomi tabelle/colonne."""
    return re.sub(r'[^a-zA-Z0-9_]', '', name)

def get_databases(include=None, exclude=None):
    """Ritorna la lista dei database validi con filtri di inclusione/esclusione."""
    if not os.path.exists(DB_DIR):
        return []
    dbs = [f for f in os.listdir(DB_DIR) if f.endswith(".db") and not f.endswith(LINK_SUFFIX) and f != "master_brain.db"]
    
    # Pulizia nomi (rimozione .db per il confronto)
    db_names = {f: f.replace(".db", "") for f in dbs}
    
    filtered_dbs = []
    
    # Liste di inclusione/esclusione (split per virgola)
    include_list = [i.strip() for i in include.split(",")] if include else []
    exclude_list = [e.strip() for e in exclude.split(",")] if exclude else []

    for filename, name in db_names.items():
        # Se c'è una lista di inclusione, il DB deve essere presente
        if include_list and name not in include_list:
            continue
        # Se c'è una lista di esclusione, il DB non deve essere presente
        if exclude_list and name in exclude_list:
            continue
        
        filtered_dbs.append(os.path.join(DB_DIR, filename))
    
    return filtered_dbs

def get_tables_with_schema(db_path):
    """Identifica le tabelle che seguono lo Universal Modular Table Schema."""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    valid_tables = []
    
    try:
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = [t[0] for t in cursor.fetchall()]
        
        for table in tables:
            safe_table = sanitize_identifier(table)
            # nosemgrep: python.lang.security.audit.formatted-sql-query.formatted-sql-query, python.sqlalchemy.security.sqlalchemy-execute-raw-query.sqlalchemy-execute-raw-query
            cursor.execute(f"PRAGMA table_info('{safe_table}');")
            columns = [col[1] for col in cursor.fetchall()]
            if all(c in columns for c in REQUIRED_COLUMNS):
                valid_tables.append(table)
    except sqlite3.Error as e:
        print(f"Errore nella scansione di {db_path}: {e}")
    finally:
        conn.close()
    return valid_tables

def fetch_all_records(include=None, exclude=None):
    """Estrae tutti i record dai database selezionati."""
    all_records = []
    target_dbs = get_databases(include, exclude)
    
    if not target_dbs:
        print("Nessun database corrispondente ai filtri trovati.")
        return []

    print(f"Scansione database: {[os.path.basename(d) for d in target_dbs]}")

    for db_path in target_dbs:
        db_name = os.path.basename(db_path).replace(".db", "")
        tables = get_tables_with_schema(db_path)
        
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        for table in tables:
            try:
                safe_table = sanitize_identifier(table)
                # nosemgrep: python.lang.security.audit.formatted-sql-query.formatted-sql-query, python.sqlalchemy.security.sqlalchemy-execute-raw-query.sqlalchemy-execute-raw-query
                cursor.execute(f'SELECT rowid, * FROM "{safe_table}"')
                rows = cursor.fetchall()
                for row in rows:
                    record = {
                        "uri": f"{db_name}:{table}:{row['rowid']}",
                        "db": db_name,
                        "identity": str(row["Identity"]),
                        "context": str(row["Context"]),
                        "core_logic": str(row["Core Logic"])
                    }
                    all_records.append(record)
            except Exception as e:
                print(f"Errore nel fetch dei record da {db_name}:{table}: {e}")
        conn.close()
    return all_records

def calculate_similarity(rec1, rec2, threshold=0.3):
    """Calcola un peso basato sulla sovrapposizione di Identity, Context e Core Logic."""
    score = 0.0
    verb = "associato_a"
    
    def tokenize(text):
        return set(text.lower().replace(":", " ").replace("-", " ").replace(".", " ").replace(",", " ").split())

    id1, id2 = tokenize(rec1["identity"]), tokenize(rec2["identity"])
    ctx1, ctx2 = tokenize(rec1["context"]), tokenize(rec2["context"])
    log1, log2 = tokenize(rec1["core_logic"]), tokenize(rec2["core_logic"])

    if id1.intersection(id2):
        score += 0.4
        verb = "correlato_a"
    if ctx1.intersection(ctx2):
        score += 0.3
        verb = "stesso_dominio"
    if len(log1.intersection(log2)) >= 1:
        score += 0.3
        verb = "implementa_simile"

    return min(score, 1.0), verb

def ensure_link_db(db_name):
    """Assicura l'esistenza del database di collegamento."""
    link_db_path = os.path.join(DB_DIR, f"{db_name}{LINK_SUFFIX}")
    conn = sqlite3.connect(link_db_path)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS associations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            concept TEXT NOT NULL,
            argument TEXT NOT NULL,
            metadata TEXT NOT NULL
        );
    """)
    conn.commit()
    conn.close()
    return link_db_path

def inject_link(rec1, rec2, weight, verb):
    """Inserisce il link nel database di collegamento."""
    link_db_path = ensure_link_db(rec1["db"])
    metadata = {
        "verb": verb,
        "hits": 0,
        "last_accessed": datetime.now().isoformat(),
        "weight": weight
    }
    conn = sqlite3.connect(link_db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM associations WHERE concept = ? AND argument = ?", (rec1["uri"], rec2["uri"]))
    if not cursor.fetchone():
        cursor.execute(
            "INSERT INTO associations (concept, argument, metadata) VALUES (?, ?, ?)",
            (rec1["uri"], rec2["uri"], json.dumps(metadata))
        )
        print(f"Link: {rec1['uri']} -> {rec2['uri']} ({verb})")
    conn.commit()
    conn.close()

def main():
    parser = argparse.ArgumentParser(description="SecondBrain Auto-Linker con granularità.")
    parser.add_argument("--include", help="Database da includere (nomi separati da virgola).")
    parser.add_argument("--exclude", help="Database da escludere (nomi separati da virgola).")
    parser.add_argument("--threshold", type=float, default=0.3, help="Soglia minima di matching (0.0 - 1.0).")
    
    args = parser.parse_args()

    print("Inizio scansione per Auto-Linking...")
    records = fetch_all_records(include=args.include, exclude=args.exclude)
    print(f"Trovati {len(records)} record atomici.")
    
    links_count = 0
    for rec1, rec2 in combinations(records, 2):
        if rec1["uri"] == rec2["uri"]:
            continue
            
        weight, verb = calculate_similarity(rec1, rec2, threshold=args.threshold)
        
        if weight >= args.threshold: 
            inject_link(rec1, rec2, weight, verb)
            inject_link(rec2, rec1, weight, verb)
            links_count += 1
            
    print(f"Sincronizzazione completata. Creati {links_count} nuovi link associativi.")

if __name__ == "__main__":
    main()
