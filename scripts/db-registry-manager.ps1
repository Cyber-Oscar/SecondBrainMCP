param(
    [string]$db_id,
    [string]$status, # "enabled" or "disabled"
    [switch]$list,
    [switch]$get_path # Returns the path for a given ID
)

$registry_path = "configs/db-registry.yaml"

if (-not (Test-Path $registry_path)) {
    Write-Error "Error: Registry file not found at $registry_path"
    exit 1
}

$content = Get-Content -Path $registry_path -Raw

if ($list) {
    Write-Host "--- Database Registry (Connection Codes) ---"
    # Extract ID, Name, and Status using regex
    $matches = [regex]::Matches($content, '  (?<id>DB\d+):\s+name:\s+(?<name>\w+)\s+path:\s+(?<path>[\w\./\\]+)\s+status:\s+(?<status>\w+)')
    foreach ($m in $matches) {
        Write-Host "Code: $($m.Groups['id'].Value) | Name: $($m.Groups['name'].Value) | Status: $($m.Groups['status'].Value)"
    }
    return
}

if ($get_path) {
    if ([string]::IsNullOrWhiteSpace($db_id)) { Write-Error "ID required"; exit 1 }
    $pattern = "(?s)  ${db_id}:.*?path:\s+(?<path>[\w\./\\]+).*?status:\s+(?<status>\w+)"
    if ($content -match $pattern) {
        if ($Matches['status'] -eq "disabled") {
            Write-Error "Error: Database '$db_id' is disabled."
            exit 1
        }
        Write-Output $Matches['path']
    } else {
        Write-Error "Error: Database ID '$db_id' not found."
        exit 1
    }
    return
}

if ([string]::IsNullOrWhiteSpace($db_id) -or [string]::IsNullOrWhiteSpace($status)) {
    Write-Error "Error: Provide -db_id and -status."
    exit 1
}

# Update status
$entry_regex = "(${db_id}:.*?status:\s+)(\w+)"
if ($content -match $entry_regex) {
    $new_content = [regex]::Replace($content, $entry_regex, { param($m) $m.Groups[1].Value + $status })
    $new_content | Out-File -FilePath $registry_path -Encoding utf8
    Write-Host "Status for '$db_id' updated to '$status'."
} else {
    Write-Error "Error: ID '$db_id' not found."
    exit 1
}
