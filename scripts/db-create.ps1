param([string]$dbname)

if ([string]::IsNullOrWhiteSpace($dbname)) {
    Write-Error "Errore: Il nome del database non può essere vuoto."
    exit 1
}

# Basic path traversal prevention
if ($dbname.Contains("..") -or $dbname.Contains("/") -or $dbname.Contains("\")) {
    Write-Error "Errore: Il nome del database contiene caratteri non validi."
    exit 1
}

$root_path = (Get-Item -Path ".").FullName
$db_path = Join-Path $root_path "dbs" "$dbname.db"
$config_path = Join-Path $root_path "configs" "db-$dbname.yaml"

Write-Host "Creazione del database SQLite: $db_path"

try {
    # Check if sqlite3 command exists
    if (-not (Get-Command sqlite3 -ErrorAction SilentlyContinue)) {
        Write-Error "Errore: Il comando 'sqlite3' non è stato trovato. Assicurati che SQLite sia installato e aggiunto al PATH."
        exit 1
    }

    # Create the database and an initial metadata table to force file creation
    if (-not (Test-Path $db_path)) {
        & sqlite3 $db_path "CREATE TABLE IF NOT EXISTS _metadata (key TEXT PRIMARY KEY, value TEXT); INSERT INTO _metadata (key, value) VALUES ('created_at', datetime('now'));"
        Write-Host "Database '$dbname' creato con successo in '$db_path'."
    } else {
        Write-Host "Il file database '$dbname.db' esiste già in 'dbs/'."
    }

    # Generazione automatica della configurazione YAML per abilitare il DB
    $yaml_content = @"
# --- Source Autogenerata per $dbname ---
kind: sources
name: $dbname
type: sqlite
database: "dbs/$dbname.db"
"@

    $yaml_content | Out-File -FilePath $config_path -Encoding utf8
    Write-Host "Configurazione YAML creata in '$config_path'. Il database '$dbname' è ora abilitato e visibile a Gemini."

    # Sincronizzazione automatica del registro
    Write-Host "Avvio sincronizzazione registro..."
    python scripts/db-sync-registry.py

} catch {
    Write-Error "Errore durante la creazione o registrazione del database '$dbname': $($_.Exception.Message)"
    exit 1
}
