param([string]$dbname)

if ([string]::IsNullOrWhiteSpace($dbname)) {
    Write-Error "Errore: Il nome del database non può essere vuoto."
    exit 1
}

# Basic path traversal prevention
if ($dbname.Contains("..") -or $dbname.Contains("/") -or $dbname.Contains("\")) {
    Write-Error "Errore: Il nome del database contiene caratteri non validi."
    exit 1
}

$root_path = (Get-Item -Path ".").FullName
$db_path = Join-Path $root_path "dbs" "$dbname.db"
$config_path = Join-Path $root_path "configs\auto-generated" "db-$dbname.yaml"

if (-not (Test-Path $db_path)) {
    Write-Error "Errore: Il database '$dbname' non esiste in '$db_path'."
    exit 1
}

Write-Host "Cancellazione del database SQLite e della sua configurazione..."

try {
    # Rimozione del file database
    Remove-Item $db_path -Force
    Write-Host "File database '$db_path' cancellato."

    # Rimozione della configurazione YAML se esiste
    if (Test-Path $config_path) {
        Remove-Item $config_path -Force
        Write-Host "Configurazione YAML '$config_path' rimossa."
    }

    Write-Host "Database '$dbname' rimosso completamente."
} catch {
    Write-Error "Errore durante la rimozione del database '$dbname': $($_.Exception.Message)"
    exit 1
}
