# Panoramica del Progetto: SecondBrain (MCP Toolbox)

**SecondBrain** è un progetto progettato per creare un sistema di "Personal Knowledge Management" (PKM) per agenti IA, utilizzando specificamente **Gemini CLI** e **MCP (Model Context Protocol)**. Consente a un agente di organizzare, archiviare e interrogare dati memorizzati in database SQLite, similmente a come Obsidian funziona per gli esseri umani, ma ottimizzato per un contesto guidato dall'IA.

Ogni database rappresenta un'area specifica di interesse (es. "Personale", "Lavoro", "Ricerca") e le tabelle rappresentano concetti chiave con le loro caratteristiche definite come attributi.

## Tecnologie Chiave

- **MCP Toolbox (`toolbox.exe`)**: Il server che espone strumenti e prompt all'agente.
- **SQLite**: Il motore di archiviazione sottostante per il "cervello".
- **PowerShell (pwsh)**: Utilizzato per la gestione di database e tabelle (creazione, eliminazione, aggiornamenti).
- **Python**: Utilizzato per operazioni di alto livello come query in linguaggio naturale (`ask.py`) e scansione delle tabelle (`scan.py`).

---

## Configurazione e Struttura

- `tools.yaml`: Il file di configurazione principale. Definisce:
  - **Sources**: Connessioni ai database (es. `my-sqlite-db` puntando a `dbs/testdb.db`).
  - **Tools**: Azioni dirette basate su SQL (es. `list_table`, `db_tables`).
  - **Prompts**: Wrapper della riga di comando che guidano l'agente nell'esecuzione di script specifici.
- `configs/`: Contiene vari file di configurazione, tra cui:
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
- `dbs/`: Directory contenente i file SQLite `.db`. Database degni di nota includono:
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
- `scripts/`: Contiene la logica per strumenti e prompt, inclusi:
  - Script Python: `ask.py`, `audit-schema.py`, `auto-linker.py`, `brain-status.py`, `conflict-resolver.py`, `full-test.py`, `item-tag-manager.py`, `md-to-brain.py`, `scan.py`, `seed-test-data.py`, `semantic-engine.py`, `settings-manager.py`, `state-manager.py`, `test-conflict.py`, `uml-garbage-collector.py`, `viz-manager.py`.
  - Script PowerShell: `bridge-commit.ps1`, `bridge-discovery.ps1`, `db-backup.ps1`, `db-create.ps1`, `db-delete.ps1`, `db-encryption-setup.ps1`, `db-lock-manager.ps1`, `db-optimize.ps1`, `db-refresh.ps1`, `db-registry-manager.ps1`, `db-rename.ps1`, `db-show.ps1`, `db-status.ps1`, `db-tag-manager.ps1`, `db-update.ps1`, `sync-extension.ps1`, `table-create.ps1`, `table-delete.ps1`, `table-link-create.ps1`, `table-remove.ps1`, `table-rename.ps1`, `table-update.ps1`.

---

## Utilizzo e Operazioni

Il progetto fornisce una serie di script nella directory `scripts/` per la gestione dei database, delle tabelle e per l'esecuzione di query guidate dall'IA.

### Gestione del Database

- **Creazione**: `pwsh scripts/db-create.ps1 -dbname "nome"`
- **Eliminazione**: `pwsh scripts/db-delete.ps1 -dbname "nome"`
- **Ridenominazione**: `pwsh scripts/db-rename.ps1 -old_name "vecchio" -new_name "nuovo"`
- **Mostra Contenuto**: `pwsh scripts/db-show.ps1 -db_path "percorso" -tablename "tabella"`

### Gestione Tabelle e Dati

- **Crea Tabella**: `pwsh scripts/table-create.ps1 -db_path "percorso" -tablename "nome" -columns "def"`
- **Aggiorna/Inserisci**: `pwsh scripts/table-update.ps1 -db_path "percorso" -tablename "nome" -data "valori"`
- **Elimina Righe**: `pwsh scripts/table-delete.ps1 -db_path "percorso" -tablename "nome" -condition "dove"`
- **Rimuovi Tabella**: `pwsh scripts/table-remove.ps1 -db_path "percorso" -tablename "nome"`

### Gestione dello Stato (Persistenza)

- **Salva Stato**: `python scripts/state-manager.py set --key "chiave" --value "valore" [--status "active"]`
- **Recupera Stato**: `python scripts/state-manager.py get --key "chiave"`
- **Elenca Stati**: `python scripts/state-manager.py list`
- **Ripulisci Stati**: `python scripts/state-manager.py clear [--key "chiave"]`

### Query guidate dall'IA

- **Scansione per Contesto**: `python scripts/scan.py "prompt"` (Cerca tabelle rilevanti in tutti i database).
- **Domanda in Linguaggio Naturale**: `python scripts/ask.py "prompt" --tables "t1,t2"` (Interroga tabelle specifiche usando il linguaggio naturale).

---

## Esecuzione del Server

### 1. MCP Toolbox (Backend e UI)
Per avviare il server MCP Toolbox ed esporre queste funzionalità al tuo ambiente:

```powershell
./toolbox.exe --ui --tools-file tools.yaml
```

Questo avvierà l'interfaccia utente su `http://127.0.0.1:5000/` e avvierà il listener MCP.

### 2. Datasette (Motore Dati)
Per servire i database per l'interfaccia grafica (Neural View):

```powershell
datasette dbs/ --port 8001 --cors
```

Questo avvia il motore dati su `http://127.0.0.1:8001/` con CORS abilitato.

### 3. Neural View (Server Frontend)
Per servire correttamente l'interfaccia grafica senza problemi di sicurezza del browser:

```powershell
python -m http.server 8000
```

Accedi al grafico delle relazioni su `http://localhost:8000/visualize.html`.

## Convenzioni di Sviluppo

1. **Mandato di Sviluppo**: Per ogni attività di sviluppo o debug, è OBBLIGATORIO aprire la visualizzazione del grafo generale del servizio per monitorare le relazioni in tempo reale.
2. **Gestione dei Percorsi**: Utilizzare sempre percorsi relativi dalla directory principale o assicurarsi che gli script gestiscano il contesto della directory locale.
3. **Dipendenza SQLite**: Gli script PowerShell dipendono dalla disponibilità di `sqlite3` nel `PATH` di sistema.
4. **Placeholder dei Prompt**: Utilizzare `{{.Args.variable}}` o `{{.variable}}` nei template di `tools.yaml` per i valori dinamici.
5. **Rigore Documentale**: In mancanza di riscontri espliciti nella documentazione, evita tentativi o supposizioni sulla sintassi; chiedi chiarimenti o segnala l'impasse.
6. **Catalogazione Mandatoria**: Ogni inserimento di dati deve seguire il **Protocollo "Universal Modular Table Schema"** per garantire atomicità e modularità.

---

## Protocollo di Catalogazione Dati: "Universal Modular Table Schema"

Obiettivo: Organizzare la conoscenza in unità atomiche, scansionabili e modulari.

### 1. Architettura

- **Dominio (Database)**: Macro-ambiente (es. INFORMATICA).
- **Famiglia (Tabella)**: Gruppo di entità correlate (es. LOGICA_DI_BUSINESS).
- **Modulo (Riga)**: Singola istanza atomica (es. GIT_MERGE).

### 2. Interfaccia (Schema Fisso delle Colonne)

Ogni tabella deve tendenzialmente includere queste 5 colonne:

- **Identity**: Nome univoco e ID del concetto.
- **Context**: Collocazione gerarchica (Tassonomia).
- **Core Logic**: Il "Come", meccanismo tecnico o comando principale.
- **Constraints**: Limiti, errori o criticità.
- **Payload**: Dati variabili in formato strutturato (tipo JSON).

### 3. Regole di Modularità

- **Scomposizione Verticale**: Se un modulo è complesso, aggiungere righe, non colonne.
- **Cross-Linking**: Usare ID per i riferimenti, evitare ripetizioni.
- **Atomicità**: Ogni riga deve avere senso compiuto se estratta dal contesto.

---

## Protocollo di Collegamento Dati: "Universal Modular Link Schema" (UMLS)

Obiettivo: Creare connessioni dinamiche, pesate e persistenti tra concetti distribuiti in database diversi.

### 1. Architettura dei Link

- **Archiviazione**: I link risiedono in database dedicati con suffisso `_link.db` (es. `ricerca_link.db`).
- **Tabella Standard**: Ogni `_link.db` deve contenere una tabella chiamata `associations`.
- **Puntatori (URI Semplice)**: Il formato per puntare a un record è `nome_db:nome_tabella:id`.

### 2. Interfaccia (Schema delle Colonne)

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

- **Persistenza**: I link non sono legati alla sessione, ma persistono nel database.
- **Dinamismo**: Il "Peso" di un link non è statico; l'IA lo ricalcola in base alla frequenza d'uso (hits) e alla freschezza (last_accessed).
- **Refactoring**: In caso di ridenominazione di un database, lo script di sistema deve aggiornare massivamente i puntatori nel campo `concept` e `argument` di tutti i database `_link.db`.

---

## Protocollo di Persistenza dello Stato: "Session State Protocol" (SSP)

Obiettivo: Garantire che l'IA mantenga la "consapevolezza" del lavoro in corso tra diverse sessioni o turni.

### 1. Architettura dello Stato

- **Archiviazione**: Gli stati risiedono nel database `master_brain.db` nella tabella `session_state`.
- **Identificazione (Key)**: Ogni stato è identificato da una chiave univoca (es. `active_mission`, `last_scan_results`).
- **Contenuto (Value)**: I dati devono essere memorizzati in formato JSON per garantire la massima flessibilità.

### 2. Ciclo di Vita dello Stato

- **Init/Read**: All'inizio di un task complesso, l'IA deve controllare se esiste uno stato preesistente per quella missione.
- **Update**: Durante l'esecuzione, lo stato deve essere aggiornato dopo ogni checkpoint significativo (es. dopo la creazione di un nuovo database o una scansione massiva).
- **Finalize**: Al completamento del task, lo stato può essere rimosso o marcato come `archived`.

### 3. Regole di Integrità

- **Atomicità**: Ogni aggiornamento di stato deve essere completo (nessun dato parziale).
- **Tracciabilità**: Ogni stato include un timestamp e uno status per facilitare il debug e il ripristino.
- **Pulizia**: È responsabilità dell'IA (tramite il manager) evitare l'accumulo di stati obsoleti.

---

## Memorie del Progetto e Decisioni Architetturali

- **Inizializzazione**: La struttura iniziale di `tools.yaml` è stata definita seguendo le linee guida in `doc-info.md`.
- **Scelta Architetturale (Ibrida)**: Per garantire la massima flessibilità (creazione dinamica di nuovi database non pre-configurati), si è deciso di utilizzare prevalentemente **Script Esterni (PowerShell/Python)** wrappati in `kind: prompts`. Il SQL nativo (`sqlite-sql`) è riservato esclusivamente a database "Master" con percorso fisso.
- **Struttura SecondBrain**:
  - **DB**: Operazioni di `rename`, `create`, `delete`, `refresh`, `update` (migrazioni) e `show` (ispezione).
  - **Table**: Gestione tabelle (`create`, `remove`, `rename`, `show`) e dati (`update`/insert, `delete`).
    - **State**: Persistenza cross-sessione tramite `state-manager.py` e tabella `session_state`.
    - **Intelligence**: `/scan` per trovare il contesto tra i DB e `/ask` per interrogazioni in linguaggio naturale.
- **Decisione architetturale**: Utilizzo di script esterni (PowerShell/Python) tramite 'kind: prompts' per operazioni strutturali e dinamiche sui database, per superare il limite delle 'sources' statiche di MCP Toolbox. SQL nativo riservato a DB fissi.
- **Decisione sulla Persistenza**: Introduzione del Session State Protocol (SSP) per centralizzare la memoria operativa dell'IA nel `master_brain.db`, superando i limiti della memoria volatile della sessione CLI.
