param(
    [string]$dbname,
    [string]$status, # "enabled" or "disabled"
    [switch]$list
)

$config_dir = "configs"
$db_dir = "dbs"

if ($list) {
    Write-Host "--- Database Attualmente Abilitati (File YAML in $config_dir) ---"
    $files = Get-ChildItem -Path $config_dir -Filter "db-*.yaml"
    foreach ($f in $files) {
        $name = $f.BaseName.Replace("db-", "")
        Write-Host " - $name (File: $($f.Name))"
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
    
    $yaml_content = @"
# --- Source Autogenerata per $dbname ---
kind: sources
name: $dbname
type: sqlite
database: "dbs/$dbname.db"
"@
    $yaml_content | Out-File -FilePath $yaml_path -Encoding utf8
    Write-Host "Database '$dbname' ABILITATO (file YAML creato)."
}
