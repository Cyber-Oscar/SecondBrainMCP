param([string]$db_path, [string]$old_name, [string]$new_name)

if ([string]::IsNullOrWhiteSpace($db_path) -or [string]::IsNullOrWhiteSpace($old_name) -or [string]::IsNullOrWhiteSpace($new_name)) {
    Write-Error "Errore: Percorso database, vecchio nome e nuovo nome non possono essere vuoti."
    exit 1
}

if (-not (Test-Path $db_path)) {
    Write-Error "Errore: Il database '$db_path' non esiste."
    exit 1
}

$root_path = (Get-Item -Path ".").FullName
$db_filename = [System.IO.Path]::GetFileNameWithoutExtension($db_path)

Write-Host "--- Inizio Ridenominazione Tabella ($old_name -> $new_name) ---"

try {
    # 1. Ridenominazione Tabella Fisica
    Write-Host "[1/2] Ridenominazione tabella in $db_filename..."
    sqlite3 $db_path "ALTER TABLE $old_name RENAME TO $new_name;"
    
    # 2. Refactoring Link UMLS (Database _link.db)
    # Cerchiamo pattern come 'db_name:old_table_name:' e li sostituiamo con 'db_name:new_table_name:'
    Write-Host "[2/2] Refactoring dei link UMLS in corso..."
    $link_dbs = Get-ChildItem -Path (Join-Path $root_path "dbs") -Filter "*_link.db"
    
    $old_pointer = "${db_filename}:${old_name}:"
    $new_pointer = "${db_filename}:${new_name}:"
    
    foreach ($link_db in $link_dbs) {
        Write-Host "   - Aggiornamento riferimenti in $($link_db.Name)..."
        $sql_update = "UPDATE associations SET concept = REPLACE(concept, '$old_pointer', '$new_pointer'), argument = REPLACE(argument, '$old_pointer', '$new_pointer') WHERE concept LIKE '$old_pointer%' OR argument LIKE '$old_pointer%';"
        sqlite3 $link_db.FullName $sql_update
    }

    Write-Host "`nSUCCESS: Tabella '$old_name' rinominata e link aggiornati con successo in '$new_name'."
} catch {
    Write-Error "FATAL ERROR: Procedura interrotta. Errore: $($_.Exception.Message)"
    exit 1
}