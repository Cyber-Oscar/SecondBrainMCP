param(
    [Parameter(Mandatory=$true)]
    [ValidateSet("start", "stop")]
    [string]$action
)

$PORT = 8001
$URL = "http://localhost:$PORT/"

function Stop-ProcessOnPort([int]$port) {
    Write-Host "Checking port $port..."
    $connection = Get-NetTCPConnection -LocalPort $port -ErrorAction SilentlyContinue
    if ($connection) {
        $pids = $connection | Select-Object -ExpandProperty OwningProcess -Unique
        foreach ($p in $pids) {
            Write-Host "Stopping process $p on port $port..."
            Stop-Process -Id $p -Force -ErrorAction SilentlyContinue
        }
    } else {
        Write-Host "Port $port is already free."
    }
}

if ($action -eq "start") {
    Write-Host "Starting Unified SecondBrain Visualization (Single Port 8001)..."
    
    # 1. Ensure port is free
    Stop-ProcessOnPort $PORT

    # 2. Start Datasette with static and templates
    Write-Host "Launching Datasette with --static and --template-dir..."
    Start-Process -FilePath "datasette" -ArgumentList "dbs/", "--port", "$PORT", "--cors", "--static", "static:static", "--template-dir", "templates" -WindowStyle Hidden

    # 3. Wait for initialization
    Write-Host "Waiting for server to initialize..."
    Start-Sleep -Seconds 3

    # 4. Open Browser
    Write-Host "Opening SecondBrain UI: $URL"
    Start-Process $URL

    Write-Host "Visualization service started successfully on port $PORT."
}
elseif ($action -eq "stop") {
    Write-Host "Stopping Visualization Service..."
    Stop-ProcessOnPort $PORT
    Write-Host "Service stopped."
}
