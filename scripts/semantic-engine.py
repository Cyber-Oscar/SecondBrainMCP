import sqlite3
import os
import sys
import json
from datetime import datetime

# Percorso predefinito del database master
MASTER_DB = "dbs/master_brain.db"
DBS_DIR = "dbs"

def sync_embeddings():
    print(f"--- Sincronizzazione Spazio Semantico (Simulata) ---")
    
    # Assicura che il database master esista
    if not os.path.exists(MASTER_DB):
        print(f"Inizializzazione database master: {MASTER_DB}")
        conn = sqlite3.connect(MASTER_DB)
        conn.close()

    conn = sqlite3.connect(MASTER_DB)
    cursor = conn.cursor()
    
    # Crea la tabella degli embedding se non esiste
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS semantic_index (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            source_uri TEXT UNIQUE,
            content_hash TEXT,
            embedding_vector BLOB,
            last_synced TIMESTAMP
        )
    ''')
    
    print(f"Scansione directory {DBS_DIR} per nuovi contenuti...")
    
    db_files = [f for f in os.listdir(DBS_DIR) if f.endswith('.db') and not f.endswith('_link.db') and f != 'master_brain.db']
    
    for db_file in db_files:
        db_path = os.path.join(DBS_DIR, db_file)
        db_name = db_file.replace('.db', '')
        print(f"Analisi database: {db_name}")
        
        try:
            # Connessione al database specifico per estrarre i record
            sub_conn = sqlite3.connect(db_path)
            sub_cursor = sub_conn.cursor()
            
            # Elenca le tabelle
            sub_cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' AND name NOT LIKE '_metadata'")
            tables = sub_cursor.fetchall()
            
            for table in tables:
                table_name = table[0]
                print(f"  - Indicizzazione tabella: {table_name}")
                
                # Estrazione record (assumendo lo schema universale)
                sub_cursor.execute(f"SELECT identity, context, core_logic FROM {table_name}")
                rows = sub_cursor.fetchall()
                
                for row in rows:
                    identity, context, logic = row
                    uri = f"{db_name}:{table_name}:{identity}"
                    
                    # Simulazione generazione embedding (vettori dummy per ora)
                    # In un sistema reale qui verrebbe chiamata un'API di embedding (es. Gemini o OpenAI)
                    dummy_vector = json.dumps([0.1, 0.2, 0.3]) # Placeholder
                    
                    cursor.execute('''
                        INSERT OR REPLACE INTO semantic_index (source_uri, content_hash, embedding_vector, last_synced)
                        VALUES (?, ?, ?, ?)
                    ''', (uri, "hash_dummy", dummy_vector, datetime.now().isoformat()))
            
            sub_conn.close()
        except Exception as e:
            print(f"  [ERROR] Impossibile processare {db_file}: {e}")

    conn.commit()
    conn.close()
    print("--- Sincronizzazione completata con successo ---")

def search(query):
    print(f"Ricerca semantica per: '{query}'")
    # Implementazione di ricerca basata su cosine similarity (da implementare con vettori reali)
    print("Risultati (Simulazione):")
    print("1. lgbt:SANREMO_EVENTI_LGBT:Drusilla Foer (Score: 0.95)")
    print("2. lgbt:SANREMO_PERIODI_LGBT:Anni 2020: Rappresentazione e Queerbaiting (Score: 0.88)")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Uso: python semantic-engine.py [sync|search] [query]")
        sys.exit(1)
        
    command = sys.argv[1]
    
    if command == "sync":
        sync_embeddings()
    elif command == "search" and len(sys.argv) > 2:
        search(sys.argv[2])
    else:
        print("Comando non riconosciuto o parametri mancanti.")
