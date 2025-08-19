"""
Test-Skript für den upsert_data-Endpunkt
"""
import json
import requests

# API-Endpunkt
url = "http://localhost:7007/api/upsert_data"

# Testdaten gemäß der Dokumentation und der tatsächlichen Tabellenstruktur
data = {
    "operation": "insert",  # Ändern zu insert, da wir einen neuen Datensatz erstellen
    "table": "Aerzte",
    "key_fields": ["ID"],
    "identity_columns": ["ID"],  # ID ist eine Identity-Spalte
    "update_fields": {
        "ArztName": "Test Arzt",
        "ArztVorname": "Test",
        "Arztkennung": "TEST123",
        "Quartalsanzahl": 4,
        "Arztemailversand": "test@example.com"
    }
}

# Zuerst prüfen wir die Tabellenstruktur, um zu verstehen, welche Felder erforderlich sind
schema_url = "http://localhost:7007/api/schema/table/Aerzte"
schema_response = requests.get(schema_url)
if schema_response.status_code == 200:
    schema = schema_response.json()
    print("Tabellenstruktur:")
    for column in schema.get("columns", []):
        is_required = "Ja" if column.get("is_required") else "Nein"
        print(f"  - {column['column_name']}: {column['data_type']} (Erforderlich: {is_required})")
    print("\n")

# API-Aufruf
headers = {"Content-Type": "application/json"}
response = requests.post(url, json=data, headers=headers)

# Ausgabe der Antwort
print(f"Status Code: {response.status_code}")
print(f"Antwort: {json.dumps(response.json(), indent=2, ensure_ascii=False)}")

# Wenn der Aufruf fehlschlägt, versuchen wir es mit dem check_upsert_data-Endpunkt
if response.status_code != 200:
    print("\nPrüfe Daten mit check_upsert_data-Endpunkt...")
    check_url = "http://localhost:7007/api/check_upsert_data"
    check_data = {
        "operation": "upsert",
        "table": "Aerzte",
        "key_fields": ["ID"],
        "search_fields": {"ID": 999},
        "update_fields": data["update_fields"]
    }
    check_response = requests.post(check_url, json=check_data, headers=headers)
    print(f"Status Code: {check_response.status_code}")
    print(f"Antwort: {json.dumps(check_response.json(), indent=2, ensure_ascii=False)}")
