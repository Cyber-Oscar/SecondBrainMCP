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

    frontmatter = {}
    remaining_content = content
    if content.startswith('---'):
        parts = content.split('---', 2)
        if len(parts) >= 3:
            try:
                frontmatter = yaml.safe_load(parts[1])
                remaining_content = parts[2]
            except: pass

    h1_match = re.search(r'^#\s+(.+)$', remaining_content, re.MULTILINE)
    identity = h1_match.group(1).strip() if h1_match else os.path.basename(file_path).replace('.md', '')
    backlinks = re.findall(r'\[\[(.+?)\]\]', remaining_content)

    return {
        "Identity": identity,
        "Context": frontmatter.get('context', 'general'),
        "Core Logic": remaining_content[:500],
        "Constraints": frontmatter.get('constraints', 'Nessuno'),
        "Payload": json.dumps({"source": file_path}),
        "links": backlinks
    }

def inject_to_db(db_name, table_name, data):
    db_path = os.path.join(DB_DIR, f"{db_name}.db")
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute(f"CREATE TABLE IF NOT EXISTS {table_name} (Identity TEXT PRIMARY KEY, Context TEXT, 'Core Logic' TEXT, Constraints TEXT, Payload TEXT)")
    cursor.execute(f"INSERT OR REPLACE INTO {table_name} VALUES (?, ?, ?, ?, ?)", (data["Identity"], data["Context"], data["Core Logic"], data["Constraints"], data["Payload"]))
    conn.commit()
    conn.close()

def create_manual_links(source_db, source_id, links):
    link_db_path = os.path.join(DB_DIR, f"{source_db}_link.db")
    conn = sqlite3.connect(link_db_path)
    cursor = conn.cursor()
    cursor.execute("CREATE TABLE IF NOT EXISTS associations (id INTEGER PRIMARY KEY AUTOINCREMENT, concept TEXT, argument TEXT, metadata TEXT)")
    for target in links:
        metadata = json.dumps({"verb": "riferisce_a", "hits": 0, "last_accessed": datetime.now().isoformat()})
        cursor.execute("INSERT INTO associations (concept, argument, metadata) VALUES (?, ?, ?)", (f"{source_db}:notes:{source_id}", f"unknown:notes:{target}", metadata))
    conn.commit()
    conn.close()

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("path")
    parser.add_argument("--db", default="notes")
    args = parser.parse_args()
    data = parse_md(args.path)
    inject_to_db(args.db, "imported_notes", data)
    if data["links"]: create_manual_links(args.db, data["Identity"], data["links"])

if __name__ == "__main__":
    main()
