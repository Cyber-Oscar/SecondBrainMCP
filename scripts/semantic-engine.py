import sqlite3
import os
import json
import numpy as np
from datetime import datetime
import argparse

DB_DIR = "dbs"
VECTOR_DB = os.path.join(DB_DIR, "semantic_vectors.db")

# Un piccolo vocabolario semantico "pre-addestrato" per simulare un modello reale
SEMANTIC_DIMENSIONS = 50
np.random.seed(42)
VOCAB_MAP = {} 

def get_word_vector(word):
    """Ritorna un vettore deterministico per una parola."""
    word = word.lower().strip()
    if word not in VOCAB_MAP:
        state = np.random.get_state()
        seed = abs(hash(word)) % (2**32)
        np.random.seed(seed)
        VOCAB_MAP[word] = np.random.uniform(-1, 1, SEMANTIC_DIMENSIONS)
        np.random.set_state(state)
    return VOCAB_MAP[word]

def text_to_vector(text):
    """Converte un testo in un vettore medio (Mean Pooling)."""
    if not text: return np.zeros(SEMANTIC_DIMENSIONS)
    words = text.lower().replace(":", " ").replace("-", " ").replace("_", " ").split()
    if not words:
        return np.zeros(SEMANTIC_DIMENSIONS)
    
    vectors = [get_word_vector(w) for w in words]
    mean_vector = np.mean(vectors, axis=0)
    norm = np.linalg.norm(mean_vector)
    if norm > 0:
        mean_vector = mean_vector / norm
    return mean_vector

def ensure_vector_db():
    if not os.path.exists(DB_DIR):
        os.makedirs(DB_DIR)
    conn = sqlite3.connect(VECTOR_DB)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS embeddings (
            uri TEXT PRIMARY KEY,
            vector BLOB,
            last_updated TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()

def store_embedding(uri, vector):
    conn = sqlite3.connect(VECTOR_DB)
    cursor = conn.cursor()
    cursor.execute(
        "INSERT OR REPLACE INTO embeddings (uri, vector, last_updated) VALUES (?, ?, ?)",
        (uri, vector.tobytes(), datetime.now().isoformat())
    )
    conn.commit()
    conn.close()

def cosine_similarity(v1, v2):
    return np.dot(v1, v2)

def get_all_modular_records():
    records = []
    if not os.path.exists(DB_DIR): return records
    
    for f in os.listdir(DB_DIR):
        if f.endswith(".db") and "_link" not in f and f != "semantic_vectors.db" and f != "master_brain.db":
            db_name = f.replace(".db", "")
            try:
                conn = sqlite3.connect(os.path.join(DB_DIR, f))
                conn.row_factory = sqlite3.Row
                cursor = conn.cursor()
                tables = cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' AND name NOT LIKE '_metadata'").fetchall()
                for table in [t[0] for t in tables]:
                    cursor.execute(f"PRAGMA table_info('{table}')")
                    cols = [c[1].lower() for c in cursor.fetchall()]
                    # Supporta sia "Identity" che "identity"
                    if "identity" in cols:
                        cursor.execute(f"SELECT * FROM '{table}'")
                        for row in cursor.fetchall():
                            # Tenta di estrarre i campi per il testo dell'embedding
                            identity = row['Identity'] if 'Identity' in row.keys() else row['identity']
                            context = row['Context'] if 'Context' in row.keys() else (row['context'] if 'context' in row.keys() else "")
                            logic = row['Core Logic'] if 'Core Logic' in row.keys() else (row['core_logic'] if 'core_logic' in row.keys() else "")
                            
                            records.append({
                                "uri": f"{db_name}:{table}:{identity}",
                                "text": f"{identity} {context} {logic}"
                            })
                conn.close()
            except Exception as e:
                print(f"Errore in {f}: {e}")
    return records

def sync_all():
    print(f"\n[*] Avvio sincronizzazione semantica - {datetime.now().strftime('%H:%M:%S')}")
    ensure_vector_db()
    records = get_all_modular_records()
    print(f"[*] Indicizzazione di {len(records)} record atomici...")
    
    for rec in records:
        vector = text_to_vector(rec["text"])
        store_embedding(rec["uri"], vector)
    
    print(f"[+] Sincronizzazione completata alle {datetime.now().strftime('%H:%M:%S')}")

def search(query, top_k=5):
    ensure_vector_db()
    query_vec = text_to_vector(query)
    
    conn = sqlite3.connect(VECTOR_DB)
    cursor = conn.cursor()
    cursor.execute("SELECT uri, vector FROM embeddings")
    rows = cursor.fetchall()
    
    results = []
    for uri, vec_blob in rows:
        vec = np.frombuffer(vec_blob)
        if len(vec) != SEMANTIC_DIMENSIONS: continue
        score = cosine_similarity(query_vec, vec)
        results.append((uri, score))
    
    conn.close()
    results.sort(key=lambda x: x[1], reverse=True)
    return results[:top_k]

def main():
    parser = argparse.ArgumentParser(description="SecondBrain Semantic Engine.")
    parser.add_argument("action", choices=["sync", "search"], help="Azione da compiere.")
    parser.add_argument("--query", help="Testo da cercare semanticamente.")
    parser.add_argument("--top", type=int, default=5, help="Numero di risultati.")
    
    args = parser.parse_args()
    
    if args.action == "sync":
        sync_all()
    elif args.action == "search" and args.query:
        print(f"\n[*] Ricerca semantica per: '{args.query}'")
        results = search(args.query, top_k=args.top)
        print("-" * 65)
        print(f" {'Score':<7} | {'URI del Record'}")
        print("-" * 65)
        for uri, score in results:
            print(f" [{score:.4f}] | {uri}")
        print("-" * 65)

if __name__ == "__main__":
    main()
