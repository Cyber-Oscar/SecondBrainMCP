param(
    [string]$db_path,
    [string]$tablename,
    [int]$row_id,
    [string]$action, # "add", "remove", "list"
    [string]$tag
)

if ([string]::IsNullOrWhiteSpace($db_path) -or -not (Test-Path $db_path)) {
    Write-Error "Errore: Percorso database non valido."
    exit 1
}

# Assicuriamoci che la tabella di tagging esista
$init_sql = "CREATE TABLE IF NOT EXISTS _item_tags (table_name TEXT, row_id INTEGER, tag TEXT, UNIQUE(table_name, row_id, tag));"
& sqlite3 $db_path "$init_sql"

switch ($action) {
    "add" {
        if ([string]::IsNullOrWhiteSpace($tablename) -or $row_id -eq 0 -or [string]::IsNullOrWhiteSpace($tag)) {
            Write-Error "Errore: Per aggiungere un tag servono tablename, row_id e tag."
            exit 1
        }
        $sql = "INSERT OR IGNORE INTO _item_tags (table_name, row_id, tag) VALUES ('$tablename', $row_id, '$tag');"
        & sqlite3 $db_path "$sql"
        Write-Host "Tag '$tag' associato all'elemento $row_id della tabella '$tablename'."
    }
    "remove" {
        $sql = "DELETE FROM _item_tags WHERE table_name = '$tablename' AND row_id = $row_id AND tag = '$tag';"
        & sqlite3 $db_path "$sql"
        Write-Host "Tag '$tag' rimosso dall'elemento $row_id."
    }
    "list" {
        if (-not [string]::IsNullOrWhiteSpace($tag)) {
            # Elenca elementi con un certo tag
            $sql = "SELECT table_name, row_id FROM _item_tags WHERE tag = '$tag';"
        } else {
            # Elenca tutti i tag per un certo elemento
            $sql = "SELECT tag FROM _item_tags WHERE table_name = '$tablename' AND row_id = $row_id;"
        }
        & sqlite3 $db_path "$sql"
    }
}
