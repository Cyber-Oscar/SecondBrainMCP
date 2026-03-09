param([string]$db_path, [string]$tablename, [string]$columns)

if ([string]::IsNullOrWhiteSpace($db_path) -or [string]::IsNullOrWhiteSpace($tablename) -or [string]::IsNullOrWhiteSpace($columns)) {
    Write-Error "Errore: Percorso database, nome tabella e colonne non possono essere vuoti."
    exit 1
}

if (-not (Test-Path $db_path)) {
    Write-Error "Errore: Il database '$db_path' non esiste."
    exit 1
}

try {
    & sqlite3 $db_path "CREATE TABLE IF NOT EXISTS $tablename ($columns);"
    Write-Host "Tabella '$tablename' creata con successo in '$db_path'."
} catch {
    Write-Error "Errore durante la creazione della tabella '$tablename': $($_.Exception.Message)"
    exit 1
}