# Build und Deployment-Skript für MSSQL API Server
# Dieses Skript erstellt die EXE-Datei und führt das Deployment aus
# Autor: Markus
# Datum: 29.07.2025

# Konfiguration
$projectDir = $PSScriptRoot
$exeName = "apimsdata"

# Funktion zum Schreiben von Logmeldungen
function Write-Log {
    param (
        [string]$Message,
        [string]$Level = "INFO"
    )
    
    $timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
    $logMessage = "[$timestamp] [$Level] $Message"
    
    Write-Host $logMessage
}

# Build-Prozess starten
Write-Log "Starte Build-Prozess für $exeName.exe"

try {
    # PyInstaller ausführen
    Write-Log "Führe PyInstaller aus..."
    & pyinstaller --onefile --name $exeName "$projectDir\app.py"
    
    if ($LASTEXITCODE -ne 0) {
        Write-Log "FEHLER: PyInstaller ist mit Fehlercode $LASTEXITCODE fehlgeschlagen." "ERROR"
        exit 1
    }
    
    Write-Log "Build erfolgreich abgeschlossen. Die ausführbare Datei wurde erstellt: $projectDir\dist\$exeName.exe"
    
    # Deployment ausführen
    Write-Log "Starte Deployment-Prozess..."
    & "$projectDir\deploy.ps1"
    
    if ($LASTEXITCODE -ne 0) {
        Write-Log "FEHLER: Deployment ist mit Fehlercode $LASTEXITCODE fehlgeschlagen." "ERROR"
        exit 1
    }
    
    Write-Log "Build und Deployment erfolgreich abgeschlossen."
} catch {
    Write-Log "FEHLER: Ein unerwarteter Fehler ist aufgetreten: $_" "ERROR"
    exit 1
}
