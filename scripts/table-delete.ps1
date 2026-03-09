param([string]$db_path, [string]$tablename, [string]$condition)

if ([string]::IsNullOrWhiteSpace($db_path) -or [string]::IsNullOrWhiteSpace($tablename) -or [string]::IsNullOrWhiteSpace($condition)) {
    Write-Error "Errore: Percorso database, nome tabella e condizione non possono essere vuoti."
    exit 1
}

if (-not (Test-Path $db_path)) {
    Write-Error "Errore: Il database '$db_path' non esiste."
    exit 1
}

try {
    & sqlite3 $db_path "DELETE FROM $tablename WHERE $condition;"
    Write-Host "Dati cancellati correttamente dalla tabella '$tablename' in '$db_path'."
} catch {
    Write-Error "Errore durante la cancellazione dei dati nella tabella '$tablename': $($_.Exception.Message)"
    exit 1
}