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

$db_path = Join-Path (Get-Item -Path ".").FullName "dbs" "$dbname.db"

if (-not (Test-Path $db_path)) {
    Write-Error "Errore: Il database '$dbname' non esiste in '$db_path'."
    exit 1
}

Write-Host "Cancellazione del database SQLite: $db_path"

try {
    Remove-Item $db_path -Force
    Write-Host "Database '$dbname' cancellato con successo."
} catch {
    Write-Error "Errore durante la cancellazione del database '$dbname': $($_.Exception.Message)"
    exit 1
}