# MS SQL Server API - Ausführbare Anwendung

## Übersicht

Diese Dokumentation beschreibt die Verwendung der ausführbaren Version des MS SQL Server API-Servers. Die EXE-Datei ermöglicht es, den API-Server ohne installierte Python-Umgebung zu starten und zu betreiben.

## Voraussetzungen

- Windows-Betriebssystem
- Microsoft SQL Server ODBC-Treiber (ODBC Driver 17 for SQL Server empfohlen)
- Netzwerkzugriff auf den MS SQL Server

## Installation

1. Entpacken Sie das Archiv in ein beliebiges Verzeichnis
2. Stellen Sie sicher, dass die `.env`-Datei korrekt konfiguriert ist
3. Führen Sie `start_api_server.bat` aus, um den Server zu starten

## Konfiguration

Die Konfiguration erfolgt über die `.env`-Datei im Hauptverzeichnis. Folgende Parameter können angepasst werden:

```
# Server-Konfiguration
SERVER_HOST=0.0.0.0
SERVER_PORT=7007
DEBUG=False

# Datenbank-Konfiguration
SERVER_NAME=localhost
DATABASE_NAME=master
SQL_TRUSTED_CONNECTION=True
SQL_USERNAME=
SQL_PASSWORD=
DB_DRIVER=ODBC Driver 17 for SQL Server
```

## Verzeichnisstruktur

```
apimsdata/
├── apimsdata.exe              # Hauptanwendung
├── start_api_server.bat       # Startskript
├── .env                       # Konfigurationsdatei
├── logging_config.py          # Logging-Konfiguration
├── logging/                   # Verzeichnis für Logdateien
├── routes/                    # API-Routen
├── services/                  # Service-Module
└── docs/                      # Dokumentation
```

## Funktionen

Die ausführbare Version bietet alle Funktionen der Python-Version:

- SQL-Abfragen ausführen
- Datenbanken und Tabellen auflisten
- Tabellen beschreiben
- Datenbankschema analysieren
- Datenbank-Backups erstellen
- Upsert-Operationen durchführen

## Backup-Funktion

Die Backup-Funktion erstellt Sicherungen von MS SQL Server-Datenbanken:

1. Der angegebene Pfad muss für den SQL Server-Dienst zugänglich sein
2. Bei Zugriffsproblemen wird automatisch der SQL Server-Standardpfad verwendet
3. Die Backup-Datei erhält automatisch die Endung `.bak`

Beispiel-API-Aufruf:
```json
POST /api/backup_database
{
  "database": "SuPDatabase",
  "backup_path": "C:\\Temp",
  "backup_filename": "backup_20250728"
}
```

## Logging

Alle Aktivitäten werden im Verzeichnis `logging/` protokolliert:

- api.log: API-Anfragen und -Antworten
- database.log: Datenbankoperationen
- error.log: Fehler und Ausnahmen
- query.log: SQL-Abfragen
- access.log: Zugriffe auf den API-Server
- performance.log: Leistungsdaten

## Fehlerbehebung

Bei Problemen:

1. Überprüfen Sie die Logdateien im Verzeichnis `logging/`
2. Stellen Sie sicher, dass die ODBC-Treiber korrekt installiert sind
3. Überprüfen Sie die Netzwerkverbindung zum SQL Server
4. Stellen Sie sicher, dass die Benutzeranmeldedaten korrekt sind

## Support

Bei Fragen oder Problemen wenden Sie sich an:
- E-Mail: support@windsurf.de
- Telefon: +49 123 456789

---

© 2025 Windsurf Engineering GmbH
