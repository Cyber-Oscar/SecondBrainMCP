param(
    [string]$dbname,
    [switch]$preview
)

if ([string]::IsNullOrWhiteSpace($dbname)) {
    Write-Error "Errore: Il nome del database non può essere vuoto."
    exit 1
}

$root_path = (Get-Item -Path ".").FullName
$db_path = Join-Path $root_path "dbs" "$dbname.db"
$config_path = Join-Path $root_path "configs" "db-$dbname.yaml"

if (-not (Test-Path $db_path)) {
    Write-Error "Errore: Il database '$dbname' non esiste in '$db_path'."
    exit 1
}

# --- CRITICAL LOCK CHECK ---
$is_locked = & sqlite3 $db_path "SELECT value FROM _metadata WHERE key = 'lock:db';"
if ($is_locked -eq "true") {
    Write-Error "AZIONE NEGATA: Il database '$dbname' è PROTETTO (LOCKED). Rimuovi il blocco prima di procedere."
    exit 1
}

if ($preview) {
    Write-Host "--- PREVIEW CANCELLAZIONE DATABASE: $dbname ---"
    Write-Host "File: $db_path"
    $size = (Get-Item $db_path).Length / 1MB
    Write-Host "Dimensione: {0:N2} MB" -f $size
    
    # Mostra le tabelle contenute
    Write-Host "`nTabelle contenute:"
    & sqlite3 $db_path "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%';"
    
    Write-Host "`nATTENZIONE: Questa operazione eliminerà definitivamente il file .db e la configurazione YAML."
    Write-Host "Confermi la cancellazione totale?"
    return
}

Write-Host "Cancellazione del database SQLite e della sua configurazione..."

try {
    # Rimozione del file database
    Remove-Item $db_path -Force
    Write-Host "[SUCCESS] File database '$db_path' cancellato."

    # Rimozione della configurazione YAML se esiste
    if (Test-Path $config_path) {
        Remove-Item $config_path -Force
        Write-Host "[SUCCESS] Configurazione YAML '$config_path' rimossa."
    }
} catch {
    Write-Error "Errore durante la rimozione del database '$dbname': $($_.Exception.Message)"
    exit 1
}
