import os
import yaml
import datetime
import argparse

# Configurazione
DB_DIR = "dbs"
REGISTRY_FILE = os.path.join("configs", "db-registry.yaml")

def get_db_files():
    """Scansione del file system per trovare i database."""
    dbs = {}
    if not os.path.exists(DB_DIR):
        return dbs
    
    for filename in os.listdir(DB_DIR):
        if filename.endswith(".db"):
            path = os.path.join(DB_DIR, filename)
            stats = os.stat(path)
            dbs[filename.replace(".db", "")] = {
                "path": path.replace("\\", "/"), # Normalizzazione percorsi
                "mtime": stats.st_mtime,
                "size": stats.st_size
            }
    return dbs

def load_registry():
    """Caricamento del registro YAML esistente."""
    if not os.path.exists(REGISTRY_FILE):
        return {"databases": {}}
    try:
        with open(REGISTRY_FILE, "r") as f:
            data = yaml.safe_load(f)
            if not data or "databases" not in data:
                return {"databases": {}}
            return data
    except Exception as e:
        print(f"Errore caricamento registro: {e}")
        return {"databases": {}}

def save_registry(data):
    """Salvataggio del registro YAML."""
    try:
        # Assicuriamoci che la directory esista
        os.makedirs(os.path.dirname(REGISTRY_FILE), exist_ok=True)
        
        with open(REGISTRY_FILE, "w") as f:
            yaml.dump(data, f, default_flow_style=False, sort_keys=True)
        print(f"Registro aggiornato salvato in: {REGISTRY_FILE}")
    except Exception as e:
        print(f"Errore salvataggio registro: {e}")

def sync_registry():
    """Logica di sincronizzazione principale."""
    print("Avvio sincronizzazione registro database...")
    
    # 1. Carica stato attuale
    fs_dbs = get_db_files()
    registry = load_registry()
    registry_dbs = registry["databases"]
    
    changes = 0
    
    # 2. Aggiungi/Aggiorna DB dal File System al Registro
    for db_name, fs_info in fs_dbs.items():
        is_new = db_name not in registry_dbs
        
        # Se è nuovo, lo aggiungiamo
        if is_new:
            print(f"[+] Nuovo DB rilevato: {db_name}")
            registry_dbs[db_name] = {
                "path": fs_info["path"],
                "status": "active",
                "last_seen": datetime.datetime.fromtimestamp(fs_info["mtime"]).isoformat(),
                "size_bytes": fs_info["size"]
            }
            changes += 1
        else:
            # Se esiste, aggiorniamo i metadati se il file è cambiato
            reg_entry = registry_dbs[db_name]
            
            # Controllo discrepanza timestamp (se il file è più recente del registro)
            # Nota: il registro potrebbe non avere il campo 'last_seen' se vecchio formato
            last_seen_str = reg_entry.get("last_seen", "")
            
            needs_update = False
            try:
                # Confronto grezzo o basato su size
                if reg_entry.get("size_bytes") != fs_info["size"]:
                    needs_update = True
                
                # Se vogliamo essere precisi col tempo:
                # fs_time = datetime.datetime.fromtimestamp(fs_info["mtime"])
                # reg_time = datetime.datetime.fromisoformat(last_seen_str)
                # if fs_time > reg_time: needs_update = True
            except:
                needs_update = True # Se fallisce il parsing, aggiorniamo per sicurezza
            
            if needs_update:
                print(f"[*] Aggiornamento metadati per: {db_name}")
                registry_dbs[db_name]["path"] = fs_info["path"] # In caso di spostamento
                registry_dbs[db_name]["last_seen"] = datetime.datetime.fromtimestamp(fs_info["mtime"]).isoformat()
                registry_dbs[db_name]["size_bytes"] = fs_info["size"]
                changes += 1

    # 3. Rimuovi DB orfani (presenti nel registro ma non su disco)
    # Creiamo una lista delle chiavi da rimuovere per evitare errori durante l'iterazione
    to_remove = []
    for db_name in registry_dbs:
        if db_name not in fs_dbs:
            # Opzione: marcare come "missing" invece di cancellare?
            # Per ora, seguendo la logica di sincronizzazione, se il file non c'è, lo rimuoviamo dal registro attivo.
            print(f"[-] DB non trovato su disco, rimozione dal registro: {db_name}")
            to_remove.append(db_name)
    
    for db_name in to_remove:
        del registry_dbs[db_name]
        changes += 1

    # 4. Salva se ci sono modifiche
    if changes > 0:
        save_registry(registry)
        print(f"Sincronizzazione completata. {changes} modifiche applicate.")
    else:
        print("Registro già sincronizzato.")

if __name__ == "__main__":
    sync_registry()
