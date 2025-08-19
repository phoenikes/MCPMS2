# MS SQL Server API

Ein Flask-basiertes API-Projekt für die Verbindung zu einem Microsoft SQL Server.

## Features

- Verbindung zu MS SQL Server mit SQLAlchemy 2.0
- REST API für Datenbankoperationen
- **Dynamische Datenbankauswahl** für API-Anfragen
- **Vollständige Datenbankschema-Analyse** mit Tabellen, Feldern, Beziehungen und mehr
- Health-Check-Endpunkte
- CORS-Unterstützung
- Netzwerkzugriff auf Port 7007
- Ausführliches Logging-System mit separaten Log-Dateien
- Automatisierte API-Tests mit Berichterstattung
- MCP-kompatible Endpunkte für externe Tools

## Installation

1. Klone das Repository
2. Installiere Abhängigkeiten: `pip install -r requirements.txt`
3. Konfiguriere die `.env`-Datei
4. Starte den Server: `python app.py`

## API-Endpunkte

### Standard-Endpunkte

- `GET /` - Übersicht
- `GET /health` - Health-Check
- `GET /health/database` - Datenbank-Health-Check
- `GET /api/tools` - Verfügbare Tools
- `POST /api/execute_sql` - SQL ausführen (unterstützt optionalen `database`-Parameter)
- `GET|POST /api/list_tables` - Tabellen auflisten (unterstützt optionalen `database`-Parameter)
- `POST /api/describe_table` - Tabelle beschreiben (unterstützt optionalen `database`-Parameter)
- `GET|POST /api/list_databases` - Datenbanken auflisten
- `POST /api/change_database` - Aktive Datenbank wechseln

### Datenbankschema-API

- `POST /api/schema/analyze` - Vollständige Analyse der Datenbankstruktur
- `POST /api/schema/tables` - Liste aller Tabellen mit Details
- `POST /api/schema/table/<table_name>` - Detaillierte Informationen zu einer Tabelle
- `POST /api/schema/mcp/analyze` - Datenbankschema-Analyse im MCP-Format

### MCP-Format-Endpunkte

- `POST /tools/execute_sql` - SQL ausführen mit MCP-Format-Antwort
- `POST /tools/change_database` - Aktive Datenbank wechseln mit MCP-Format-Antwort

## Verwendung

```bash
# Server starten
python app.py

# Test-Anfrage
curl http://localhost:7007/health

# API-Tests ausführen
python Test/apitest.py

# Vollständigen Testlauf mit HTML-Bericht
python Test/run_tests.py

# Datenbankverbindung testen
python Test/db_connection_test.py
```

## Datenbankverbindung

Die Anwendung verwendet standardmäßig Windows-Authentifizierung für die Verbindung zum SQL Server. Dies kann in der `.env`-Datei angepasst werden:

- `SQL_TRUSTED_CONNECTION=True` - Windows-Authentifizierung
- `SQL_TRUSTED_CONNECTION=False` - SQL Server-Authentifizierung mit Benutzername und Passwort

## Dynamische Datenbankauswahl

Die API unterstützt jetzt die dynamische Auswahl der Zieldatenbank für Abfragen. Dies kann auf zwei Arten erfolgen:

### 1. Temporärer Datenbankwechsel pro Abfrage

Für einzelne Abfragen kann die Zieldatenbank im Request-Body angegeben werden:

```json
{
  "query": "SELECT * FROM users",
  "database": "my_database"
}
```

Dies führt die Abfrage in der angegebenen Datenbank aus, ohne die aktuelle Verbindung dauerhaft zu ändern.

### 2. Permanenter Datenbankwechsel

Um die aktive Datenbank für alle nachfolgenden Abfragen zu ändern, kann der `/api/change_database`-Endpunkt verwendet werden:

```json
{
  "database": "my_database"
}
```

### 3. MCP-Format-Endpunkte

Für externe Tools, die das MCP-Format erwarten, stehen die Endpunkte unter `/tools/` zur Verfügung. Diese geben Ergebnisse im folgenden Format zurück:

```json
{
  "content": [
    {
      "text": "JSON-String mit dem Ergebnis"
    }
  ]
}
```

Beispiele für die Verwendung der dynamischen Datenbankauswahl finden Sie in der Datei `docs/module_mssql.py`.

## Sicherheitshinweise

- Für Produktionsumgebungen sollte eine Authentifizierung und Autorisierung implementiert werden
- API-Schlüssel oder JWT-Token sollten für den Zugriff auf die API verwendet werden
- Die Firewall sollte so konfiguriert sein, dass nur autorisierte Clients auf Port 7007 zugreifen können

## Fehlerbehebung

Häufige Probleme und deren Lösungen:

1. **ODBC-Treiber nicht gefunden**: Stellen Sie sicher, dass der "ODBC Driver 17 for SQL Server" installiert ist
2. **Verbindungsfehler**: Überprüfen Sie die Serveradresse und Datenbanknamen in der `.env`-Datei
3. **Authentifizierungsfehler**: Stellen Sie sicher, dass die Anmeldeinformationen korrekt sind

## Entwicklung und Erweiterung

Die API kann leicht erweitert werden, indem neue Endpunkte in der `routes`-Verzeichnisstruktur hinzugefügt werden.

## Ordnerstruktur

```
mssql-api-server/
├─ app.py                # Hauptanwendung
├─ config.py            # Konfiguration
├─ logging_config.py    # Logging-Konfiguration
├─ requirements.txt     # Abhängigkeiten
├─ .env                 # Umgebungsvariablen
├─ README.md            # Projektdokumentation
├─ docs/                # Dokumentation
│   ├─ API_DOCUMENTATION.md # Ausführliche API-Dokumentation
│   └─ module_mssql.py  # Beispielcode für API-Nutzung
├─ logging/             # Log-Dateien
│   ├─ api_server.log   # Allgemeine Logs
│   ├─ access.log       # API-Zugriffslogs
│   ├─ database.log     # Datenbank-Logs
│   └─ error.log        # Fehlerlogs
├─ routes/              # API-Routen
│   ├─ api_tools.py     # Datenbank-Tools
│   ├─ health.py        # Health-Checks
│   ├─ tools.py         # MCP-Format-Endpunkte
│   └─ schema_api.py    # Datenbankschema-API
├─ services/            # Dienste
│   ├─ database_service.py # Datenbankdienst mit Datenbankwechsel
│   └─ database_schema_service.py # Datenbankschema-Analysedienst
└─ Test/                # Testdateien
    ├─ README.md        # Test-Dokumentation
    ├─ apitest.py       # API-Testskript
    ├─ db_connection_test.py # Datenbankverbindungstest
    ├─ test_database_selection.py # Test für Datenbankauswahl
    ├─ test_schema_api.py # Test für Datenbankschema-API
    ├─ test_client_function.py # Test für Client-Funktionen
    ├─ test_personendaten.py # Test für Personendaten-Tabelle
    └─ run_tests.py     # Test-Runner
```

## Logging-System

Die Anwendung verwendet ein ausführliches Logging-System mit verschiedenen Log-Dateien:

- **api_server.log**: Allgemeine Server-Logs (Start, Konfiguration)
- **access.log**: API-Zugriffslogs (Client-IP, Methode, Pfad, Dauer, User-Agent)
- **database.log**: Datenbank-Logs (Verbindungen, SQL-Fehler)
- **error.log**: Fehlerlogs (Ausnahmen, kritische Fehler)

Die Logs werden im Verzeichnis `logging` gespeichert und können zur Fehlersuche und Überwachung verwendet werden.

## Tests

Im Verzeichnis `Test` befinden sich verschiedene Testskripte:

- **apitest.py**: Testet alle API-Endpunkte und speichert die Ergebnisse
- **db_connection_test.py**: Testet die Datenbankverbindung und zeigt Informationen an
- **run_tests.py**: Führt alle Tests aus und generiert einen HTML-Bericht

Weitere Informationen finden Sie in der README-Datei im Test-Verzeichnis.
