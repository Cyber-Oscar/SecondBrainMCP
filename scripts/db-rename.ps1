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

$old_path = Join-Path (Get-Item -Path ".").FullName "dbs" "$old_name.db"
$new_path = Join-Path (Get-Item -Path ".").FullName "dbs" "$new_name.db"

if (-not (Test-Path $old_path)) {
    Write-Error "Errore: Il database '$old_name' non esiste in '$old_path'."
    exit 1
}

if (Test-Path $new_path) {
    Write-Error "Errore: Esiste già un database con il nome '$new_name' in '$new_path'."
    exit 1
}

Write-Host "Rinomina il database SQLite da '$old_name' a '$new_name'"

try {
    Rename-Item $old_path $new_path -Force
    Write-Host "Database '$old_name' rinominato con successo in '$new_name'."
} catch {
    Write-Error "Errore durante la rinomina del database '$old_name' a '$new_name': $($_.Exception.Message)"
    exit 1
}