param([string]$db_path, [string]$tablename)

if ([string]::IsNullOrWhiteSpace($db_path) -or [string]::IsNullOrWhiteSpace($tablename)) {
    Write-Error "Errore: Il percorso del database e il nome della tabella non possono essere vuoti."
    exit 1
}

# Basic path traversal prevention for db_path
if ($db_path.Contains("..") -or $db_path.Contains("/") -or $db_path.Contains("\")) {
    Write-Error "Errore: Il percorso del database contiene caratteri non validi."
    exit 1
}

# Basic path traversal prevention for tablename (though less critical here)
if ($tablename.Contains("..") -or $tablename.Contains("/") -or $tablename.Contains("\")) {
    Write-Error "Errore: Il nome della tabella contiene caratteri non validi."
    exit 1
}

if (-not (Test-Path $db_path)) {
    Write-Error "Errore: Il database '$db_path' non esiste."
    exit 1
}

Write-Host "Visualizzazione dello schema e del contenuto per la tabella '$tablename' nel database '$db_path'"

try {
    # Check if sqlite3 command exists
    if (-not (Get-Command sqlite3 -ErrorAction SilentlyContinue)) {
        Write-Error "Errore: Il comando 'sqlite3' non è stato trovato. Assicurati che SQLite sia installato e aggiunto al PATH."
        exit 1
    }

    # Show schema
    Write-Host "`n--- Schema per la tabella '$tablename' ---"
    & sqlite3 $db_path ".schema $tablename"

    # Show content
    Write-Host "`n--- Contenuto della tabella '$tablename' ---"
    & sqlite3 $db_path "SELECT * FROM $tablename"

} catch {
    Write-Error "Errore durante la visualizzazione della tabella '$tablename': $($_.Exception.Message)"
    exit 1
}