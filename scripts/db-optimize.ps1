param(
    [string]$db_path,
    [string]$tablename,
    [string]$text_columns # Es: "titolo, contenuto"
)

if (-not (Test-Path $db_path)) { Write-Error "Database non trovato: $db_path"; exit 1 }

Write-Host "--- Ottimizzazione Database: $(Split-Path $db_path -Leaf) ---"

# 1. Indici Standard per i Tag
$std_sql = "
CREATE INDEX IF NOT EXISTS idx_tags_lookup ON _item_tags (tag);
CREATE INDEX IF NOT EXISTS idx_tags_ref ON _item_tags (table_name, row_id);
PRAGMA optimize;
ANALYZE;
"
& sqlite3 $db_path "$std_sql"
Write-Host "[OK] Indici di sistema e statistiche aggiornati."

# 2. Ricerca Full-Text (FTS5)
if (-not [string]::IsNullOrWhiteSpace($tablename) -and -not [string]::IsNullOrWhiteSpace($text_columns)) {
    $fts_table = "${tablename}_fts"
    # Pulizia nomi colonne
    $cols = $text_columns -replace " ", ""
    $cols_list = $cols -split ","
    
    # Costruiamo i Trigger per la sincronizzazione automatica
    $trigger_insert_values = $cols_list | ForEach-Object { "new.$_" }
    $trigger_update_values = $cols_list | ForEach-Object { "new.$_" }
    
    $fts_sql = "
    -- Crea la tabella virtuale FTS5 (content-less o content-linked)
    CREATE VIRTUAL TABLE IF NOT EXISTS $fts_table USING fts5($cols, content='$tablename', content_rowid='id');
    
    -- Sincronizzazione automatica tramite Trigger
    CREATE TRIGGER IF NOT EXISTS ${tablename}_ai AFTER INSERT ON $tablename BEGIN
      INSERT INTO $fts_table(rowid, $cols) SELECT new.id, " + ($trigger_insert_values -join ", ") + ";
    END;
    
    CREATE TRIGGER IF NOT EXISTS ${tablename}_ad AFTER DELETE ON $tablename BEGIN
      INSERT INTO $fts_table($fts_table, rowid, $cols) SELECT 'delete', old.id, " + ($cols_list | ForEach-Object { "old.$_" } -join ", ") + ";
    END;
    
    CREATE TRIGGER IF NOT EXISTS ${tablename}_au AFTER UPDATE ON $tablename BEGIN
      INSERT INTO $fts_table($fts_table, rowid, $cols) SELECT 'delete', old.id, " + ($cols_list | ForEach-Object { "old.$_" } -join ", ") + ";
      INSERT INTO $fts_table(rowid, $cols) SELECT new.id, " + ($cols_list | ForEach-Object { "new.$_" } -join ", ") + ";
    END;

    -- Rebuild iniziale per i dati già presenti
    INSERT OR REPLACE INTO $fts_table($fts_table, rank) VALUES('rebuild');
    "
    
    & sqlite3 $db_path "$fts_sql"
    Write-Host "[OK] Indice Full-Text (FTS5) e Trigger creati per '$tablename' ($text_columns)."
}

# 3. Compressione Database
& sqlite3 $db_path "VACUUM;"
Write-Host "[OK] Database compresso e ottimizzato."
