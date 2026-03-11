param(
    [string]$db_path,
    [string]$tablename,
    [string]$action # "lock", "unlock", "status"
)

if ([string]::IsNullOrWhiteSpace($db_path) -or -not (Test-Path $db_path)) {
    Write-Error "Errore: Percorso database non valido."
    exit 1
}

# Assicuriamoci che _metadata esista
& sqlite3 $db_path "CREATE TABLE IF NOT EXISTS _metadata (key TEXT PRIMARY KEY, value TEXT);"

$key = if ([string]::IsNullOrWhiteSpace($tablename)) { "lock:db" } else { "lock:table:$tablename" }
$target_name = if ([string]::IsNullOrWhiteSpace($tablename)) { "l'intero database" } else { "la tabella '$tablename'" }

switch ($action) {
    "lock" {
        & sqlite3 $db_path "INSERT OR REPLACE INTO _metadata (key, value) VALUES ('$key', 'true');"
        Write-Host "[LOCKED] $target_name è ora protetto contro l'eliminazione."
    }
    "unlock" {
        & sqlite3 $db_path "DELETE FROM _metadata WHERE key = '$key';"
        Write-Host "[UNLOCKED] La protezione per $target_name è stata rimossa."
    }
    "status" {
        $status = & sqlite3 $db_path "SELECT value FROM _metadata WHERE key = '$key';"
        if ($status -eq "true") {
            Write-Host "Stato: PROTETTO (LOCKED)"
        } else {
            Write-Host "Stato: LIBERO (UNLOCKED)"
        }
    }
}
