# Deployment-Dokumentation für MSSQL API Server

## Namenskonvention

Die ausführbare Datei des MSSQL API Servers trägt immer den Namen `apimsdata.exe`. Dieser Name ist fest definiert und sollte nicht geändert werden, um Kompatibilität mit anderen Systemen und Skripten zu gewährleisten.

## Deployment-Prozess

Der MSSQL API Server wird nach dem Build automatisch in das Verzeichnis `P:\mcp\apims` kopiert. Dieser Prozess wird durch das Skript `deploy.ps1` gesteuert, das folgende Aufgaben ausführt:

1. Erstellen des Zielverzeichnisses, falls es nicht existiert
2. Kopieren der ausführbaren Datei `apimsdata.exe`
3. Kopieren der Konfigurationsdatei `config.ini`
4. Kopieren der Dokumentation und anderer erforderlicher Dateien
5. Erstellen eines Startskripts für einfache Ausführung

## Automatisiertes Deployment

Das Deployment kann auf zwei Arten ausgeführt werden:

1. **Manuell**: Durch Ausführen des Skripts `deploy.ps1` im Projektverzeichnis
2. **Automatisch**: Nach jedem erfolgreichen Build durch Integration in den Build-Prozess

## Ausführen des API-Servers vom Deployment-Verzeichnis

Der API-Server kann direkt vom Deployment-Verzeichnis `P:\mcp\apims` aus gestartet werden:

1. Durch Doppelklick auf `apimsdata.exe`
2. Durch Ausführen des Startskripts `start_server.bat`
3. Über die Kommandozeile mit `P:\mcp\apims\apimsdata.exe`

## Konfiguration

Die Konfigurationsdatei `config.ini` im Deployment-Verzeichnis kann bei Bedarf angepasst werden, um:

- Datenbankverbindungsparameter zu ändern
- Den Server-Port zu ändern (Standard: 7007)
- Debug-Modus zu aktivieren/deaktivieren

## Wartung und Updates

Bei Updates der Software:

1. Das Deployment-Skript überschreibt automatisch die vorhandene Installation
2. Konfigurationsdateien werden nicht überschrieben, wenn sie bereits existieren
3. Ein Backup der vorherigen Version wird erstellt

## Troubleshooting

Falls Probleme beim Starten des Servers auftreten:

1. Prüfen Sie die Logdatei im Verzeichnis `P:\mcp\apims\logs`
2. Stellen Sie sicher, dass die Konfigurationsdatei korrekt ist
3. Überprüfen Sie die Netzwerkverbindung zum SQL Server
4. Stellen Sie sicher, dass der Port 7007 nicht von einer anderen Anwendung verwendet wird

## Letzte Aktualisierung

29.07.2025
