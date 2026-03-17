import sqlite3
import os
import json
import argparse

DB_DIR = "dbs"

def query_table(db_name, table_name, query_filter=None):
    db_path = os.path.join(DB_DIR, f"{db_name}.db")
    if not os.path.exists(db_path):
        return {"error": f"Database {db_name} non trovato."}

    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    results = []
    try:
        sql = f"SELECT * FROM '{table_name}'"
        if query_filter:
            sql += f" WHERE {query_filter}"
        sql += " LIMIT 10"
        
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
        sql = "SELECT * FROM associations"
        if uri_filter:
            sql += f" WHERE concept LIKE '%{uri_filter}%' OR argument LIKE '%{uri_filter}%'"
        
        cursor.execute(sql)
        rows = cursor.fetchall()
        for row in rows:
            links.append({
                "concept": row["concept"],
                "argument": row["argument"],
                "metadata": json.loads(row["metadata"])
            })
    except (sqlite3.Error, json.JSONDecodeError):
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
                db_name, table_name = t_entry.split(":")
                data = query_table(db_name, table_name)
                links = get_links(db_name, t_entry)
                
                output["results"].append({
                    "source": t_entry,
                    "data": data
                })
                output["relevant_links"].extend(links)

    print(json.dumps(output, indent=2))

if __name__ == "__main__":
    main()
