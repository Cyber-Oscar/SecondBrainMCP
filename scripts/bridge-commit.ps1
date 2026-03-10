param(
    [string]$source_db,
    [string]$source_table,
    [int]$source_id,
    [string]$target_db,
    [string]$target_table,
    [int]$target_id,
    [string]$label
)

$db_path = "dbs/master_brain.db"

if (-not (Test-Path $db_path)) {
    Write-Error "Errore: Master Brain non trovato."
    exit 1
}

$sql = "INSERT INTO _knowledge_map (source_db, source_table, source_id, target_db, target_table, target_id, relation_label) VALUES ('$source_db', '$source_table', $source_id, '$target_db', '$target_table', $target_id, '$label');"

try {
    & sqlite3 $db_path "$sql"
    Write-Host "[OK] Relazione salvata nel Master Brain: $source_db ($source_id) <-> $target_db ($target_id) [$label]"
} catch {
    Write-Error "Errore durante il salvataggio: $($_.Exception.Message)"
    exit 1
}
