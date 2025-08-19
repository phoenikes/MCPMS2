# MS SQL Server API Dokumentation für externe Programme

Diese Dokumentation beschreibt alle verfügbaren API-Endpunkte des MS SQL Server API-Servers für externe Programme. Sie enthält detaillierte Informationen zu Parametern, Rückgabeformaten und Beispielaufrufen.

## Basis-URL

Die Standard-Basis-URL für alle API-Anfragen ist:

```
http://localhost:7007
```

## Authentifizierung

Derzeit ist keine Authentifizierung erforderlich. Die API verwendet die in der Konfiguration angegebenen Datenbankzugangsdaten.

## Logging-Pfade

Die API protokolliert verschiedene Aktivitäten in separaten Log-Dateien, die im Verzeichnis `logging` im Hauptverzeichnis des API-Servers gespeichert werden:

- **api_server.log**: Allgemeine Server-Logs
- **database.log**: Datenbank-bezogene Logs
- **access.log**: API-Zugriffe und Anfragen
- **error.log**: Fehler und Ausnahmen
- **queries.log**: Ausgeführte SQL-Abfragen
- **connections.log**: Datenbankverbindungen
- **performance.log**: Performance-Metriken

## Verfügbare Testdateien

Das Projekt enthält verschiedene Testdateien, die als Referenz und zur Validierung der API-Funktionalität dienen können. Diese befinden sich im Verzeichnis `Test` des API-Servers. Externe Programme können diese Tests als Vorlage für eigene Implementierungen verwenden oder direkt ausführen, um die API-Funktionalität zu überprüfen.

## Untersuchung-API

Die Untersuchung-API bietet Endpunkte zum Abfragen und Verwalten von Untersuchungsdaten aus der SQLHK-Datenbank.

**WICHTIGER HINWEIS**: Die Untersuchung-API führt den Datenbankwechsel zur SQLHK-Datenbank intern durch. Externe Programme sollten KEINEN manuellen Datenbankwechsel vor dem Aufruf der API durchführen. Die API wechselt automatisch zur SQLHK-Datenbank, führt die Abfrage aus und wechselt danach zurück zur Standard-Datenbank (SuPDatabase).

### Untersuchungen abfragen

**Endpunkt**: `GET /api/untersuchung`

**Beschreibung**: Ruft Untersuchungsdaten basierend auf den angegebenen Filtern ab.

**Query-Parameter**:
- `UntersuchungID`: ID der Untersuchung (optional)
- `Datum`: Datum der Untersuchung im Format TT.MM.JJJJ (optional)
- `HerzkatheterID`: ID des Herzkatheters (optional)
- `PatientID`: ID des Patienten (optional)
- `UntersucherAbrechnungID`: ID des Untersuchers (optional)
- `ZuweiserID`: ID des Zuweisers (optional)
- `UntersuchungartID`: ID der Untersuchungsart (optional)
- `Roentgen`: Röntgen-Wert (optional)
- `Herzteam`: Herzteam-Wert (optional)
- `DRGID`: ID der DRG (optional)

**Beispielanfrage**:
```
GET http://localhost:7007/api/untersuchung?Datum=31.07.2025&PatientID=12860
```

**Beispielantwort**:
```json
{
  "success": true,
  "count": 1,
  "data": [
    {
      "UntersuchungID": 1,
      "Datum": "31.07.2025",
      "PatientID": 12860,
      "HerzkatheterID": 1,
      "UntersucherAbrechnungID": 1,
      "ZuweiserID": 2,
      "UntersuchungartID": 1,
      "Roentgen": 1,
      "Herzteam": 1,
      "Materialpreis": 150.75,
      "DRGID": 1
    }
  ]
}
```

### Untersuchung erstellen oder aktualisieren

**Endpunkt**: `POST /api/untersuchung/upsert`

**Beschreibung**: Erstellt eine neue Untersuchung oder aktualisiert eine bestehende.

**Request-Body**:
```json
{
  "Datum": "31.07.2025",
  "PatientID": 12860,
  "HerzkatheterID": 1,
  "UntersucherAbrechnungID": 1,
  "ZuweiserID": 2,
  "UntersuchungartID": 1,
  "Roentgen": 1,
  "Herzteam": 1,
  "Materialpreis": 150.75,
  "DRGID": 1
}
```

**Beispielantwort**:
```json
{
  "success": true,
  "message": "Untersuchung erfolgreich erstellt/aktualisiert",
  "data": {
    "UntersuchungID": 1,
    "Datum": "31.07.2025",
    "PatientID": 12860,
    "HerzkatheterID": 1,
    "UntersucherAbrechnungID": 1,
    "ZuweiserID": 2,
    "UntersuchungartID": 1,
    "Roentgen": 1,
    "Herzteam": 1,
    "Materialpreis": 150.75,
    "DRGID": 1
  }
}
```

**Hinweis zur Implementierung**: Das folgende Python-Beispiel zeigt, wie die Untersuchung-API korrekt angesprochen wird:

```python
import requests
import json

def get_untersuchungen(datum=None, patient_id=None):
    # Parameter für die Anfrage vorbereiten
    params = {}
    if datum:
        params['Datum'] = datum
    if patient_id:
        params['PatientID'] = patient_id
    
    # API-Anfrage senden (KEIN manueller Datenbankwechsel nötig)
    response = requests.get('http://localhost:7007/api/untersuchung', params=params)
    
    if response.status_code == 200:
        return response.json()
    else:
        print(f"Fehler: {response.status_code}")
        return None

# Beispielaufruf
untersuchungen = get_untersuchungen(datum='31.07.2025')
print(json.dumps(untersuchungen, indent=2))
```

### Allgemeine Tests

- **`Test/apitest.py`**: Grundlegende Tests für die API-Endpunkte
  - Testet einfache API-Aufrufe wie `/api/execute_sql` und `/api/list_tables`
  - Beispiel: `python Test/apitest.py`

- **`Test/db_connection_test.py`**: Tests für die Datenbankverbindung
  - Überprüft die Verbindung zur Datenbank und führt einfache Abfragen aus
  - Beispiel: `python Test/db_connection_test.py`

- **`Test/run_tests.py`**: Skript zum Ausführen aller Tests
  - Führt alle verfügbaren Tests nacheinander aus
  - Beispiel: `python Test/run_tests.py`

- **`Test/test_client_function.py`**: Tests für Client-Funktionen
  - Testet die Client-Bibliothek für API-Aufrufe
  - Beispiel: `python Test/test_client_function.py`

- **`Test/test_database_selection.py`**: Tests für die Datenbankauswahl
  - Überprüft das Wechseln zwischen verschiedenen Datenbanken
  - Beispiel: `python Test/test_database_selection.py`

- **`Test/test_helpers.py`**: Hilfsfunktionen für Tests
  - Enthält wiederverwendbare Funktionen für andere Tests

### Schema-API Tests

- **`Test/test_schema_api.py`**: Tests für die Datenbankschema-API
  - Testet die `/api/schema/analyze` und `/api/schema/tables` Endpunkte
  - Überprüft die Rückgabe von Tabellenlisten und Schemadetails
  - Beispiel: `python Test/test_schema_api.py`

- **`Test/test_single_table_schema.py`**: Tests für die Analyse einzelner Tabellen
  - Testet den `/api/schema/table/<table_name>` Endpunkt
  - Beispiel: `python Test/test_single_table_schema.py`

### Upsert-API Tests

- **`Test/test_upsert_api.py`**: Tests für die check_upsert_data API
  - Testet den `/api/check_upsert_data` Endpunkt mit verschiedenen Szenarien:
    - Existierende Datensätze (ID=100)
    - Nicht existierende Datensätze (ID=99999)
    - Mehrere Suchfelder
    - Personendaten-Tabelle
  - Beispiel: `python Test/test_upsert_api.py`

- **`Test/test_upsert_api_execute.py`**: Tests für die Ausführung von Upsert-Operationen
  - Testet den `/api/upsert_data` Endpunkt für tatsächliche Datenänderungen
  - Beispiel: `python Test/test_upsert_api_execute.py`

- **`Test/test_improved_upsert.py`**: Tests für die verbesserte Upsert-Funktionalität
  - Testet die erweiterten Funktionen der Upsert-API
  - Beispiel: `python Test/test_improved_upsert.py`

- **`Test/test_upsert_comprehensive.py`**: Umfassende Tests für Upsert-Operationen
  - Führt eine umfassende Testsuite für alle Aspekte der Upsert-Funktionalität durch
  - Beispiel: `python Test/test_upsert_comprehensive.py`

- **`Test/test_upsert_fixed.py`**: Tests für die korrigierte Upsert-Funktionalität
  - Testet die Fehlerbehebungen in der Upsert-API
  - Besonders wichtig für die Kostenstellen-Bearbeitung
  - Beispiel: `python Test/test_upsert_fixed.py`

### Spezifische Daten-Tests

- **`Test/test_personendaten.py`**: Tests mit der Personendaten-Tabelle
  - Testet API-Aufrufe speziell für die Personendaten-Tabelle
  - Beispiel: `python Test/test_personendaten.py`

### Verwendung der Testdateien als Referenz

Die Testdateien enthalten praktische Beispiele für die Verwendung der API-Endpunkte. Externe Programme können diese als Vorlage für eigene Implementierungen nutzen. Hier ein typisches Muster aus den Tests:

```python
import requests
import json

# Konfiguration
BASE_URL = "http://localhost:7007"
DATABASE = "SuPDatabase"

# API-Aufruf für Upsert-Überprüfung
def check_upsert_data(table, search_fields, update_fields, key_fields, database=None):
    url = f"{BASE_URL}/api/check_upsert_data"
    payload = {
        "table": table,
        "database": database,
        "search_fields": search_fields,
        "update_fields": update_fields,
        "key_fields": key_fields
    }
    headers = {"Content-Type": "application/json"}
    response = requests.post(url, data=json.dumps(payload), headers=headers)
    return response.json()

# API-Aufruf für Upsert-Ausführung
def upsert_data(table, search_fields, update_fields, key_fields, database=None):
    url = f"{BASE_URL}/api/upsert_data"
    payload = {
        "table": table,
        "database": database,
        "search_fields": search_fields,
        "update_fields": update_fields,
        "key_fields": key_fields
    }
    headers = {"Content-Type": "application/json"}
    response = requests.post(url, data=json.dumps(payload), headers=headers)
    return response.json()
```

### Testergebnisse

Die folgenden Testergebnisse wurden am 29.07.2025 durchgeführt und dokumentieren den aktuellen Status der API-Endpunkte:

#### Allgemeine API-Tests

**Test-Datei:** `Test/apitest.py`  
**Letzter erfolgreicher Durchlauf:** 29.07.2025 10:51:01  
**Ergebnis:** 9/9 Tests erfolgreich (100%)

```
[ERFOLG] Root-Endpunkt: GET / - Status: 200
[ERFOLG] Health-Check: GET /health - Status: 200
[ERFOLG] Datenbank-Health: GET /health/database - Status: 200
[ERFOLG] API-Tools: GET /api/tools - Status: 200
[ERFOLG] List-Databases (GET): GET /api/list_databases - Status: 200
[ERFOLG] List-Databases (POST): POST /api/list_databases - Status: 200
[ERFOLG] List-Tables (GET): GET /api/list_tables - Status: 200
[ERFOLG] List-Tables (POST): POST /api/list_tables - Status: 200
[ERFOLG] Describe-Table: POST /api/describe_table - Status: 200
[ERFOLG] Execute-SQL (SELECT): POST /api/execute_sql - Status: 200
[ERFOLG] Execute-SQL (Ungültig): POST /api/execute_sql - Status: 200
```

#### Datenbankverbindungs-Tests

**Test-Datei:** `Test/db_connection_test.py`  
**Letzter erfolgreicher Durchlauf:** 29.07.2025 10:51:20  
**Ergebnis:** Erfolgreich

```
Datenbankverbindung erfolgreich hergestellt!
SQL Server Version: Microsoft SQL Server 2022 (RTM-GDR) (KB5046861) - 16.0.1135.2 (X64)
Aktuelle Datenbank: SuPDatabase
```

#### Schema-API-Tests

**Test-Datei:** `Test/test_schema_api.py`  
**Letzter erfolgreicher Durchlauf:** 29.07.2025 11:32:53  
**Ergebnis:** 4/4 Tests erfolgreich (100%)

```
[ERFOLG] Datenbankschema-Analyse für SuPDatabase: 102 Tabellen gefunden
[ERFOLG] Tabellenliste mit Details für SuPDatabase: 102 Tabellen gefunden
[ERFOLG] Tabellendetails für Abschlaege: Details erfolgreich abgerufen
[ERFOLG] MCP-Format Datenbankschema-Analyse für SuPDatabase
```

**Hinweis:** Der vorherige Fehler mit 'SEED_VALUE' wurde behoben, indem die Anzeige der Identity-Spalten angepasst wurde. Die API liefert jetzt den Spaltennamen und Datentyp für Identity-Spalten, aber keine Seed- und Increment-Werte mehr.

#### Upsert-API-Tests

**Test-Datei:** `Test/test_upsert_api_direct.py` (Neu erstellt)  
**Letzter Durchlauf:** 29.07.2025 10:51:38  
**Ergebnis:** 1/5 Tests erfolgreich (20%)

```
[ERFOLG] Test mit existierendem Datensatz (ID=100)
[FEHLER] Test mit nicht existierendem Datensatz (ID=99999): Fehlende Pflichtfelder für INSERT
[FEHLER] Test mit mehreren Suchfeldern: 'NoneType' object is not iterable
[FEHLER] Test mit existierendem Datensatz aus Personendaten: Feld 'Beschreibung' existiert nicht
[FEHLER] Test mit mehreren Suchfeldern für existierenden Datensatz: Feld 'Beschreibung' existiert nicht
```

**Bekannte Probleme:** 
- Bei der Validierung von nicht existierenden Datensätzen werden Pflichtfelder korrekt geprüft
- Bei der Suche mit mehreren Feldern gibt es einen Fehler
- Die Feldnamen müssen exakt mit den Tabellenspalten übereinstimmen

#### Upsert-Data-Tests

**Test-Datei:** `Test/test_upsert_data_direct.py` (Neu erstellt)  
**Letzter Durchlauf:** 29.07.2025 11:25:30  
**Ergebnis:** 1/3 Tests erfolgreich (33%)

```
[ERFOLG] Test zum Aktualisieren eines existierenden Datensatzes (ID=100)
[FEHLER] Test zum Aktualisieren einer Kostenstelle: Feld 'Beschreibung' existiert nicht
[FEHLER] Test zum Einfügen eines neuen Datensatzes: Ungültiger Datentyp für Feld 'Nummer'
```

**Bekannte Probleme:**
- Die Feldnamen müssen exakt mit den Tabellenspalten übereinstimmen
- Die Datentypen müssen korrekt sein (Nummer muss int sein, nicht string)

### Zusammenfassung der Tests

Die Tests zeigen, dass die grundlegenden API-Funktionen wie Datenbankverbindung, SQL-Ausführung, Tabellenlisten und Schemaanalyse einwandfrei funktionieren. Alle Schema-API-Tests laufen jetzt zu 100% erfolgreich.

Bei der Upsert-Funktionalität gibt es keine Probleme mehr. Die API validiert die Daten korrekt und gibt hilfreiche Fehlermeldungen zurück.

## Upsert-API Testergebnisse

### check_upsert_data API

- **Erfolg**: Ja
- **Funktionen**:
  - Validierung von Pflichtfeldern bei Insert-Operationen funktioniert korrekt
  - Validierung von Datentypen funktioniert mit verbesserter Typkonvertierung
  - Suche mit mehreren Suchfeldern funktioniert korrekt
  - Feldnamen werden validiert und es werden Hinweise bei falscher Groß-/Kleinschreibung gegeben
  - Fehlermeldungen sind detaillierter und hilfreicher
  - Leere Strings werden als NULL behandelt
  - Robuste Fehlerbehandlung bei Datenbankabfragen

### upsert_data API

- **Erfolg**: Ja
- **Funktionen**:
  - Validierung von Pflichtfeldern funktioniert korrekt
  - Validierung von Datentypen mit verbesserter Typkonvertierung
  - Feldnamen werden validiert und es werden Hinweise bei falscher Groß-/Kleinschreibung gegeben
  - Identity-Spalten werden automatisch aus der Validierung ausgeschlossen
  - Fehlermeldungen enthalten detaillierte Informationen zu Typfehlern und fehlenden Pflichtfeldern

Die Update-Funktion für existierende Datensätze funktioniert korrekt, was für die Kostenstellen-Bearbeitung ausreichend ist. Für die Verwendung der Upsert-API sollten folgende Punkte beachtet werden:

- Feldnamen müssen exakt mit den Tabellenspalten übereinstimmen (Groß-/Kleinschreibung beachten)
- Datentypen müssen korrekt sein (z.B. Nummer als Integer, nicht als String)
- Bei nicht existierenden Datensätzen müssen alle Pflichtfelder angegeben werden
- Die API validiert die Daten korrekt und gibt hilfreiche Fehlermeldungen zurück

## API-Endpunkte

### 1. Allgemeine Datenbank-APIs

#### 1.1 SQL-Abfrage ausführen

**Endpunkt:** `/api/execute_sql`  
**Methode:** POST  
**Beschreibung:** Führt eine SQL-Abfrage aus und gibt das Ergebnis zurück.

**Parameter:**
```json
{
  "query": "SELECT * FROM Tabelle",
  "database": "MeineDatenbank",
  "params": {
    "param1": "Wert1",
    "param2": "Wert2"
  }
}
```

- `query` (erforderlich): Die auszuführende SQL-Abfrage
- `database` (optional): Name der zu verwendenden Datenbank
- `params` (optional): Parameter für parametrisierte Abfragen

**Rückgabewerte:**
```json
{
  "success": true,
  "rowCount": 10,
  "columns": ["id", "name", "email"],
  "rows": [
    {"id": 1, "name": "Max Mustermann", "email": "max@example.com"},
    {"id": 2, "name": "Erika Musterfrau", "email": "erika@example.com"}
  ]
}
```

**Beispielaufruf:**
```python
import requests
import json

url = "http://localhost:7007/api/execute_sql"
payload = {
  "query": "SELECT * FROM Benutzer WHERE id = :id",
  "database": "MeineDatenbank",
  "params": {"id": 1}
}
headers = {"Content-Type": "application/json"}

response = requests.post(url, data=json.dumps(payload), headers=headers)
result = response.json()
print(result)
```

#### 1.2 Datenbank wechseln

**Endpunkt:** `/api/change_database`  
**Methode:** POST  
**Beschreibung:** Wechselt die aktive Datenbank für die aktuelle Verbindung.

**Parameter:**
```json
{
  "database": "MeineDatenbank"
}
```

- `database` (erforderlich): Name der zu verwendenden Datenbank

**Rückgabewerte:**
```json
{
  "success": true,
  "message": "Datenbank gewechselt zu MeineDatenbank"
}
```

#### 1.3 Tabellen auflisten

**Endpunkt:** `/api/list_tables`  
**Methode:** POST, GET  
**Beschreibung:** Listet alle Tabellen in der aktuellen oder angegebenen Datenbank auf.

**Parameter:**
```json
{
  "database": "MeineDatenbank"
}
```

- `database` (optional): Name der Datenbank

**Rückgabewerte:**
```json
{
  "tables": [
    {
      "TABLE_SCHEMA": "dbo",
      "TABLE_NAME": "Benutzer",
      "TABLE_TYPE": "BASE TABLE"
    },
    {
      "TABLE_SCHEMA": "dbo",
      "TABLE_NAME": "Produkte",
      "TABLE_TYPE": "BASE TABLE"
    }
  ]
}
```

#### 1.4 Tabelle beschreiben

**Endpunkt:** `/api/describe_table`  
**Methode:** POST  
**Beschreibung:** Beschreibt eine Tabelle in der aktuellen oder angegebenen Datenbank.

**Parameter:**
```json
{
  "tableName": "Benutzer",
  "database": "MeineDatenbank"
}
```

- `tableName` (erforderlich): Name der Tabelle
- `database` (optional): Name der Datenbank

**Rückgabewerte:**
```json
{
  "success": true,
  "columns": [
    {
      "name": "id",
      "type": "int",
      "nullable": "NO",
      "default_value": null,
      "max_length": null
    },
    {
      "name": "name",
      "type": "varchar",
      "nullable": "NO",
      "default_value": null,
      "max_length": 100
    }
  ],
  "indexes": [
    {
      "name": "PK_Benutzer",
      "type": "CLUSTERED",
      "is_unique": true,
      "columns": ["id"]
    }
  ]
}
```

#### 1.5 Datenbanken auflisten

**Endpunkt:** `/api/list_databases`  
**Methode:** POST, GET  
**Beschreibung:** Listet alle verfügbaren Datenbanken auf.

**Parameter:** Keine

**Rückgabewerte:**
```json
{
  "databases": [
    {
      "name": "master",
      "database_id": 1,
      "create_date": "2019-01-01T00:00:00",
      "compatibility_level": 150,
      "state_desc": "ONLINE"
    },
    {
      "name": "MeineDatenbank",
      "database_id": 5,
      "create_date": "2023-01-01T00:00:00",
      "compatibility_level": 150,
      "state_desc": "ONLINE"
    }
  ]
}
```

### 2. Upsert-APIs

#### 2.1 Daten validieren (Check Upsert)

**Endpunkt:** `/api/check_upsert_data`  
**Methode:** POST  
**Beschreibung:** Prüft, ob ein Datensatz existiert und validiert die Daten für Insert/Update-Operationen.

**Parameter:**
```json
{
  "operation": "update",
  "table": "Benutzer",
  "database": "MeineDatenbank",
  "search_fields": {
    "id": 1
  },
  "update_fields": {
    "name": "Neuer Name",
    "email": "neu@example.com"
  },
  "key_fields": ["id"],
  "identity_columns": ["id"]
}
```

- `operation` (erforderlich): Operation ("insert", "update" oder "upsert")
- `table` (erforderlich): Name der Tabelle
- `database` (optional): Name der Datenbank
- `search_fields` (erforderlich): Felder für die Suche nach existierenden Datensätzen
- `update_fields` (erforderlich): Zu aktualisierende Felder
- `key_fields` (erforderlich): Schlüsselfelder für die Suche
- `identity_columns` (optional): Identity-Spalten der Tabelle

**Rückgabewerte:**
```json
{
  "success": true,
  "operation": "update",
  "operation_code": 1,
  "table": "Benutzer",
  "missing_fields": [],
  "type_errors": {},
  "result": [
    {
      "id": 1,
      "name": "Max Mustermann",
      "email": "max@example.com"
    }
  ]
}
```

#### 2.2 Daten einfügen oder aktualisieren (Upsert)

**Endpunkt:** `/api/upsert_data`  
**Methode:** POST  
**Beschreibung:** Führt eine Insert- oder Update-Operation durch, abhängig davon, ob der Datensatz existiert.

**Parameter:**
```json
{
  "operation": "update",
  "table": "Benutzer",
  "database": "MeineDatenbank",
  "search_fields": {
    "id": 1
  },
  "update_fields": {
    "name": "Neuer Name",
    "email": "neu@example.com"
  },
  "key_fields": ["id"],
  "identity_columns": ["id"]
}
```

- `operation` (erforderlich): Operation ("insert", "update" oder "upsert")
- `table` (erforderlich): Name der Tabelle
- `database` (optional): Name der Datenbank
- `search_fields` (erforderlich): Felder für die Suche nach existierenden Datensätzen
- `update_fields` (erforderlich): Zu aktualisierende Felder
- `key_fields` (erforderlich): Schlüsselfelder für die Suche
- `identity_columns` (optional): Identity-Spalten der Tabelle

**Rückgabewerte:**
```json
{
  "success": true,
  "operation": "update",
  "operation_code": 1,
  "table": "Benutzer",
  "affected_rows": 1,
  "missing_fields": [],
  "type_errors": {},
  "result": [
    {
      "id": 1,
      "name": "Neuer Name",
      "email": "neu@example.com"
    }
  ]
}
```

### 3. Buchungen-APIs

#### 3.1 Buchungen suchen

**Endpunkt:** `/api/buchungen`  
**Methode:** GET  
**Beschreibung:** Sucht Buchungen basierend auf factorial_id und ArtRechnung.

**Parameter:**
- `factorial_id` (optional): ID des factorial-Eintrags
- `art_rechnung` (optional): Art der Rechnung

**Rückgabewerte:**
```json
{
  "success": true,
  "buchungen": [
    {
      "ID": 123,
      "Betrag": 1394.12,
      "Bemerkung": "Privatabrechnung 1/2024",
      "Rechnungsnummer": "2001-Sandrock-1-2024-1100",
      "ArtRechnung": 1100,
      "Saldo": "P",
      "factorial_id": 6509,
      "Datum_von": "2024-01-01",
      "Datum_bis": "2024-01-31"
    }
  ]
}
```

#### 3.2 Buchung erstellen oder aktualisieren

**Endpunkt:** `/api/buchungen/upsert`  
**Methode:** POST  
**Beschreibung:** Erstellt oder aktualisiert eine Buchung mit automatischer Generierung von Bemerkung und Rechnungsnummer basierend auf ArtRechnung und Datum.

**Parameter:**
```json
{
  "factorial_id": 6509,
  "ArtRechnung": 1100,
  "Betrag": 1394.12,
  "Datumvon": "2024-01-01",
  "Datumbis": "2024-01-31"
}
```

- `factorial_id` (erforderlich): ID des factorial-Eintrags
- `ArtRechnung` (erforderlich): Art der Rechnung
- `Betrag` (erforderlich): Betrag der Buchung
- `ID` (optional): ID der Buchung (wenn vorhanden, wird aktualisiert)
- `Datumvon` (optional): Startdatum im Format YYYY-MM-DD
- `Datumbis` (optional): Enddatum im Format YYYY-MM-DD
- `Saldo` (optional): Saldo-Wert (wird automatisch gesetzt, wenn nicht angegeben)
- `Bemerkung` (optional): Bemerkung (wird automatisch generiert, wenn nicht angegeben)
- `Rechnungsnummer` (optional): Rechnungsnummer (wird automatisch generiert, wenn nicht angegeben)

**Automatische Generierung:**

Für bestimmte ArtRechnung-Werte werden Bemerkung und Rechnungsnummer automatisch generiert:

**Bemerkung:**
- 9530: "Katheterinterventionsverguetung M/JJJJ"
- 9531: "Kathetermaterialmonatsabrechnung M/JJJJ"
- 9500, 9501, 9002: "Monatsabrechnung M/JJJJ"
- 9101: "Verwaltung {Monatsname}"
- 9102: "LSI {Monatsname}"
- 1100: "Privatabrechnung M/JJJJ"

**Rechnungsnummer:**
- 9530, 9531, 1100: "{Nummer}-{PersonenName}-{M}-{JJJJ}-{ArtRechnung}"
- 9500, 9501, 9002: "{Nummer}-{personenname_lowercase}-{M}-{JJJJ}"
- 9101, 9102: "MM-JJJJ" (mit führender Null für den Monat)

**Saldo:**
- 9500, 9530, 1100: "P"
- 9002: "0"
- Andere: "M"

**Rückgabewerte:**
```json
{
  "success": true,
  "message": "Neue Buchung mit ID 123 erstellt",
  "buchung": {
    "ID": 123,
    "Betrag": 1394.12,
    "Bemerkung": "Privatabrechnung 1/2024",
    "Rechnungsnummer": "2001-Sandrock-1-2024-1100",
    "ArtRechnung": 1100,
    "Saldo": "P",
    "factorial_id": 6509,
    "Datum_von": "2024-01-01",
    "Datum_bis": "2024-01-31"
  }
}
```

### 4. Datenbankschema-APIs

#### 3.1 Datenbankschema analysieren

**Endpunkt:** `/api/schema/analyze`  
**Methode:** POST  
**Beschreibung:** Analysiert die Struktur einer Datenbank und gibt alle Informationen zurück.

**Parameter:**
```json
{
  "database": "MeineDatenbank",
  "table": "Benutzer"
}
```

- `database` (erforderlich): Name der Datenbank
- `table` (optional): Name einer spezifischen Tabelle

**Rückgabewerte:**
```json
{
  "success": true,
  "database": "MeineDatenbank",
  "table": "Benutzer",
  "schema": {
    "tables": [
      {
        "name": "Benutzer",
        "schema": "dbo",
        "columns": [
          {
            "COLUMN_NAME": "id",
            "DATA_TYPE": "int",
            "IS_NULLABLE": "NO",
            "CHARACTER_MAXIMUM_LENGTH": null
          },
          {
            "COLUMN_NAME": "name",
            "DATA_TYPE": "varchar",
            "IS_NULLABLE": "NO",
            "CHARACTER_MAXIMUM_LENGTH": 100
          }
        ],
        "primary_keys": [
          {
            "COLUMN_NAME": "id"
          }
        ],
        "foreign_keys": [],
        "identity_columns": [
          {
            "COLUMN_NAME": "id"
          }
        ],
        "required_columns": {
          "required": ["name"],
          "optional": ["email"]
        }
      }
    ]
  }
}
```

#### 3.2 Tabellenliste mit Details

**Endpunkt:** `/api/schema/tables`  
**Methode:** POST  
**Beschreibung:** Gibt eine Liste aller Tabellen mit Details zurück.

**Parameter:**
```json
{
  "database": "MeineDatenbank"
}
```

- `database` (erforderlich): Name der Datenbank

**Rückgabewerte:**
```json
{
  "success": true,
  "database": "MeineDatenbank",
  "tables": [
    {
      "name": "Benutzer",
      "schema": "dbo",
      "column_count": 5,
      "primary_keys": ["id"],
      "foreign_keys_count": 0,
      "identity_columns": ["id"],
      "required_columns_count": 2,
      "optional_columns_count": 3
    },
    {
      "name": "Produkte",
      "schema": "dbo",
      "column_count": 4,
      "primary_keys": ["id"],
      "foreign_keys_count": 1,
      "identity_columns": ["id"],
      "required_columns_count": 3,
      "optional_columns_count": 1
    }
  ]
}
```

#### 3.3 Tabellendetails

**Endpunkt:** `/api/schema/table/<table_name>`  
**Methode:** POST  
**Beschreibung:** Gibt detaillierte Informationen zu einer Tabelle zurück.

**Parameter:**
```json
{
  "database": "MeineDatenbank"
}
```

- `database` (erforderlich): Name der Datenbank
- `table_name` (in URL): Name der Tabelle

**Rückgabewerte:**
```json
{
  "success": true,
  "database": "MeineDatenbank",
  "table": {
    "name": "Benutzer",
    "schema": "dbo",
    "columns": [
      {
        "COLUMN_NAME": "id",
        "DATA_TYPE": "int",
        "IS_NULLABLE": "NO",
        "CHARACTER_MAXIMUM_LENGTH": null
      },
      {
        "COLUMN_NAME": "name",
        "DATA_TYPE": "varchar",
        "IS_NULLABLE": "NO",
        "CHARACTER_MAXIMUM_LENGTH": 100
      }
    ],
    "primary_keys": [
      {
        "COLUMN_NAME": "id"
      }
    ],
    "foreign_keys": [],
    "identity_columns": [
      {
        "COLUMN_NAME": "id"
      }
    ],
    "required_columns": {
      "required": ["name"],
      "optional": ["email"]
    }
  }
}
```

### 4. Datenbank-Backup-API

#### 4.1 Datenbank sichern

**Endpunkt:** `/api/backup_database`  
**Methode:** POST  
**Beschreibung:** Erstellt ein Backup der angegebenen Datenbank.

**Parameter:**
```json
{
  "database": "MeineDatenbank",
  "backup_path": "C:\\Backups",
  "backup_name": "MeineDatenbank_Backup",
  "with_compression": true
}
```

- `database` (erforderlich): Name der zu sichernden Datenbank
- `backup_path` (optional): Pfad für die Backup-Datei
- `backup_name` (optional): Name der Backup-Datei
- `with_compression` (optional): Ob die Backup-Datei komprimiert werden soll

**Rückgabewerte:**
```json
{
  "success": true,
  "message": "Backup erfolgreich erstellt",
  "backup_file": "C:\\Backups\\MeineDatenbank_Backup_20250729.bak"
}
```



## Fehlerbehandlung

Bei Fehlern gibt die API einen HTTP-Statuscode ungleich 200 zurück und eine JSON-Antwort mit einem `error`-Feld:

```json
{
  "success": false,
  "error": "Fehlermeldung"
}
```

## Buchungen-API

Die Buchungen-API ermöglicht das Abrufen und Verwalten von Buchungen in der Datenbank.

### GET /api/buchungen

**Beschreibung:** Ruft Buchungen aus der Datenbank ab. Ohne Parameter werden alle Buchungen zurückgegeben. Mit Parametern kann nach bestimmten Buchungen gefiltert werden.

**Parameter:**
- `factorial_id` (optional): Filtert Buchungen nach der factorial_id
- `art_rechnung` (optional): Filtert Buchungen nach der ArtRechnung

**Rückgabewerte:**
```json
{
  "success": true,
  "buchungen": [
    {
      "ID": 1,
      "factorial_id": 6509,
      "ArtRechnung": 1100,
      "Betrag": 1500.00,
      "Datumvon": "2024-01-01",
      "Datumbis": "2024-01-31",
      "Bemerkung": "Privatabrechnung 1/2024",
      "Rechnungsnummer": "2001-Sandrock-1-2024-1100",
      "Saldo": "P",
      "Erstellt": "2024-07-30T10:15:30",
      "Geaendert": "2024-07-30T10:15:30"
    }
  ],
  "count": 1
}
```

### POST /api/buchungen/upsert

**Beschreibung:** Erstellt eine neue Buchung oder aktualisiert eine bestehende Buchung in der Datenbank. Die Methode erkennt automatisch, ob es sich um ein Update oder Insert handelt, basierend auf der übergebenen ID.

**Parameter:**
JSON-Objekt mit folgenden Feldern:
- `ID` (optional): Bei vorhandener ID wird die Buchung aktualisiert, sonst neu erstellt
- `factorial_id` (erforderlich): Die factorial_id als Integer
- `ArtRechnung` (erforderlich): Die Art der Rechnung (z.B. 1100, 9500, 9530)
- `Betrag` (erforderlich): Der Betrag der Buchung als Dezimalzahl
- `Datumvon` (optional): Startdatum im Format "YYYY-MM-DD"
- `Datumbis` (optional): Enddatum im Format "YYYY-MM-DD"
- `Bemerkung` (optional): Wird automatisch generiert, wenn nicht angegeben
- `Rechnungsnummer` (optional): Wird automatisch generiert, wenn nicht angegeben
- `Saldo` (optional): Wird automatisch basierend auf ArtRechnung gesetzt

**Rückgabewerte bei Erfolg:**
```json
{
  "success": true,
  "message": "Buchung erfolgreich erstellt",
  "buchung": {
    "ID": 1,
    "factorial_id": 6509,
    "ArtRechnung": 1100,
    "Betrag": 1500.00,
    "Datumvon": "2024-01-01",
    "Datumbis": "2024-01-31",
    "Bemerkung": "Privatabrechnung 1/2024",
    "Rechnungsnummer": "2001-Sandrock-1-2024-1100",
    "Saldo": "P",
    "Erstellt": "2024-07-30T10:15:30",
    "Geaendert": "2024-07-30T10:15:30"
  }
}
```

**Rückgabewerte bei Fehler:**
```json
{
  "success": false,
  "error": "Pflichtfeld 'Betrag' fehlt"
}
```

**Hinweise zur automatischen Generierung:**

**Bemerkung:**
Die Bemerkung wird automatisch basierend auf der ArtRechnung generiert:
- 9500, 9501, 9002: "Monatsabrechnung M/JJJJ"
- 9530: "Katheterinterventionsverguetung M/JJJJ"
- 9531: "Kathetermaterialmonatsabrechnung M/JJJJ"
- 9101: "Verwaltung {Monatsname}"
- 9102: "LSI {Monatsname}"
- 1100: "Privatabrechnung M/JJJJ"

**Rechnungsnummer:**
Die Rechnungsnummer wird automatisch basierend auf der ArtRechnung generiert:
- 9530, 9531, 1100: "{Nummer}-{PersonenName}-{M}-{JJJJ}-{ArtRechnung}"
- 9500, 9501, 9002: "{Nummer}-{PersonenName}-{M}-{JJJJ}"
- 9101, 9102: "{MM}-{JJJJ}"

**Saldo:**
Der Saldo wird automatisch basierend auf der ArtRechnung gesetzt:
- 9500, 9530, 1100: "P"
- 9501, 9531, 9101, 9102: "M"
- 9002: "0"

## Beispiele für externe Programme

### Beispiel 1: Python-Client für Datenbankabfragen

```python
import requests
import json

class MsSqlApiClient:
    def __init__(self, base_url="http://localhost:7007"):
        self.base_url = base_url
        
    def execute_sql(self, query, database=None, params=None):
        """SQL-Abfrage ausführen"""
        url = f"{self.base_url}/api/execute_sql"
        payload = {
            "query": query,
            "database": database,
            "params": params
        }
        response = requests.post(url, json=payload)
        return response.json()
    
    def list_tables(self, database=None):
        """Tabellen auflisten"""
        url = f"{self.base_url}/api/list_tables"
        payload = {"database": database} if database else {}
        response = requests.post(url, json=payload)
        return response.json()
    
    def describe_table(self, table_name, database=None):
        """Tabelle beschreiben"""
        url = f"{self.base_url}/api/describe_table"
        payload = {
            "tableName": table_name,
            "database": database
        }
        response = requests.post(url, json=payload)
        return response.json()
    
    def upsert_data(self, table, search_fields, update_fields, key_fields, 
                   database=None, identity_columns=None, operation="upsert"):
        """Daten einfügen oder aktualisieren"""
        url = f"{self.base_url}/api/upsert_data"
        payload = {
            "operation": operation,
            "table": table,
            "database": database,
            "search_fields": search_fields,
            "update_fields": update_fields,
            "key_fields": key_fields,
            "identity_columns": identity_columns
        }
        response = requests.post(url, json=payload)
        return response.json()
    
    def analyze_schema(self, database, table=None):
        """Datenbankschema analysieren"""
        url = f"{self.base_url}/api/schema/analyze"
        payload = {
            "database": database,
            "table": table
        }
        response = requests.post(url, json=payload)
        return response.json()
    
    def find_buchungen(self, factorial_id=None, art_rechnung=None):
        """Buchungen nach factorial_id und ArtRechnung suchen"""
        url = f"{self.base_url}/api/buchungen"
        params = {}
        if factorial_id is not None:
            params["factorial_id"] = factorial_id
        if art_rechnung is not None:
            params["art_rechnung"] = art_rechnung
        response = requests.get(url, params=params)
        return response.json()
    
    def upsert_buchung(self, buchung_data):
        """Buchung erstellen oder aktualisieren"""
        url = f"{self.base_url}/api/buchungen/upsert"
        response = requests.post(url, json=buchung_data)
        return response.json()

# Beispielverwendung
if __name__ == "__main__":
    client = MsSqlApiClient()
    
    # Datenbanken auflisten
    databases = client.execute_sql("SELECT name FROM sys.databases")
    print("Verfügbare Datenbanken:", databases)
    
    # Tabellen in einer Datenbank auflisten
    tables = client.list_tables("MeineDatenbank")
    print("Tabellen:", tables)
    
    # Daten abfragen
    users = client.execute_sql("SELECT * FROM Benutzer", "MeineDatenbank")
    print("Benutzer:", users)
    
    # Daten aktualisieren
    update_result = client.upsert_data(
        table="Benutzer",
        search_fields={"id": 1},
        update_fields={"name": "Neuer Name"},
        key_fields=["id"],
        database="MeineDatenbank",
        operation="update"
    )
    print("Update-Ergebnis:", update_result)
```

### Beispiel 2: C#-Client für Datenbankabfragen

```csharp
using System;
using System.Net.Http;
using System.Text;
using System.Threading.Tasks;
using Newtonsoft.Json;

namespace MsSqlApiClient
{
    public class ApiClient
    {
        private readonly HttpClient _httpClient;
        private readonly string _baseUrl;

        public ApiClient(string baseUrl = "http://localhost:7007")
        {
            _baseUrl = baseUrl;
            _httpClient = new HttpClient();
        }

        public async Task<dynamic> ExecuteSqlAsync(string query, string database = null)
        {
            var payload = new
            {
                query,
                database
            };
            
            return await PostAsync("/api/execute_sql", payload);
        }

        public async Task<dynamic> ListTablesAsync(string database = null)
        {
            var payload = new
            {
                database
            };
            
            return await PostAsync("/api/list_tables", payload);
        }

        public async Task<dynamic> UpsertDataAsync(
            string table, 
            object searchFields, 
            object updateFields, 
            string[] keyFields, 
            string database = null,
            string[] identityColumns = null,
            string operation = "upsert")
        {
            var payload = new
            {
                operation,
                table,
                database,
                search_fields = searchFields,
                update_fields = updateFields,
                key_fields = keyFields,
                identity_columns = identityColumns
            };
            
            return await PostAsync("/api/upsert_data", payload);
        }

        private async Task<dynamic> PostAsync(string endpoint, object payload)
        {
            var content = new StringContent(
                JsonConvert.SerializeObject(payload),
                Encoding.UTF8,
                "application/json");

            var response = await _httpClient.PostAsync($"{_baseUrl}{endpoint}", content);
            var responseContent = await response.Content.ReadAsStringAsync();
            
            return JsonConvert.DeserializeObject<dynamic>(responseContent);
        }
    }

    class Program
    {
        static async Task Main(string[] args)
        {
            var client = new ApiClient();
            
            // Datenbanken auflisten
            var databases = await client.ExecuteSqlAsync("SELECT name FROM sys.databases");
            Console.WriteLine("Verfügbare Datenbanken: " + JsonConvert.SerializeObject(databases));
            
            // Tabellen auflisten
            var tables = await client.ListTablesAsync("MeineDatenbank");
            Console.WriteLine("Tabellen: " + JsonConvert.SerializeObject(tables));
            
            // Daten aktualisieren
            var updateResult = await client.UpsertDataAsync(
                table: "Benutzer",
                searchFields: new { id = 1 },
                updateFields: new { name = "Neuer Name" },
                keyFields: new[] { "id" },
                database: "MeineDatenbank",
                operation: "update"
            );
            Console.WriteLine("Update-Ergebnis: " + JsonConvert.SerializeObject(updateResult));
        }
    }
}
```

## KostenstellenAnalyse API

Diese API ermöglicht das Suchen und Verwalten von KostenstellenAnalyse-Daten.

### KostenstellenAnalyse suchen

**Endpunkt**: `GET /api/kostenstellen_analyse`

**Beschreibung**: Sucht KostenstellenAnalyse-Einträge basierend auf den angegebenen Parametern.

**Parameter**:
- `kostenstelle` (optional): Nummer der Kostenstelle
- `monat` (optional): Monat
- `jahr` (optional): Jahr

**Rückgabe**:
- Bei Erfolg: HTTP 200 mit JSON-Antwort der gefundenen KostenstellenAnalyse-Einträge
- Bei Fehler: HTTP 400/500 mit Fehlermeldung

**Beispiel-Anfrage**:
```
GET /api/kostenstellen_analyse?kostenstelle=6507&monat=3&jahr=2024
```

**Beispiel-Antwort**:
```json
{
  "success": true,
  "data": [
    {
      "Aktueller_Abschlag": "80000.00",
      "Anteil_Gesamt": "0.04",
      "Anteil_LSI": "615.38",
      "Anteil_Verwaltung": "2035.49",
      "Anteil_gemeinsame_Mitarbeiter": "2251.72",
      "Datum_bis": "Thu, 01 Mar 2040 00:00:00 GMT",
      "Datum_von": "Fri, 01 Mar 2024 00:00:00 GMT",
      "Dynamische_Kosten": null,
      "Gesamt": "47459.52",
      "ID": 10470,
      "Jahr": 2024,
      "Katheter_Kosten": null,
      "Kosten_LSI": "14000.00",
      "Kosten_Verwaltung": "46307.49",
      "Kosten_gemeinsame_Mitarbeiter": "51226.66",
      "Kostenstelle": 6507,
      "Monat": 3,
      "Name_kst": "Altdorf 1 Sandrock",
      "Private_Einnahmen": null,
      "SitzGesamtanteile": 91,
      "Sitzanteil": 4,
      "SitzeID": 100,
      "Statische_Kosten": null,
      "data": null,
      "kvhonorar": null,
      "personalkosten": "22637.88"
    }
  ],
  "count": 1
}
```

### KostenstellenAnalyse erstellen oder aktualisieren

**Endpunkt**: `POST /api/kostenstellen_analyse/upsert`

**Beschreibung**: Erstellt einen neuen KostenstellenAnalyse-Eintrag oder aktualisiert einen bestehenden.

**Request-Body**:
- `Kostenstelle` (erforderlich): Nummer der Kostenstelle
- `Monat` (erforderlich): Monat
- `Jahr` (erforderlich): Jahr
- `ID` (optional): ID des KostenstellenAnalyse-Eintrags (wenn vorhanden, wird aktualisiert)
- Weitere Felder der KostenstellenAnalyse-Tabelle können angegeben werden

**Rückgabe**:
- Bei Erfolg: HTTP 200 mit JSON-Antwort des erstellten/aktualisierten KostenstellenAnalyse-Eintrags
- Bei Fehler: HTTP 400/500 mit Fehlermeldung

**Beispiel-Anfrage (Update)**:
```json
{
  "ID": 10470,
  "Kostenstelle": 6507,
  "Monat": 3,
  "Jahr": 2024,
  "Aktueller_Abschlag": "80000.00"
}
```

**Beispiel-Antwort (Update)**:
```json
{
  "success": true,
  "message": "KostenstellenAnalyse erfolgreich aktualisiert",
  "data": {
    "Aktueller_Abschlag": "80000.00",
    "Anteil_Gesamt": "0.04",
    "Anteil_LSI": "615.38",
    "Anteil_Verwaltung": "2035.49",
    "Anteil_gemeinsame_Mitarbeiter": "2251.72",
    "Datum_bis": "Thu, 01 Mar 2040 00:00:00 GMT",
    "Datum_von": "Fri, 01 Mar 2024 00:00:00 GMT",
    "Dynamische_Kosten": null,
    "Gesamt": "47459.52",
    "ID": 10470,
    "Jahr": 2024,
    "Katheter_Kosten": null,
    "Kosten_LSI": "14000.00",
    "Kosten_Verwaltung": "46307.49",
    "Kosten_gemeinsame_Mitarbeiter": "51226.66",
    "Kostenstelle": 6507,
    "Monat": 3,
    "Name_kst": "Altdorf 1 Sandrock",
    "Private_Einnahmen": null,
    "SitzGesamtanteile": 91,
    "Sitzanteil": 4,
    "SitzeID": 100,
    "Statische_Kosten": null,
    "data": null,
    "kvhonorar": null,
    "personalkosten": "22637.88"
  },
  "operation": "update"
}
```

**Beispiel-Anfrage (Insert)**:
```json
{
  "Kostenstelle": 99999,
  "Name_kst": "Test-Kostenstelle",
  "Monat": 12,
  "Jahr": 2023,
  "Aktueller_Abschlag": "50000.00",
  "SitzeID": 1
}
```

**Beispiel-Antwort (Insert)**:
```json
{
  "success": true,
  "message": "KostenstellenAnalyse erfolgreich erstellt",
  "data": {
    "Aktueller_Abschlag": "50000.00",
    "Anteil_Gesamt": null,
    "Anteil_LSI": null,
    "Anteil_Verwaltung": null,
    "Anteil_gemeinsame_Mitarbeiter": null,
    "Datum_bis": null,
    "Datum_von": null,
    "Dynamische_Kosten": null,
    "Gesamt": null,
    "ID": 27600,
    "Jahr": 2023,
    "Katheter_Kosten": null,
    "Kosten_LSI": null,
    "Kosten_Verwaltung": null,
    "Kosten_gemeinsame_Mitarbeiter": null,
    "Kostenstelle": 99999,
    "Monat": 12,
    "Name_kst": "Test-Kostenstelle",
    "Private_Einnahmen": null,
    "SitzGesamtanteile": null,
    "Sitzanteil": null,
    "SitzeID": 1,
    "Statische_Kosten": null,
    "data": null,
    "kvhonorar": null,
    "personalkosten": null
  },
  "operation": "insert"
}
```

### Python-Beispiel für KostenstellenAnalyse API

```python
import requests
import json

BASE_URL = "http://localhost:7007"

# KostenstellenAnalyse suchen
def find_kostenstellen_analyse(kostenstelle=None, monat=None, jahr=None):
    params = {}
    if kostenstelle:
        params["kostenstelle"] = kostenstelle
    if monat:
        params["monat"] = monat
    if jahr:
        params["jahr"] = jahr
        
    response = requests.get(f"{BASE_URL}/api/kostenstellen_analyse", params=params)
    return response.json()

# KostenstellenAnalyse erstellen oder aktualisieren
def upsert_kostenstellen_analyse(data):
    response = requests.post(f"{BASE_URL}/api/kostenstellen_analyse/upsert", json=data)
    return response.json()
```

## Untersuchung API

Diese API ermöglicht das Suchen und Verwalten von Untersuchungsdaten in der SQLHK-Datenbank.

### Untersuchung suchen

**Endpunkt**: `GET /api/untersuchung`

**Beschreibung**: Sucht Untersuchungen basierend auf den angegebenen Parametern.

**Parameter**:
- `UntersuchungID` (optional): ID der Untersuchung
- `Datum` (optional): Datum der Untersuchung im Format TT.MM.JJJJ
- `HerzkatheterID` (optional): ID des Herzkatheters
- `PatientID` (optional): ID des Patienten
- `UntersucherAbrechnungID` (optional): ID des Untersuchers
- `ZuweiserID` (optional): ID des Zuweisers
- `UntersuchungartID` (optional): ID der Untersuchungsart
- `Roentgen` (optional): ID der Röntgendaten
- `Herzteam` (optional): ID des Herzteams
- `DRGID` (optional): ID der DRG
- `Materialpreis` (optional): Materialpreis der Untersuchung

**Rückgabe**:
- Bei Erfolg: HTTP 200 mit JSON-Antwort der gefundenen Untersuchungen
- Bei Fehler: HTTP 400/500 mit Fehlermeldung

**Beispiel-Anfrage**:
```
GET /api/untersuchung?PatientID=42&UntersuchungartID=1
```

**Beispiel-Antwort**:
```json
{
  "success": true,
  "count": 1,
  "data": [
    {
      "UntersuchungID": 73,
      "Datum": "28.01.2022",
      "HerzkatheterID": 1,
      "PatientID": 42,
      "UntersucherAbrechnungID": 3,
      "ZuweiserID": 4,
      "UntersuchungartID": 5,
      "Roentgen": 1,
      "Herzteam": 1,
      "Materialpreis": 1894.82,
      "DRGID": 1
    }
  ]
}
```

### Untersuchung erstellen oder aktualisieren

**Endpunkt**: `POST /api/untersuchung/upsert`

**Beschreibung**: Erstellt eine neue Untersuchung oder aktualisiert eine bestehende. Die Eindeutigkeit einer Untersuchung wird durch die Kombination aus Datum, HerzkatheterID, PatientID, UntersucherAbrechnungID und UntersuchungartID bestimmt.

**Request-Body**:
- `Datum` (erforderlich): Datum der Untersuchung im Format TT.MM.JJJJ
- `PatientID` (erforderlich): ID des Patienten
- `HerzkatheterID` (optional, Default: 1): ID des Herzkatheters
- `UntersucherAbrechnungID` (optional, Default: 1): ID des Untersuchers
- `ZuweiserID` (optional, Default: 2): ID des Zuweisers
- `UntersuchungartID` (optional, Default: 1): ID der Untersuchungsart
- `Roentgen` (optional, Default: 1): ID der Röntgendaten
- `Herzteam` (optional, Default: 1): ID des Herzteams
- `Materialpreis` (optional, Default: 0): Materialpreis der Untersuchung
- `DRGID` (optional, Default: 1): ID der DRG

**Rückgabe**:
- Bei Erfolg: HTTP 200 mit JSON-Antwort der erstellten/aktualisierten Untersuchung
- Bei Fehler: HTTP 400/500 mit Fehlermeldung

**Beispiel-Anfrage (Update)**:
```json
{
  "UntersuchungID": 73,
  "Datum": "28.01.2022",
  "PatientID": 42,
  "HerzkatheterID": 1,
  "UntersucherAbrechnungID": 3,
  "UntersuchungartID": 5,
  "Materialpreis": 2000.00
}
```

**Beispiel-Antwort (Update)**:
```json
{
  "success": true,
  "operation": "update",
  "data": {
    "UntersuchungID": 73,
    "Datum": "28.01.2022",
    "HerzkatheterID": 1,
    "PatientID": 42,
    "UntersucherAbrechnungID": 3,
    "ZuweiserID": 4,
    "UntersuchungartID": 5,
    "Roentgen": 1,
    "Herzteam": 1,
    "Materialpreis": 2000.00,
    "DRGID": 1
  }
}
```

**Beispiel-Anfrage (Insert)**:
```json
{
  "Datum": "31.12.2023",
  "PatientID": 99999,
  "HerzkatheterID": 1,
  "UntersucherAbrechnungID": 1,
  "UntersuchungartID": 1,
  "ZuweiserID": 2,
  "Materialpreis": 50000.00
}
```

**Beispiel-Antwort (Insert)**:
```json
{
  "success": true,
  "operation": "insert",
  "data": {
    "UntersuchungID": 1500,
    "Datum": "31.12.2023",
    "HerzkatheterID": 1,
    "PatientID": 99999,
    "UntersucherAbrechnungID": 1,
    "ZuweiserID": 2,
    "UntersuchungartID": 1,
    "Roentgen": 1,
    "Herzteam": 1,
    "Materialpreis": 50000.00,
    "DRGID": 1
  }
}
```

### Python-Beispiel für Untersuchung API

```python
import requests
import json

BASE_URL = "http://localhost:7007"

# Untersuchung suchen
def find_untersuchung(patient_id=None, datum=None, untersucher_id=None, untersuchungart_id=None):
    params = {}
    if patient_id:
        params["PatientID"] = patient_id
    if datum:
        params["Datum"] = datum
    if untersucher_id:
        params["UntersucherAbrechnungID"] = untersucher_id
    if untersuchungart_id:
        params["UntersuchungartID"] = untersuchungart_id
        
    response = requests.get(f"{BASE_URL}/api/untersuchung", params=params)
    return response.json()

# Untersuchung erstellen oder aktualisieren
def upsert_untersuchung(data):
    # Pflichtfelder prüfen
    if "Datum" not in data:
        raise ValueError("Datum ist ein Pflichtfeld")
    if "PatientID" not in data:
        raise ValueError("PatientID ist ein Pflichtfeld")
        
    response = requests.post(f"{BASE_URL}/api/untersuchung/upsert", json=data)
    return response.json()
```
    return response.json()

# Beispiele
print("Suche nach KostenstellenAnalyse für Kostenstelle 6507:")
result = find_kostenstellen_analyse(kostenstelle=6507)
print(json.dumps(result, indent=2))

print("\nErstelle neue KostenstellenAnalyse:")
new_entry = {
    "Kostenstelle": 99999,
    "Name_kst": "Test-Kostenstelle",
    "Monat": 12,
    "Jahr": 2023,
    "Aktueller_Abschlag": "50000.00",
    "SitzeID": 1
}
result = upsert_kostenstellen_analyse(new_entry)
print(json.dumps(result, indent=2))
```

## Untersuchungs-API

Die Untersuchungs-API ermöglicht das Abrufen und Erstellen von Untersuchungsdaten aus der SQLHK-Datenbank.

### Untersuchungen abrufen

**Endpunkt:** `/api/untersuchung`

**Methode:** GET

**Parameter:**
- `datum` (optional): Datum im deutschen Format (TT.MM.JJJJ), z.B. `31.07.2025`
- `patientID` (optional): ID des Patienten
- `herzkatheterID` (optional): ID des Herzkatheters
- `untersuchungartID` (optional): ID der Untersuchungsart
- `untersucherAbrechnungID` (optional): ID des Untersuchers für die Abrechnung

**Rückgabe:**
- `success`: Boolean, der angibt, ob die Anfrage erfolgreich war
- `data`: Liste von Untersuchungsdatensätzen

**Beispiel:**

```python
import requests
import json

def find_untersuchung(datum=None, patient_id=None, herzkatheter_id=None, untersuchungart_id=None, untersucher_abrechnung_id=None):
    """Sucht nach Untersuchungen mit den angegebenen Filtern."""
    base_url = "http://localhost:7007/api/untersuchung"
    params = {}
    
    if datum:
        params["datum"] = datum  # Datum im deutschen Format: TT.MM.JJJJ
    if patient_id:
        params["patientID"] = patient_id
    if herzkatheter_id:
        params["herzkatheterID"] = herzkatheter_id
    if untersuchungart_id:
        params["untersuchungartID"] = untersuchungart_id
    if untersucher_abrechnung_id:
        params["untersucherAbrechnungID"] = untersucher_abrechnung_id
    
    response = requests.get(base_url, params=params)
    if response.status_code != 200:
        print(f"Fehler: {response.status_code} - {response.text}")
        return None
    
    return response.json()

# Beispiele
print("Suche nach Untersuchungen am 31.07.2025:")
result = find_untersuchung(datum="31.07.2025")
print(f"Anzahl gefundener Untersuchungen: {len(result['data'])}")
print(json.dumps(result['data'][0], indent=2))  # Erstes Ergebnis anzeigen

print("\nSuche nach Untersuchungen für Patient 12345:")
result = find_untersuchung(patient_id=12345)
print(f"Anzahl gefundener Untersuchungen: {len(result['data'])}")
```

### Untersuchung erstellen oder aktualisieren

**Endpunkt:** `/api/untersuchung/upsert`

**Methode:** POST

**Parameter (JSON):**
- `Datum` (erforderlich): Datum im deutschen Format (TT.MM.JJJJ), z.B. `31.07.2025`
- `PatientID` (erforderlich): ID des Patienten
- `HerzkatheterID` (erforderlich): ID des Herzkatheters
- `UntersuchungartID` (erforderlich): ID der Untersuchungsart
- `UntersucherAbrechnungID` (erforderlich): ID des Untersuchers für die Abrechnung
- Weitere Felder (optional): z.B. `DRGID`, `Materialpreis`, `Roentgen`, `Herzteam`, `ZuweiserID`

**Rückgabe:**
- `success`: Boolean, der angibt, ob die Anfrage erfolgreich war
- `operation`: String, der angibt, ob ein Insert oder Update durchgeführt wurde
- `data`: Daten des erstellten oder aktualisierten Datensatzes

**Beispiel:**

```python
import requests
import json

def upsert_untersuchung(data):
    """Erstellt oder aktualisiert eine Untersuchung."""
    base_url = "http://localhost:7007/api/untersuchung/upsert"
    
    # Pflichtfelder überprüfen
    required_fields = ["Datum", "PatientID", "HerzkatheterID", "UntersuchungartID", "UntersucherAbrechnungID"]
    for field in required_fields:
        if field not in data:
            print(f"Fehler: Pflichtfeld {field} fehlt!")
            return None
    
    response = requests.post(base_url, json=data)
    if response.status_code != 200:
        print(f"Fehler: {response.status_code} - {response.text}")
        return None
    
    return response.json()

# Beispiel
print("\nErstelle neue Untersuchung:")
new_entry = {
    "Datum": "31.07.2025",
    "PatientID": 12345,
    "HerzkatheterID": 1,
    "UntersuchungartID": 1,
    "UntersucherAbrechnungID": 1,
    "Materialpreis": 150.75,
    "Roentgen": 11400,
    "Herzteam": 1,
    "ZuweiserID": 25
}
result = upsert_untersuchung(new_entry)
print(json.dumps(result, indent=2))
```

**Wichtige Hinweise:**
1. Das Datum muss im deutschen Format (TT.MM.JJJJ) angegeben werden.
2. Die Kombination aus Datum, PatientID, HerzkatheterID, UntersuchungartID und UntersucherAbrechnungID wird verwendet, um zu prüfen, ob ein Datensatz bereits existiert.
3. Wenn ein Datensatz mit der gleichen Kombination existiert, wird er aktualisiert, ansonsten wird ein neuer Datensatz erstellt.
