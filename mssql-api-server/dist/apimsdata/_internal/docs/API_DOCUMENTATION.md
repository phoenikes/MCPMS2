# MS SQL Server API Dokumentation

Diese Dokumentation beschreibt die verfügbaren API-Endpunkte des MS SQL Server API Servers.

## Basis-URL

Die Standard-Basis-URL für alle API-Anfragen ist:

```
http://localhost:7007
```

## Authentifizierung

Derzeit ist keine Authentifizierung erforderlich. Die API verwendet die in der Konfiguration angegebenen Datenbankzugangsdaten.

## Endpunkte

### API-Endpunkte

#### GET /api/tools

Gibt eine Liste aller verfügbaren API-Tools zurück.

**Antwort:**

```json
{
  "tools": [
    {
      "name": "execute_sql",
      "description": "Führt SQL-Abfragen aus",
      "parameters": {
        "query": {"type": "string", "required": true, "description": "SQL-Abfrage"},
        "database": {"type": "string", "required": false, "description": "Datenbankname für diese Abfrage"}
      }
    },
    ...
  ]
}
```

#### POST /api/execute_sql

Führt eine SQL-Abfrage aus.

**Parameter:**

```json
{
  "query": "SELECT * FROM users",
  "database": "optional_database_name"
}
```

**Antwort:**

```json
{
  "success": true,
  "rowCount": 10,
  "columns": ["id", "name", "email"],
  "rows": [
    {"id": 1, "name": "Max Mustermann", "email": "max@example.com"},
    ...
  ]
}
```

#### POST /api/change_database

Wechselt die aktive Datenbank für die aktuelle Verbindung.

**Parameter:**

```json
{
  "database": "database_name"
}
```

**Antwort:**

```json
{
  "success": true,
  "message": "Datenbank gewechselt zu database_name"
}
```

#### GET /api/list_databases

Listet alle verfügbaren Datenbanken auf.

**Antwort:**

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
    ...
  ]
}
```

#### POST /api/list_tables

Listet alle Tabellen in der aktuellen oder angegebenen Datenbank auf.

**Parameter:**

```json
{
  "database": "optional_database_name"
}
```

**Antwort:**

```json
{
  "tables": [
    {
      "TABLE_SCHEMA": "dbo",
      "TABLE_NAME": "users",
      "TABLE_TYPE": "BASE TABLE"
    },
    ...
  ]
}
```

#### POST /api/describe_table

Beschreibt eine Tabelle in der aktuellen oder angegebenen Datenbank.

**Parameter:**

```json
{
  "tableName": "users",
  "database": "optional_database_name"
}
```

**Antwort:**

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
    ...
  ],
  "indexes": [
    {
      "name": "PK_users",
      "type": "CLUSTERED",
      "is_unique": true,
      "columns": ["id"]
    },
    ...
  ]
}
```

### Tools-Endpunkte (MCP-Format)

Diese Endpunkte sind speziell für die externe Verwendung durch MCP-Tools konzipiert und geben Ergebnisse im MCP-Format zurück.

#### POST /tools/execute_sql

Führt eine SQL-Abfrage aus und gibt das Ergebnis im MCP-Format zurück.

**Parameter:**

```json
{
  "sql": "SELECT * FROM users",
  "database": "optional_database_name"
}
```

**Antwort:**

```json
{
  "content": [
    {
      "text": "{\"success\":true,\"rowCount\":10,\"columns\":[\"id\",\"name\",\"email\"],\"rows\":[{\"id\":1,\"name\":\"Max Mustermann\",\"email\":\"max@example.com\"}]}"
    }
  ]
}
```

#### POST /tools/change_database

Wechselt die aktive Datenbank und gibt das Ergebnis im MCP-Format zurück.

**Parameter:**

```json
{
  "database": "database_name"
}
```

**Antwort:**

```json
{
  "content": [
    {
      "text": "{\"success\":true,\"message\":\"Datenbank gewechselt zu database_name\"}"
    }
  ]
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

## Beispiele

### Beispiel: SQL-Abfrage ausführen

```python
import requests

url = "http://localhost:7007/api/execute_sql"
payload = {
    "query": "SELECT TOP 10 * FROM users",
    "database": "my_database"
}

response = requests.post(url, json=payload)
result = response.json()

if result.get('success'):
    print(f"Anzahl Zeilen: {result.get('rowCount')}")
    for row in result.get('rows', []):
        print(row)
else:
    print(f"Fehler: {result.get('error')}")
```

### Beispiel: Datenbank wechseln

```python
import requests

url = "http://localhost:7007/api/change_database"
payload = {
    "database": "my_database"
}

response = requests.post(url, json=payload)
result = response.json()

if result.get('success'):
    print(result.get('message'))
else:
    print(f"Fehler: {result.get('error')}")
```
