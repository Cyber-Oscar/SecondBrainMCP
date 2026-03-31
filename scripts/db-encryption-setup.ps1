param(
    [switch]$force_install
)

Write-Host "--- SQLCipher Setup for SecondBrain ---"

# 1. Verifica se sqlcipher è già presente
$sqlcipher_exe = Get-Command "sqlcipher" -ErrorAction SilentlyContinue
if ($sqlcipher_exe -and -not $force_install) {
    Write-Host "[OK] SQLCipher trovato in: $($sqlcipher_exe.Source)"
    exit 0
}

Write-Host "[!] SQLCipher non trovato. Procedo con l'installazione suggerita..."

# 2. Verifica Node.js (Metodo più veloce per Windows CLI)
$node_check = Get-Command "node" -ErrorAction SilentlyContinue
if ($node_check) {
    Write-Host "Node.js rilevato. Installazione di sqlcipher-cli tramite npm..."
    try {
        npm install -g sqlcipher-cli
        Write-Host "[SUCCESS] SQLCipher CLI installato via npm."
        exit 0
    } catch {
        Write-Warning "Errore durante l'installazione npm. Provo metodo alternativo..."
    }
}

# 3. Metodo Alternativo: Download Binario Statico (Simulazione per ora, chiede conferma)
Write-Host "`nNon è stato possibile installare SQLCipher automaticamente."
Write-Host "Per favore, scarica il binario statico per Windows da qui:"
Write-Host "https://github.com/Katecca/sqlcipher-static-binary/releases"
Write-Host "Estrai l'eseguibile e aggiungilo al tuo PATH di sistema."
Write-Host "---"
exit 1
