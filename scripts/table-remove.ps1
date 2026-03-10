param(
    [string]$db_path,
    [string]$tablename,
    [switch]$preview
)

if ([string]::IsNullOrWhiteSpace($db_path) -or [string]::IsNullOrWhiteSpace($tablename)) {
    Write-Error "Errore: Percorso database e nome tabella non possono essere vuoti."
    exit 1
}

if (-not (Test-Path $db_path)) {
    Write-Error "Errore: Il database '$db_path' non esiste."
    exit 1
}

# --- CRITICAL LOCK CHECK ---
$db_locked = & sqlite3 $db_path "SELECT value FROM _metadata WHERE key = 'lock:db';"
$table_locked = & sqlite3 $db_path "SELECT value FROM _metadata WHERE key = 'lock:table:$tablename';"

if ($db_locked -eq "true" -or $table_locked -eq "true") {
    Write-Error "AZIONE NEGATA: La tabella '$tablename' (o l'intero database) è PROTETTA (LOCKED). Rimuovi il blocco prima di procedere."
    exit 1
}

if ($preview) {
    Write-Host "--- ATTENZIONE: RIMOZIONE TABELLA ($tablename) ---"
    Write-Host "Ecco un'anteprima dei dati contenuti nella tabella che stai per ELIMINARE DEFINITIVAMENTE:"
    & sqlite3 $db_path "SELECT * FROM $tablename LIMIT 10;"
    $count = & sqlite3 $db_path "SELECT COUNT(*) FROM $tablename;"
    Write-Host "`nTotale righe nella tabella: $count"
    Write-Host "Sei sicuro di voler procedere con DROP TABLE $tablename?"
    return
}

try {
    & sqlite3 $db_path "DROP TABLE IF EXISTS $tablename;"
    Write-Host "[SUCCESS] Tabella '$tablename' rimossa con successo."
} catch {
    Write-Error "Errore durante la rimozione della tabella '$tablename': $($_.Exception.Message)"
    exit 1
}