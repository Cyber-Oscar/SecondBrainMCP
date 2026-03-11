param(
    [string]$dbname,
    [string]$status, # "enabled" or "disabled"
    [string]$tags,   # Opzionale: tag da aggiungere (es. "work, personal")
    [switch]$list
)

$config_dir = "configs"
$db_dir = "dbs"

if ($list) {
    Write-Host "--- Database Attualmente Abilitati (File YAML in $config_dir) ---"
    $files = Get-ChildItem -Path $config_dir -Filter "db-*.yaml"
    foreach ($f in $files) {
        $name = $f.BaseName.Replace("db-", "")
        # Legge i tag se presenti
        $content = Get-Content $f.FullName -Raw
        $tag_info = ""
        if ($content -match "# Tags: (.*)") {
            $tag_info = " [Tags: $($Matches[1])]"
        }
        Write-Host " - $name (File: $($f.Name))$tag_info"
    }
    return
}

if ([string]::IsNullOrWhiteSpace($dbname) -or [string]::IsNullOrWhiteSpace($status)) {
    Write-Error "Errore: Devi fornire -dbname e -status (enabled/disabled)."
    exit 1
}

$yaml_path = Join-Path $config_dir "db-$dbname.yaml"
$db_path = Join-Path $db_dir "$dbname.db"

if ($status -eq "disabled") {
    # --- CRITICAL LOCK CHECK ---
    if (Test-Path $db_path) {
        $is_locked = & sqlite3 $db_path "SELECT value FROM _metadata WHERE key = 'lock:db';"
        if ($is_locked -eq "true") {
            Write-Error "AZIONE NEGATA: Il database '$dbname' è PROTETTO (LOCKED). Rimuovi il blocco prima di disabilitarlo."
            exit 1
        }
    }

    if (Test-Path $yaml_path) {
        Remove-Item $yaml_path
        Write-Host "Database '$dbname' DISABILITATO (file YAML rimosso)."
    } else {
        Write-Host "Il database '$dbname' non era abilitato (nessun file YAML trovato)."
    }
} elseif ($status -eq "enabled") {
    if (-not (Test-Path $db_path)) {
        Write-Error "Errore: Il file fisico '$db_path' non esiste. Usa db_create prima."
        exit 1
    }
    
    $tag_line = ""
    if (-not [string]::IsNullOrWhiteSpace($tags)) {
        $tag_line = "# Tags: $tags`n"
    }

    $yaml_content = @"
# --- Source Autogenerata per $dbname ---
$tag_line`kind: sources
name: $dbname
type: sqlite
database: "dbs/$dbname.db"
"@
    $yaml_content | Out-File -FilePath $yaml_path -Encoding utf8
    Write-Host "Database '$dbname' ABILITATO (file YAML creato)."
}
