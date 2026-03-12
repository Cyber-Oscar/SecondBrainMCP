param(
    [string]$source_dir = ".",
    [string]$dest_dir = "C:\Users\oscar\.gemini\extensions\SecondBrain"
)

Write-Host "--- Packaging Estensione Globale: SecondBrain ---"

# 1. Creazione Struttura Cartelle
$sub_dirs = "configs", "scripts", "dbs"
foreach ($sub in $sub_dirs) {
    $path = Join-Path $dest_dir $sub
    if (-not (Test-Path $path)) {
        New-Item -ItemType Directory -Path $path -Force | Out-Null
        Write-Host "[OK] Cartella creata: $sub"
    }
}

# 2. Sincronizzazione File YAML (Configurazioni)
Write-Host "Sincronizzazione Configurazioni (configs/*.yaml)..."
Get-ChildItem -Path (Join-Path $source_dir "configs") -Filter "*.yaml" | ForEach-Object {
    Copy-Item -Path $_.FullName -Destination (Join-Path $dest_dir "configs") -Force
    Write-Host " - OK: $($_.Name)"
}

# 3. Sincronizzazione Script (PowerShell e Python)
Write-Host "Sincronizzazione Script (scripts/*)..."
Get-ChildItem -Path (Join-Path $source_dir "scripts") -Include "*.ps1","*.py" -Recurse | ForEach-Object {
    Copy-Item -Path $_.FullName -Destination (Join-Path $dest_dir "scripts") -Force
    Write-Host " - OK: $($_.Name)"
}

# 4. Copia Binary e Context
Write-Host "Copia Binary e File di Struttura..."
if (Test-Path (Join-Path $source_dir "toolbox.exe")) {
    Copy-Item -Path (Join-Path $source_dir "toolbox.exe") -Destination $dest_dir -Force
    Write-Host " - OK: toolbox.exe"
}
if (Test-Path (Join-Path $source_dir "secondbrainstruct")) {
    Copy-Item -Path (Join-Path $source_dir "secondbrainstruct") -Destination $dest_dir -Force
    Write-Host " - OK: secondbrainstruct"
}
<<<<<<< HEAD
=======
if (Test-Path (Join-Path $source_dir "tools.yaml")) {
    Copy-Item -Path (Join-Path $source_dir "tools.yaml") -Destination $dest_dir -Force
    Write-Host " - OK: tools.yaml"
}
>>>>>>> feature/testComandi

# 5. Generazione gemini-extension.json (Manifest dell'estensione)
# Usiamo stringhe semplici per evitare problemi di escaping con PowerShell
$manifest = '{
  "name": "SecondBrain",
  "version": "1.0.0",
  "description": "Personal Knowledge Management (PKM) System for AI Agents",
  "mcpServers": {
    "second_brain": {
      "command": "${extensionPath}${/}toolbox.exe",
      "args": [
        "--stdio",
<<<<<<< HEAD
=======
        "--tools-file",
        "${extensionPath}${/}tools.yaml",
>>>>>>> feature/testComandi
        "--tools-folder",
        "${extensionPath}${/}configs",
        "--cwd",
        "${extensionPath}"
      ]
    }
  },
  "contextFileName": "secondbrainstruct"
}'

$manifest | Out-File -FilePath (Join-Path $dest_dir "gemini-extension.json") -Encoding utf8

Write-Host "---"
Write-Host "[SUCCESS] Estensione SecondBrain pacchettizzata in: $dest_dir"
Write-Host "Riavvia Gemini CLI per caricare l'estensione globale."
