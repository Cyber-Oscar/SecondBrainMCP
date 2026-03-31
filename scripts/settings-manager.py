import json
import os
import argparse

# Percorso relativo alla radice del progetto
SETTINGS_FILE = os.path.join("configs", "brain_settings.json")

DEFAULT_SETTINGS = {
    "paths": {
        "dbs": "dbs",
        "backups": "backups",
        "scripts": "scripts",
        "logs": "logs"
    },
    "preferences": {
        "auto_sync_before_ask": True,
        "show_status_before_op": False,
        "default_threshold": 0.3,
        "backup_retention_days": 30
    }
}

def ensure_settings():
    if not os.path.exists("configs"):
        os.makedirs("configs")
    if not os.path.exists(SETTINGS_FILE):
        with open(SETTINGS_FILE, "w") as f:
            json.dump(DEFAULT_SETTINGS, f, indent=4)
        return DEFAULT_SETTINGS
    try:
        with open(SETTINGS_FILE, "r") as f:
            return json.load(f)
    except (json.JSONDecodeError, FileNotFoundError):
        return DEFAULT_SETTINGS

def save_settings(settings):
    with open(SETTINGS_FILE, "w") as f:
        json.dump(settings, f, indent=4)

def main():
    parser = argparse.ArgumentParser(description="Gestore delle impostazioni di SecondBrain.")
    parser.add_argument("action", choices=["get", "set", "list", "reset"], help="Azione da compiere.")
    parser.add_argument("--key", help="La chiave dell'impostazione (es. 'preferences.show_status_before_op').")
    parser.add_argument("--value", help="Il valore da impostare.")
    
    args = parser.parse_args()
    settings = ensure_settings()

    if args.action == "list":
        print(json.dumps(settings, indent=4))
    
    elif args.action == "get" and args.key:
        keys = args.key.split(".")
        val = settings
        for k in keys:
            if isinstance(val, dict):
                val = val.get(k, {})
            else:
                val = {}
        print(val if val != {} else "Chiave non trovata.")

    elif args.action == "set" and args.key and args.value:
        keys = args.key.split(".")
        target = settings
        for k in keys[:-1]:
            target = target.setdefault(k, {})
        
        # Gestione tipi (bool, int, float)
        raw_val = args.value
        if raw_val.lower() == "true":
            val = True
        elif raw_val.lower() == "false":
            val = False
        else:
            try:
                if "." in raw_val:
                    val = float(raw_val)
                else:
                    val = int(raw_val)
            except ValueError:
                val = raw_val
        
        target[keys[-1]] = val
        save_settings(settings)
        print(f"[*] Impostazione {args.key} aggiornata a: {val}")

    elif args.action == "reset":
        save_settings(DEFAULT_SETTINGS)
        print("[!] Impostazioni ripristinate ai valori predefiniti.")

if __name__ == "__main__":
    main()
