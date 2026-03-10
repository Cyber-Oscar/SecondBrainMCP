param(
    [string]$db_path,
    [string]$tablename,
    [string]$condition,
    [switch]$preview
)

if ([string]::IsNullOrWhiteSpace($db_path) -or [string]::IsNullOrWhiteSpace($tablename) -or [string]::IsNullOrWhiteSpace($condition)) {
    Write-Error "Errore: Percorso database, tabella e condizione non possono essere vuoti."
    exit 1
}

if (-not (Test-Path $db_path)) {
    Write-Error "Errore: Il database '$db_path' non esiste."
    exit 1
}

if ($preview) {
    Write-Host "--- PREVIEW ELIMINAZIONE (Tabella: $tablename) ---"
    Write-Host "Righe che verranno rimosse con la condizione: $condition"
    & sqlite3 $db_path "SELECT * FROM $tablename WHERE $condition;"
    Write-Host "`nVuoi procedere con l'eliminazione definitiva?"
    return
}

try {
    & sqlite3 $db_path "DELETE FROM $tablename WHERE $condition;"
    Write-Host "[SUCCESS] Righe rimosse correttamente dalla tabella '$tablename'."
} catch {
    Write-Error "Errore durante l'eliminazione: $($_.Exception.Message)"
    exit 1
}