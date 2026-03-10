param(
    [string]$dbname,
    [string]$action, # "add", "remove", "set", "get", "list"
    [string]$tag,    # Usato per add, remove, list
    [string]$tags    # Usato per set (lista separata da virgole)
)

$config_dir = "configs"

# --- Azione: LIST (Filtra i database per tag) ---
if ($action -eq "list") {
    if ([string]::IsNullOrWhiteSpace($tag)) { Write-Error "Errore: Fornire -tag per filtrare la ricerca."; exit 1 }
    Write-Host "--- Database con Tag: $tag ---"
    $files = Get-ChildItem -Path $config_dir -Filter "db-*.yaml"
    $found = $false
    foreach ($f in $files) {
        $content = Get-Content $f.FullName -Raw
        # Regex per trovare il tag esatto evitando match parziali (es. "test" non deve matchare "testdb")
        if ($content -match "(?m)^# Tags:.*?\b$tag\b") {
            $name = $f.BaseName.Replace("db-", "")
            Write-Host " - $name"
            $found = $true
        }
    }
    if (-not $found) { Write-Host "Nessun database trovato con questo tag." }
    return
}

# Per le altre azioni è necessario il nome del database
if ([string]::IsNullOrWhiteSpace($dbname)) { Write-Error "Errore: Fornire -dbname."; exit 1 }
$yaml_path = Join-Path $config_dir "db-$dbname.yaml"

if (-not (Test-Path $yaml_path)) {
    Write-Error "Errore: Configurazione per '$dbname' non trovata in $yaml_path."
    exit 1
}

$content = Get-Content $yaml_path
$tag_line_index = -1
for ($i = 0; $i -lt $content.Count; $i++) {
    if ($content[$i] -match "^# Tags:") {
        $tag_line_index = $i
        break
    }
}

$current_tags = @()
if ($tag_line_index -ge 0) {
    $current_tags_str = $content[$tag_line_index].Replace("# Tags:", "").Trim()
    if (-not [string]::IsNullOrWhiteSpace($current_tags_str)) {
        $current_tags = $current_tags_str -split "," | ForEach-Object { $_.Trim() } | Where-Object { $_ -ne "" }
    }
}

switch ($action) {
    "get" {
        if ($tag_line_index -ge 0) {
            Write-Output $content[$tag_line_index].Replace("# Tags:", "").Trim()
        } else {
            Write-Output ""
        }
    }
    "set" {
        $new_tags_str = "# Tags: $tags"
        if ($tag_line_index -ge 0) {
            $content[$tag_line_index] = $new_tags_str
        } else {
            # Inserisce dopo la prima riga di intestazione
            $content = @($content[0], $new_tags_str) + $content[1..($content.Count-1)]
        }
        $content | Out-File -FilePath $yaml_path -Encoding utf8
        Write-Host "Tag per '$dbname' impostati a: $tags"
    }
    "add" {
        if ($current_tags -notcontains $tag) {
            $current_tags += $tag
            $new_tags_str = "# Tags: " + ($current_tags -join ", ")
            if ($tag_line_index -ge 0) {
                $content[$tag_line_index] = $new_tags_str
            } else {
                $content = @($content[0], $new_tags_str) + $content[1..($content.Count-1)]
            }
            $content | Out-File -FilePath $yaml_path -Encoding utf8
            Write-Host "Tag '$tag' aggiunto a '$dbname'."
        } else {
            Write-Host "Il tag '$tag' è già presente per '$dbname'."
        }
    }
    "remove" {
        if ($current_tags -contains $tag) {
            $current_tags = $current_tags | Where-Object { $_ -ne $tag }
            if ($current_tags.Count -gt 0) {
                $new_tags_str = "# Tags: " + ($current_tags -join ", ")
                $content[$tag_line_index] = $new_tags_str
            } else {
                # Rimuove la riga dei tag se non ne rimangono
                $new_content = @()
                for ($i = 0; $i -lt $content.Count; $i++) {
                    if ($i -ne $tag_line_index) { $new_content += $content[$i] }
                }
                $content = $new_content
            }
            $content | Out-File -FilePath $yaml_path -Encoding utf8
            Write-Host "Tag '$tag' rimosso da '$dbname'."
        } else {
            Write-Host "Tag '$tag' non trovato per '$dbname'."
        }
    }
    default {
        Write-Error "Azione non valida: $action. Usa get, set, add, remove, o list."
    }
}
