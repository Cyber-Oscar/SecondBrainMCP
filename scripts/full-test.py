import sqlite3
import os
import subprocess
import json

DB_DIR = "dbs"

def seed(db_name, table, identity, context, logic):
    db_path = os.path.join(DB_DIR, db_name)
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute(f"CREATE TABLE IF NOT EXISTS {table} (Identity TEXT, Context TEXT, 'Core Logic' TEXT, Constraints TEXT, Payload TEXT);")
    cursor.execute(f"INSERT INTO {table} VALUES (?, ?, ?, ?, ?);", 
                   (identity, context, logic, "Ambiente aerobico", '{"type": "science_test"}'))
    conn.commit()
    conn.close()
    print(f"[*] Inserito: {db_name}:{table} -> {identity}")

def run_test():
    print("\n[STEP 1] Inserimento dati correlati in DB diversi...")
    # Inseriamo due concetti che parlano di fotosintesi in due database diversi
    seed("biologia.db", "cellule", "Cloroplasti", "bio:botanica:organelli", "Contiene la clorofilla per la fotosintesi.")
    seed("scienza.db", "processi", "Fotosintesi", "sci:bio:reazioni", "Processo di conversione energetica tramite luce.")

    print("\n[STEP 2] Esecuzione dell'Auto-Linker (Neurogenesi)...")
    result = subprocess.run(["python", "scripts/auto-linker.py"], capture_output=True, text=True)
    print(result.stdout)

    print("\n[STEP 3] Verifica dei link UMLS creati...")
    link_db_path = os.path.join(DB_DIR, "biologia_link.db")
    if os.path.exists(link_db_path):
        conn = sqlite3.connect(link_db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT concept, argument, metadata FROM associations WHERE concept LIKE '%Cloroplasti%'")
        rows = cursor.fetchall()
        
        if rows:
            print(f"--- TROVATI {len(rows)} LINK ---")
            for row in rows:
                meta = json.loads(row[2])
                print(f"SORGENTE: {row[0]}")
                print(f"DESTINAZIONE: {row[1]}")
                print(f"TIPO: {meta.get('verb')}")
                print(f"PESO: {meta.get('weight')}")
                print("-" * 30)
        else:
            print("Nessun link trovato. Verifica i criteri di matching.")
        conn.close()
    else:
        print("Errore: biologia_link.db non creato.")

if __name__ == "__main__":
    run_test()
