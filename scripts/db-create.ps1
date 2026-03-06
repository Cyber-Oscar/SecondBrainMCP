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

$db_path = Join-Path (Get-Item -Path ".").FullName "dbs" "$dbname.db"

Write-Host "Creazione del database SQLite: $db_path"

try {
    # Check if sqlite3 command exists
    if (-not (Get-Command sqlite3 -ErrorAction SilentlyContinue)) {
        Write-Error "Errore: Il comando 'sqlite3' non è stato trovato. Assicurati che SQLite sia installato e aggiunto al PATH."
        exit 1
    }

    # Create the database and an initial metadata table to force file creation
    & sqlite3 $db_path "CREATE TABLE IF NOT EXISTS _metadata (key TEXT PRIMARY KEY, value TEXT); INSERT INTO _metadata (key, value) VALUES ('created_at', datetime('now'));"
    Write-Host "Database '$dbname' creato con successo in '$db_path'."
} catch {
    Write-Error "Errore durante la creazione del database '$dbname': $($_.Exception.Message)"
    exit 1
}