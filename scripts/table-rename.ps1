param([string]$db_path, [string]$old_name, [string]$new_name)

if ([string]::IsNullOrWhiteSpace($db_path) -or [string]::IsNullOrWhiteSpace($old_name) -or [string]::IsNullOrWhiteSpace($new_name)) {
    Write-Error "Errore: Percorso database, vecchio nome e nuovo nome non possono essere vuoti."
    exit 1
}

if (-not (Test-Path $db_path)) {
    Write-Error "Errore: Il database '$db_path' non esiste."
    exit 1
}

try {
    & sqlite3 $db_path "ALTER TABLE $old_name RENAME TO $new_name;"
    Write-Host "Tabella '$old_name' rinominata in '$new_name' con successo."
} catch {
    Write-Error "Errore durante la ridenominazione della tabella '$old_name': $($_.Exception.Message)"
    exit 1
}