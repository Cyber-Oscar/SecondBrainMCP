param([string]$old_name, [string]$new_name)

if ([string]::IsNullOrWhiteSpace($old_name) -or [string]::IsNullOrWhiteSpace($new_name)) {
    Write-Error "Errore: Il vecchio e il nuovo nome del database non possono essere vuoti."
    exit 1
}

# Basic path traversal prevention
if ($old_name.Contains("..") -or $old_name.Contains("/") -or $old_name.Contains("\") -or
    $new_name.Contains("..") -or $new_name.Contains("/") -or $new_name.Contains("\")) {
    Write-Error "Errore: I nomi del database contengono caratteri non validi."
    exit 1
}

$root_path = (Get-Item -Path ".").FullName
$old_db_path = Join-Path $root_path "dbs" "$old_name.db"
$new_db_path = Join-Path $root_path "dbs" "$new_name.db"
$old_config_path = Join-Path $root_path "configs" "db-$old_name.yaml"
$new_config_path = Join-Path $root_path "configs" "db-$new_name.yaml"

if (-not (Test-Path $old_db_path)) {
    Write-Error "Errore: Il database '$old_name' non esiste in '$old_db_path'."
    exit 1
}

if (Test-Path $new_db_path) {
    Write-Error "Errore: Esiste già un database con il nome '$new_name' in '$new_db_path'."
    exit 1
}

Write-Host "--- Inizio Procedura di Ridenominazione Sicura ($old_name -> $new_name) ---"

try {
    # 1. Ridenominazione Database
    Write-Host "[1/4] Ridenominazione file database..."
    Rename-Item $old_db_path $new_db_path -Force
    
    # 2. Ridenominazione Configurazione (se esiste)
    if (Test-Path $old_config_path) {
        Write-Host "[2/4] Aggiornamento file di configurazione YAML..."
        # Leggi il contenuto e aggiorna i riferimenti interni prima di rinominare
        $config_content = Get-Content $old_config_path -Raw
        $config_content = $config_content -replace "name: $old_name", "name: $new_name"
        $config_content = $config_content -replace "database: `"dbs/$old_name.db`"", "database: `"dbs/$new_name.db`""
        $config_content | Out-File $old_config_path -Encoding utf8
        
        Rename-Item $old_config_path $new_config_path -Force
    } else {
        Write-Host "[2/4] Nessun file di configurazione specifico trovato in configs/. Salto."
    }

    # 3. Refactoring Link UMLS (Database _link.db)
    Write-Host "[3/4] Refactoring dei link UMLS in corso..."
    $link_dbs = Get-ChildItem -Path (Join-Path $root_path "dbs") -Filter "*_link.db"
    
    foreach ($link_db in $link_dbs) {
        Write-Host "   - Aggiornamento riferimenti in $($link_db.Name)..."
        $sql_update = "UPDATE associations SET concept = REPLACE(concept, '${old_name}:', '${new_name}:'), argument = REPLACE(argument, '${old_name}:', '${new_name}:') WHERE concept LIKE '${old_name}:%' OR argument LIKE '${old_name}:%';"
        sqlite3 $link_db.FullName $sql_update
    }

    # 4. Sincronizzazione Estensione
    Write-Host "[4/4] Sincronizzazione con l'estensione globale..."
    $sync_script = Join-Path $root_path "scripts" "sync-extension.ps1"
    if (Test-Path $sync_script) {
        pwsh $sync_script
    }

    Write-Host "`nSUCCESS: Database '$old_name' rinominato e refactoring completato con successo in '$new_name'."
} catch {
    Write-Error "FATAL ERROR: Procedura interrotta. Errore: $($_.Exception.Message)"
    exit 1
}