import sqlite3
import os
import json
import argparse
import re

DB_DIR = "dbs"

def sanitize_identifier(name):
    """Permette solo caratteri alfanumerici e underscore per nomi tabelle/colonne."""
    return re.sub(r'[^a-zA-Z0-9_]', '', name)

def query_table(db_name, table_name, query_filter=None):
    db_path = os.path.join(DB_DIR, f"{db_name}.db")
    if not os.path.exists(db_path):
        return {"error": f"Database {db_name} non trovato."}

    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    # Sanitizzazione rigorosa del nome tabella
    safe_table = sanitize_identifier(table_name)
    
    results = []
    try:
        # Costruiamo la query con l'identificatore pulito
        sql = f'SELECT * FROM "{safe_table}" LIMIT 10'
        
        # nosemgrep: python.lang.security.audit.formatted-sql-query.formatted-sql-query, python.sqlalchemy.security.sqlalchemy-execute-raw-query.sqlalchemy-execute-raw-query
        cursor.execute(sql)
        rows = cursor.fetchall()
        for row in rows:
            results.append(dict(row))
    except Exception as e:
        return {"error": str(e)}
    finally:
        conn.close()
    return results

def get_links(db_name, uri_filter=None):
    link_db_path = os.path.join(DB_DIR, f"{db_name}_link.db")
    if not os.path.exists(link_db_path):
        return []

    conn = sqlite3.connect(link_db_path)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    links = []
    try:
        if uri_filter:
            # Parametrizzazione corretta dei valori (non identificatori)
            sql = "SELECT * FROM associations WHERE concept LIKE ? OR argument LIKE ?"
            params = (f"%{uri_filter}%", f"%{uri_filter}%")
            cursor.execute(sql, params)
        else:
            sql = "SELECT * FROM associations"
            cursor.execute(sql)
            
        rows = cursor.fetchall()
        for row in rows:
            links.append({
                "concept": row["concept"],
                "argument": row["argument"],
                "metadata": json.loads(row["metadata"])
            })
    except (sqlite3.Error, json.JSONDecodeError, KeyError):
        pass
    finally:
        conn.close()
    return links

def main():
    parser = argparse.ArgumentParser(description="Motore di ricerca per Ask Natural Language.")
    parser.add_argument("query", help="La domanda o i termini di ricerca.")
    parser.add_argument("--tables", help="Lista di tabelle formato db:tabella separate da virgola.")
    
    args = parser.parse_args()
    
    output = {
        "search_query": args.query,
        "results": [],
        "relevant_links": []
    }

    if args.tables:
        table_list = [t.strip() for t in args.tables.split(",")]
        for t_entry in table_list:
            if ":" in t_entry:
                try:
                    db_name, table_name = t_entry.split(":")
                    data = query_table(db_name, table_name)
                    links = get_links(db_name, t_entry)
                    
                    output["results"].append({
                        "source": t_entry,
                        "data": data
                    })
                    output["relevant_links"].extend(links)
                except ValueError:
                    continue

    print(json.dumps(output, indent=2))

if __name__ == "__main__":
    main()
