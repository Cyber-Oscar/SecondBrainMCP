import os
import re
import json
import sqlite3
import yaml
from datetime import datetime
import argparse

DB_DIR = "dbs"

def parse_md(file_path):
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()

    # Estrazione Frontmatter YAML
    frontmatter = {}
    remaining_content = content
    if content.startswith('---'):
        parts = content.split('---', 2)
        if len(parts) >= 3:
            try:
                frontmatter = yaml.safe_load(parts[1])
                remaining_content = parts[2]
            except Exception as e:
                print(f"Errore parsing YAML in {file_path}: {e}")

    # Estrazione Identity (Titolo H1 o nome file)
    h1_match = re.search(r'^#\s+(.+)$', remaining_content, re.MULTILINE)
    identity = h1_match.group(1).strip() if h1_match else os.path.basename(file_path).replace('.md', '')

    # Estrazione Backlinks [[Link]]
    backlinks = re.findall(r'\[\[(.+?)\]\]', remaining_content)

    # Divisione in sezioni per colonne modulari
    sections = {
        "Context": frontmatter.get('context', 'general:imported'),
        "Core Logic": "",
        "Constraints": frontmatter.get('constraints', 'Nessuno'),
        "Payload": frontmatter.get('payload', {})
    }

    # Logica di cattura sezioni (H2)
    # Cerchiamo blocchi di codice come Core Logic se non diversamente specificato
    code_blocks = re.findall(r'```(?:\w+)?\n(.*?)\n```', remaining_content, re.DOTALL)
    if code_blocks:
        sections["Core Logic"] = code_blocks[0].strip()
    else:
        # Altrimenti prendiamo i primi 200 caratteri dopo il titolo
        sections["Core Logic"] = remaining_content.replace(f"# {identity}", "").strip()[:500]

    # Pulizia Payload
    if isinstance(sections["Payload"], str):
        try:
            sections["Payload"] = json.loads(sections["Payload"])
        except:
            sections["Payload"] = {"raw_info": sections["Payload"]}
    
    sections["Payload"]["source_file"] = file_path
    sections["Payload"]["last_updated"] = datetime.now().isoformat()
    sections["Payload"]["tags"] = frontmatter.get('tags', [])

    return {
        "Identity": identity,
        "Context": sections["Context"],
        "Core Logic": sections["Core Logic"],
        "Constraints": sections["Constraints"],
        "Payload": json.dumps(sections["Payload"]),
        "links": backlinks
    }

def inject_to_db(db_name, table_name, data):
    db_path = os.path.join(DB_DIR, f"{db_name}.db")
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    cursor.execute(f"""
        CREATE TABLE IF NOT EXISTS {table_name} (
            Identity TEXT PRIMARY KEY,
            Context TEXT,
            'Core Logic' TEXT,
            Constraints TEXT,
            Payload TEXT
        )
    """)
    
    cursor.execute(f"INSERT OR REPLACE INTO {table_name} VALUES (?, ?, ?, ?, ?)", 
                   (data["Identity"], data["Context"], data["Core Logic"], data["Constraints"], data["Payload"]))
    
    conn.commit()
    conn.close()
    print(f"[+] Record '{data['Identity']}' importato in {db_name}:{table_name}")

def create_manual_links(source_db, source_id, links):
    # Per ogni [[Link]] trovato, proviamo a creare un'associazione UMLS
    link_db_path = os.path.join(DB_DIR, f"{source_db}_link.db")
    conn = sqlite3.connect(link_db_path)
    cursor = conn.cursor()
    
    # Assicuriamoci che la tabella esista
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS associations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            concept TEXT NOT NULL,
            argument TEXT NOT NULL,
            metadata TEXT NOT NULL
        )
    """)
    
    for target in links:
        metadata = json.dumps({
            "verb": "riferisce_a",
            "weight": 0.5,
            "hits": 0,
            "last_accessed": datetime.now().isoformat()
        })
        # Nota: Qui l'URI di destinazione è parziale perché non sappiamo ancora dove finirà la nota target
        # L'Auto-Linker risolverà la connessione precisa in seguito
        cursor.execute("""
            INSERT INTO associations (concept, argument, metadata) 
            VALUES (?, ?, ?)
        """, (f"{source_db}:notes:{source_id}", f"unknown:notes:{target}", metadata))
    
    conn.commit()
    conn.close()

def main():
    parser = argparse.ArgumentParser(description="Markdown to SecondBrain Importer.")
    parser.add_argument("path", help="File MD o cartella da importare.")
    parser.add_argument("--db", default="notes", help="Database di destinazione.")
    
    args = parser.parse_args()

    if os.path.isfile(args.path):
        files = [args.path]
    else:
        files = [os.path.join(args.path, f) for f in os.listdir(args.path) if f.endswith('.md')]

    for f in files:
        data = parse_md(f)
        inject_to_db(args.db, "imported_notes", data)
        if data["links"]:
            create_manual_links(args.db, data["Identity"], data["links"])

if __name__ == "__main__":
    main()
