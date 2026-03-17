param (
    [Parameter(Mandatory=$false)]
    [string]$dbname,

    [Parameter(Mandatory=$false)]
    [switch]$all,

    [Parameter(Mandatory=$false)]
    [string]$action = "backup", # backup, restore, list

    [Parameter(Mandatory=$false)]
    [string]$snapshot_id # Necessario per restore
)

$DB_DIR = "dbs"
$BACKUP_DIR = "backups"
$TIMESTAMP = Get-Date -Format "yyyyMMdd_HHmmss"

# Crea la cartella backup se non esiste
if (!(Test-Path $BACKUP_DIR)) {
    New-Item -ItemType Directory -Path $BACKUP_DIR | Out-Null
    Write-Host "[*] Cartella backups creata." -ForegroundColor Cyan
}

function Get-DBFiles($name) {
    $files = @()
    if (Test-Path "$DB_DIR/$name.db") { $files += "$name.db" }
    if (Test-Path "$DB_DIR/${name}_link.db") { $files += "${name}_link.db" }
    return $files
}

if ($action -eq "backup") {
    $targets = @()
    if ($all) {
        $targets = Get-ChildItem -Path $DB_DIR -Filter "*.db" | Where-Object { $_.Name -notlike "*_link.db" -and $_.Name -ne "master_brain.db" } | Select-Object -ExpandProperty Name
        $targets = $targets | ForEach-Object { $_.Replace(".db", "") }
    } elseif ($dbname) {
        $targets = @($dbname)
    } else {
        Write-Error "Specifica -dbname o -all per il backup."
        exit 1
    }

    foreach ($t in $targets) {
        $filesToBackup = Get-DBFiles $t
        foreach ($file in $filesToBackup) {
            $destName = "$TIMESTAMP" + "_" + $file
            Copy-Item -Path "$DB_DIR/$file" -Destination "$BACKUP_DIR/$destName"
            Write-Host "[+] Snapshot creato: $destName" -ForegroundColor Green
        }
    }
}

elseif ($action -eq "list") {
    Write-Host "--- Snapshot Disponibili ---" -ForegroundColor Yellow
    Get-ChildItem -Path $BACKUP_DIR -Filter "*.db" | Select-Object Name, Length, LastWriteTime | Sort-Object LastWriteTime -Descending | Format-Table
}

elseif ($action -eq "restore") {
    if (!$snapshot_id -or !$dbname) {
        Write-Error "Specificare -dbname e -snapshot_id (timestamp) per il ripristino."
        exit 1
    }

    $sourceFile = "$snapshot_id" + "_" + "$dbname.db"
    $sourceLink = "$snapshot_id" + "_" + "${dbname}_link.db"

    if (Test-Path "$BACKUP_DIR/$sourceFile") {
        Copy-Item -Path "$BACKUP_DIR/$sourceFile" -Destination "$DB_DIR/$dbname.db" -Force
        Write-Host "[!] Database $dbname ripristinato allo stato $snapshot_id" -ForegroundColor Yellow
    }

    if (Test-Path "$BACKUP_DIR/$sourceLink") {
        Copy-Item -Path "$BACKUP_DIR/$sourceLink" -Destination "$DB_DIR/${dbname}_link.db" -Force
        Write-Host "[!] Database link di $dbname ripristinato." -ForegroundColor Yellow
    }
}
