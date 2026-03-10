param(
    [string]$source_dir = "configs",
    [string]$dest_dir = "C:\Users\oscar\.gemini\extensions\mcp-toolbox"
)

Write-Host "--- Aggiornamento Estensione Globale SecondBrain ---"

if (-not (Test-Path $dest_dir)) {
    Write-Error "Errore: La cartella dell'estensione non esiste in $dest_dir"
    exit 1
}

Write-Host "Copia dei file configurazione in corso..."

try {
    # Copiamo tutti i file .yaml dalla cartella configs alla cartella dell'estensione
    $yaml_files = Get-ChildItem -Path $source_dir -Filter "*.yaml"
    
    foreach ($f in $yaml_files) {
        Copy-Item -Path $f.FullName -Destination $dest_dir -Force
        Write-Host " - Aggiornato: $($f.Name)"
    }
    
    Write-Host "---"
    Write-Host "[SUCCESS] File YAML sincronizzati con l'estensione globale."
    Write-Host "Riavvia la sessione Gemini CLI per caricare le nuove configurazioni."
} catch {
    Write-Error "Errore durante l'aggiornamento: $($_.Exception.Message)"
    exit 1
}
