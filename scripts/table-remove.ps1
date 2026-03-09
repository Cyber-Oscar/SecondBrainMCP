param([string]$db_path, [string]$tablename)

if ([string]::IsNullOrWhiteSpace($db_path) -or [string]::IsNullOrWhiteSpace($tablename)) {
    Write-Error "Errore: Percorso database e nome tabella non possono essere vuoti."
    exit 1
}

if (-not (Test-Path $db_path)) {
    Write-Error "Errore: Il database '$db_path' non esiste."
    exit 1
}

try {
    & sqlite3 $db_path "DROP TABLE IF EXISTS $tablename;"
    Write-Host "Tabella '$tablename' rimossa con successo in '$db_path'."
} catch {
    Write-Error "Errore durante la rimozione della tabella '$tablename': $($_.Exception.Message)"
    exit 1
}