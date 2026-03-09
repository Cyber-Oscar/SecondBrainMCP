param([string]$db_path, [string]$tablename, [string]$data)

if ([string]::IsNullOrWhiteSpace($db_path) -or [string]::IsNullOrWhiteSpace($tablename) -or [string]::IsNullOrWhiteSpace($data)) {
    Write-Error "Errore: Percorso database, nome tabella e dati non possono essere vuoti."
    exit 1
}

if (-not (Test-Path $db_path)) {
    Write-Error "Errore: Il database '$db_path' non esiste."
    exit 1
}

try {
    # Using simple INSERT for data updates as requested
    & sqlite3 $db_path "INSERT INTO $tablename VALUES ($data);"
    Write-Host "Dati inseriti correttamente nella tabella '$tablename' in '$db_path'."
} catch {
    Write-Error "Errore durante l'aggiornamento della tabella '$tablename': $($_.Exception.Message)"
    exit 1
}