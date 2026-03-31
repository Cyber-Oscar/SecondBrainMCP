param (
    [string]$concept,
    [string]$argument,
    [string]$verb = "relates_to",
    [string]$link_db = "master_link"
)

# Assicura che il nome del database finisca con _link
if (-not $link_db.EndsWith("_link")) {
    $link_db = $link_db + "_link"
}

$db_path = "dbs/$link_db.db"
$current_date = Get-Date -Format "yyyy-MM-dd"

# Metadati iniziali in formato JSON
$metadata = @{
    verb = $verb
    hits = 1
    last_accessed = $current_date
    weight = 0.5
} | ConvertTo-Json -Compress

# SQL per creare la tabella (se non esiste) e inserire il link
$sql_create = "CREATE TABLE IF NOT EXISTS associations (id INTEGER PRIMARY KEY AUTOINCREMENT, concept TEXT, argument TEXT, metadata TEXT);"
$sql_insert = "INSERT INTO associations (concept, argument, metadata) VALUES ('$concept', '$argument', '$metadata');"

# Esecuzione comandi SQLite
try {
    # Verifica che la cartella dbs esista
    if (-not (Test-Path "dbs")) {
        New-Item -ItemType Directory -Path "dbs" | Out-Null
    }

    # Esegui sqlite3 per la creazione della tabella e l'inserimento
    # Usiamo il quoting per gestire correttamente i comandi SQL via CLI
    sqlite3 $db_path $sql_create
    sqlite3 $db_path $sql_insert

    Write-Host "SUCCESS: Link creato tra '$concept' e '$argument' in '$db_path'"
} catch {
    Write-Error "FAILED: Impossibile creare il link. Errore: $_"
    exit 1
}
