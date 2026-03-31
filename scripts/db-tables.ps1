param([string]$db_path)

if ([string]::IsNullOrWhiteSpace($db_path)) {
    Write-Error "Errore: Il percorso del database non può essere vuoto."
    exit 1
}

if ($db_path.Contains("..")) {
    Write-Error "Errore: Il percorso del database contiene caratteri non validi."
    exit 1
}

if (-not (Test-Path $db_path)) {
    Write-Error "Errore: Il database '$db_path' non esiste."
    exit 1
}

try {
    if (-not (Get-Command sqlite3 -ErrorAction SilentlyContinue)) {
        Write-Error "Errore: Il comando 'sqlite3' non è stato trovato."
        exit 1
    }

    & sqlite3 $db_path "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' AND name NOT LIKE '_metadata';"

} catch {
    Write-Error "Errore durante il recupero delle tabelle: $($_.Exception.Message)"
    exit 1
}
