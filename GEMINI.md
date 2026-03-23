# Project Overview: SecondBrain (MCP Toolbox)

**SecondBrain** is a project designed to create a "Personal Knowledge Management" (PKM) system for AI agents, specifically using the **Gemini CLI** and **MCP (Model Context Protocol)**. It allows an agent to organize, archive, and query data stored in SQLite databases, similar to how Obsidian works for humans but optimized for AI-driven context.

Each database represents a specific area of interest (e.g., "Personal", "Work", "Research"), and tables represent key concepts with their characteristics defined as attributes.

## Key Technologies

- **MCP Toolbox (`toolbox.exe`)**: The server that exposes tools and prompts to the agent.
- **SQLite**: The underlying storage engine for the "brain."
- **PowerShell (pwsh)**: Used for database and table management (creation, deletion, updates).
- **Python**: Used for high-level operations like natural language querying (`ask.py`) and table scanning (`scan.py`).

---

## Configuration & Structure

- `tools.yaml`: The main configuration file. It defines:
  - **Sources**: Database connections (e.g., `my-sqlite-db` pointing to `dbs/testdb.db`).
  - **Tools**: Direct SQL-based actions (e.g., `list_table`, `db_tables`).
  - **Prompts**: Command-line wrappers that guide the agent to execute specific scripts.
- `configs/`: Contains various configuration files, including:
  - `10-tools-sql.yaml`
  - `20-prompts-tables.yaml`
  - `30-prompts-db.yaml`
  - `40-prompts-intel.yaml`
  - `brain_settings.json`
  - `db-antropologia.yaml`
  - `db-genere.yaml`
  - `db-governance.yaml`
  - `db-lgbt.yaml`
  - `db-mani_pulite.yaml`
  - `db-mcp_toolbox.yaml`
  - `settings.json`
  - `sources.yaml`
  - `.gemini/settings.json`
- `dbs/`: Directory containing the `.db` SQLite files. Notable databases include:
  - `antropologia.db`, `antropologia_link.db`
  - `biologia.db`, `biologia_link.db`
  - `genere.db`, `genere_link.db`
  - `governance.db`, `governance_link.db`
  - `lgbt.db`, `lgbt_link.db`
  - `mani_pulite.db`, `mani_pulite_link.db`
  - `master_brain.db`
  - `mcp_toolbox.db`, `mcp_toolbox_link.db`
  - `notes.db`, `notes_link.db`
  - `pippo.db`, `pippo_link.db`
  - `scienza.db`, `scienza_link.db`
  - `semantic_vectors.db`
  - `workdb.db`, `workdb_link.db`
- `scripts/`: Contains the logic for the tools and prompts, including:
  - Python scripts: `ask.py`, `audit-schema.py`, `auto-linker.py`, `brain-status.py`, `conflict-resolver.py`, `full-test.py`, `item-tag-manager.py`, `md-to-brain.py`, `scan.py`, `seed-test-data.py`, `semantic-engine.py`, `settings-manager.py`, `test-conflict.py`, `uml-garbage-collector.py`, `viz-manager.py`.
  - PowerShell scripts: `bridge-commit.ps1`, `bridge-discovery.ps1`, `db-backup.ps1`, `db-create.ps1`, `db-delete.ps1`, `db-encryption-setup.ps1`, `db-lock-manager.ps1`, `db-optimize.ps1`, `db-refresh.ps1`, `db-registry-manager.ps1`, `db-rename.ps1`, `db-show.ps1`, `db-status.ps1`, `db-tag-manager.ps1`, `db-update.ps1`, `sync-extension.ps1`, `table-create.ps1`, `table-delete.ps1`, `table-link-create.ps1`, `table-remove.ps1`, `table-rename.ps1`, `table-update.ps1`.

---

## Usage & Operations

The project provides a set of scripts in the `scripts/` directory for managing databases, tables, and performing AI-driven queries.

### Database Management

- **Create**: `pwsh scripts/db-create.ps1 -dbname "name"`
- **Delete**: `pwsh scripts/db-delete.ps1 -dbname "name"`
- **Rename**: `pwsh scripts/db-rename.ps1 -old_name "old" -new_name "new"`
- **Show Content**: `pwsh scripts/db-show.ps1 -db_path "path" -tablename "table"`

### Table & Data Management

- **Create Table**: `pwsh scripts/table-create.ps1 -db_path "path" -tablename "name" -columns "def"`
- **Update/Insert**: `pwsh scripts/table-update.ps1 -db_path "path" -tablename "name" -data "values"`
- **Delete Rows**: `pwsh scripts/table-delete.ps1 -db_path "path" -tablename "name" -condition "where"`
- **Remove Table**: `pwsh scripts/table-remove.ps1 -db_path "path" -tablename "name"`

### AI-Driven Queries

- **Scan for Context**: `python scripts/scan.py "prompt"` (Search for relevant tables across databases).
- **Natural Language Ask**: `python scripts/ask.py "prompt" --tables "t1,t2"` (Query specific tables using natural language).

---

## Running the Server

### 1. MCP Toolbox (Backend & UI)
To start the MCP Toolbox server and expose these capabilities to your environment:

```powershell
./toolbox.exe --ui --tools-file tools.yaml
```

This will launch the UI on `http://127.0.0.1:5000/` and start the MCP listener.

### 2. Datasette (Data Engine)
To serve the databases for the graphical interface (Neural View):

```powershell
datasette dbs/ --port 8001 --cors
```

This starts the data engine on `http://127.0.0.1:8001/` with CORS enabled.

### 3. Neural View (Frontend Server)
To serve the graphical interface correctly without browser security issues:

```powershell
python -m http.server 8000
```

Access the relationship graph at `http://localhost:8000/visualize.html`.

## Development Conventions

1. **Path Management**: Always use relative paths from the root directory or ensure the scripts handle local directory context.
2. **SQLite Dependency**: The PowerShell scripts depend on `sqlite3` being available in the system `PATH`.
3. Prompt Placeholders: Use `{{.Args.variable}}` or `{{.variable}}` in `tools.yaml` templates for dynamic values.
4. **Rigore Documentale**: In mancanza di riscontri espliciti nella documentazione, evita tentativi o supposizioni sulla sintassi; chiedi chiarimenti o segnala l'impasse.
5. **Catalogazione Mandatoria**: Ogni inserimento di dati deve seguire il **Protocollo "Universal Modular Table Schema"** per garantire atomicità e modularità.

---

## Data Cataloging Protocol: "Universal Modular Table Schema"

Obiettivo: Organizzare la conoscenza in unità atomiche, scansionabili e modulari.

### 1. Architettura

- **Domain (Database)**: Macro-ambiente (es. INFORMATICA).
- **Family (Tabella)**: Gruppo di entità correlate (es. LOGICA_DI_BUSINESS).
- **Module (Riga)**: Singola istanza atomica (es. GIT_MERGE).

### 2. Interface (Schema Fisso delle Colonne)

Ogni tabella deve tendenzialmente includere queste 5 colonne:

- **Identity**: Nome univoco e ID del concetto.
- **Context**: Collocazione gerarchica (Taxonomy).
- **Core Logic**: Il "How", meccanismo tecnico o comando principale.
- **Constraints**: Limiti, errori o criticità.
- **Payload**: Dati variabili in formato strutturato (JSON-like).

### 3. Regole di Modularità

- **Scomposizione Verticale**: Se un modulo è complesso, aggiungere righe, non colonne.
- **Cross-Linking**: Usare ID per i riferimenti, evitare ripetizioni.
- **Atomicità**: Ogni riga deve avere senso compiuto se estratta dal contesto.

---

## Data Linking Protocol: "Universal Modular Link Schema" (UMLS)

Obiettivo: Creare connessioni dinamiche, pesate e persistenti tra concetti distribuiti in database diversi.

### 1. Architettura dei Link

- **Storage**: I link risiedono in database dedicati con suffisso `_link.db` (es. `ricerca_link.db`).
- **Tabella Standard**: Ogni `_link.db` deve contenere una tabella chiamata `associations`.
- **Puntatori (URI Semplice)**: Il formato per puntare a un record è `nome_db:nome_tabella:id`.

### 2. Interface (Schema delle Colonne)

La tabella `associations` è composta da 4 colonne:

- **id**: INTEGER PRIMARY KEY AUTOINCREMENT.
- **concept**: TEXT - Il "Padre" o sorgente del legame (`db:tab:id`).
- **argument**: TEXT - Il "Figlio" o destinazione del legame (`db:tab:id`).
- **metadata**: TEXT (JSON) - Il "Taccuino dell'IA" per gestire la biologia del link.
  - `verb`: Il tipo di relazione (es. "spiega", "implementa").
  - `hits`: Contatore di accessi (gestito dall'IA).
  - `last_accessed`: Timestamp dell'ultimo utilizzo (gestito dall'IA).
  - `weight`: Importanza relativa (0.0 - 1.0).

### 3. Regole di Evoluzione (Biologia del Cervello)

- **Persistenza**: I link non sono session-bound, ma persistono nel database.
- **Dinamismo**: Il "Peso" di un link non è statico; l'IA lo ricalcola in base alla frequenza d'uso (hits) e alla freschezza (last_accessed).
- **Refactoring**: In caso di ridenominazione di un database, lo script di sistema deve aggiornare massivamente i puntatori nel campo `concept` e `argument` di tutti i database `_link.db`.

---

## Project Memories & Architectural Decisions

- **Inizializzazione**: La struttura iniziale di `tools.yaml` è stata definita seguendo le linee guida in `doc-info.md`.
- **Scelta Architetturale (Ibrida)**: Per garantire la massima flessibilità (creazione dinamica di nuovi database non pre-configurati), si è deciso di utilizzare prevalentemente **Script Esterni (PowerShell/Python)** wrappati in `kind: prompts`. Il SQL nativo (`sqlite-sql`) è riservato esclusivamente a database "Master" con percorso fisso.
- **Struttura SecondBrain**:
  - **DB**: Operazioni di `rename`, `create`, `delete`, `refresh`, `update` (migrazioni) e `show` (ispezione).
  - **Table**: Gestione tabelle (`create`, `remove`, `rename`, `show`) e dati (`update`/insert, `delete`).
    - **Intelligence**: `/scan` per trovare il contesto tra i DB e `/ask` per interrogazioni in linguaggio naturale.
- Decisione architetturale: Utilizzo di script esterni (PowerShell/Python) tramite 'kind: prompts' per operazioni strutturali e dinamiche sui database, per superare il limite delle 'sources' statiche di MCP
Toolbox. SQL nativo riservato a DB fissi.
