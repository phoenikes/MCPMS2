# MS SQL Server API - Test-Tools

Dieser Ordner enthält verschiedene Test-Tools für die MS SQL Server API.

## Verfügbare Test-Tools

### 1. API-Test (`apitest.py`)

Dieses Skript testet alle API-Endpunkte der MS SQL Server API und protokolliert die Ergebnisse.

**Verwendung:**
```bash
python apitest.py
```

**Funktionen:**
- Testet alle API-Endpunkte (GET und POST)
- Überprüft Antwortcodes und Inhalte
- Protokolliert Ergebnisse in der Konsole
- Speichert detaillierte Ergebnisse in `api_test_results.json`

### 2. Datenbankverbindungstest (`db_connection_test.py`)

Dieses Skript testet die Verbindung zur Datenbank und zeigt detaillierte Informationen an.

**Verwendung:**
```bash
python db_connection_test.py
```

**Funktionen:**
- Testet die Verbindung zur konfigurierten Datenbank
- Zeigt SQL Server Version und aktuelle Datenbank an
- Listet alle verfügbaren Datenbanken auf
- Listet Tabellen in der aktuellen Datenbank auf
- Protokolliert ausführliche Verbindungsinformationen im Logging-Verzeichnis

### 3. Test-Runner (`run_tests.py`)

Dieses Skript führt alle Tests aus und generiert einen HTML-Bericht.

**Verwendung:**
```bash
python run_tests.py
```

**Funktionen:**
- Führt den API-Test aus
- Generiert einen HTML-Bericht mit den Testergebnissen
- Speichert den Bericht im Test-Verzeichnis

## Ausgabedateien

- `api_test_results.json`: Enthält die detaillierten Ergebnisse des API-Tests
- `test_report_YYYYMMDD_HHMMSS.html`: HTML-Bericht mit den Testergebnissen

## Logging

Alle Tests protokollieren ihre Aktivitäten im Logging-Verzeichnis:
- `logging/api_server.log`: Allgemeine Server-Logs
- `logging/database.log`: Datenbankverbindungs-Logs
- `logging/access.log`: API-Zugriffs-Logs
- `logging/error.log`: Fehler-Logs

## Hinweise

- Die Tests verwenden die Konfiguration aus der `.env`-Datei im Hauptverzeichnis
- Stellen Sie sicher, dass der Server läuft, bevor Sie die Tests ausführen
- Die Tests können jederzeit ausgeführt werden, um die API-Funktionalität zu überprüfen
