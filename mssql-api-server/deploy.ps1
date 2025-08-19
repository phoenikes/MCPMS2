# Deployment-Skript für MSSQL API Server
# Dieses Skript kopiert alle notwendigen Dateien nach P:\mcp\apims
# Autor: Markus
# Datum: 29.07.2025

# Konfiguration
$sourceDir = "$PSScriptRoot\dist"
$targetDir = "P:\mcp\apims"
$exeName = "apimsdata.exe"
$backupDir = "$targetDir\backups\$(Get-Date -Format 'yyyy-MM-dd_HH-mm-ss')"
$logDir = "$targetDir\logs"

# Funktion zum Schreiben von Logmeldungen
function Write-Log {
    param (
        [string]$Message,
        [string]$Level = "INFO"
    )
    
    $timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
    $logMessage = "[$timestamp] [$Level] $Message"
    
    Write-Host $logMessage
    
    # Logdatei schreiben, wenn Logverzeichnis existiert
    if (Test-Path $logDir) {
        $logFile = "$logDir\deployment_$(Get-Date -Format 'yyyy-MM-dd').log"
        Add-Content -Path $logFile -Value $logMessage
    }
}

# Prüfen, ob Quelldateien existieren
if (-not (Test-Path "$sourceDir\$exeName")) {
    Write-Log "FEHLER: Die Quelldatei $sourceDir\$exeName existiert nicht." "ERROR"
    exit 1
}

# Erstellen des Zielverzeichnisses, falls es nicht existiert
if (-not (Test-Path $targetDir)) {
    Write-Log "Erstelle Zielverzeichnis $targetDir"
    New-Item -Path $targetDir -ItemType Directory -Force | Out-Null
}

# Erstellen des Logverzeichnisses, falls es nicht existiert
if (-not (Test-Path $logDir)) {
    Write-Log "Erstelle Logverzeichnis $logDir"
    New-Item -Path $logDir -ItemType Directory -Force | Out-Null
}

# Backup der vorhandenen Installation erstellen, falls vorhanden
if (Test-Path "$targetDir\$exeName") {
    Write-Log "Erstelle Backup der vorhandenen Installation"
    
    # Backup-Verzeichnis erstellen
    if (-not (Test-Path $backupDir)) {
        New-Item -Path $backupDir -ItemType Directory -Force | Out-Null
    }
    
    # Dateien ins Backup-Verzeichnis kopieren
    Get-ChildItem -Path $targetDir -Exclude "backups", "logs" | Copy-Item -Destination $backupDir -Recurse -Force
    Write-Log "Backup erstellt in $backupDir"
}

# Kopieren der ausführbaren Datei
Write-Log "Kopiere $exeName nach $targetDir"
Copy-Item -Path "$sourceDir\$exeName" -Destination "$targetDir\$exeName" -Force

# Kopieren der Konfigurationsdatei, wenn sie nicht existiert
if (-not (Test-Path "$targetDir\config.ini")) {
    Write-Log "Kopiere config.ini nach $targetDir"
    Copy-Item -Path "$sourceDir\config.ini" -Destination "$targetDir\config.ini" -Force
} else {
    Write-Log "Konfigurationsdatei existiert bereits und wird nicht überschrieben"
}

# Kopieren der README-Datei
Write-Log "Kopiere README.md nach $targetDir"
Copy-Item -Path "$sourceDir\README.md" -Destination "$targetDir\README.md" -Force

# Kopieren der Dokumentation
$docsDir = "$PSScriptRoot\docs"
if (Test-Path $docsDir) {
    Write-Log "Kopiere Dokumentation nach $targetDir\docs"
    
    if (-not (Test-Path "$targetDir\docs")) {
        New-Item -Path "$targetDir\docs" -ItemType Directory -Force | Out-Null
    }
    
    Copy-Item -Path "$docsDir\*" -Destination "$targetDir\docs" -Recurse -Force
}

# Erstellen eines Startskripts
$startScriptContent = @"
@echo off
echo Starte MSSQL API Server...
start "" "$exeName"
echo Server gestartet auf http://localhost:7007
"@

Write-Log "Erstelle Startskript start_server.bat"
Set-Content -Path "$targetDir\start_server.bat" -Value $startScriptContent

Write-Log "Deployment abgeschlossen. Der Server kann jetzt über $targetDir\$exeName oder $targetDir\start_server.bat gestartet werden."
