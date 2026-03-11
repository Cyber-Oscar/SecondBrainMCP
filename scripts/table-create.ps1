param([string]$db_path, [string]$tablename, [string]$columns)

if (-not $db_path -or -not $tablename -or -not $columns) {
    Write-Error "Errore: Mancano parametri obbligatori (db_path, tablename, columns)."
    exit 1
}

$full_db_path = Resolve-Path $db_path -ErrorAction SilentlyContinue
if (-not $full_db_path) { $full_db_path = $db_path }

Write-Host "Creazione tabella '$tablename' in '$db_path'..."
try {
    & sqlite3 $full_db_path "CREATE TABLE IF NOT EXISTS $tablename ($columns);"
    Write-Host "Tabella '$tablename' creata con successo."
} catch {
    Write-Error "Errore durante la creazione della tabella: $($_.Exception.Message)"
    exit 1
}
