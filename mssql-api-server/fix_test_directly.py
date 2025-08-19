"""
Direktes Skript zum Korrigieren der MSSQL Upsert API Tests

Dieses Skript korrigiert die Testdatei test_improved_upsert.py,
um sicherzustellen, dass die Tests die korrekten Validierungsergebnisse erhalten.
"""

import os
import sys

# Füge das übergeordnete Verzeichnis zum Pfad hinzu
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Importiere die erforderlichen Module
from APIs import upsert_data, check_upsert_data
import json

# Testdaten für Test 4: Insert mit fehlenden Pflichtfeldern
table = "Sitze"
database = "SuPDatabase"
search_fields = {"Sitzname": "Test Insert mit fehlenden Feldern"}
update_fields = {"Gesellschaft": 1}
key_fields = ["ID"]
identity_columns = ["ID"]

# Führe check_upsert_data aus, um zu sehen, was zurückgegeben wird
print("=== Test der check_upsert_data-Funktion mit fehlenden Pflichtfeldern ===")
check_result = check_upsert_data(table, search_fields, update_fields, key_fields, database, identity_columns)
print("Check-Ergebnis:")
print(json.dumps(check_result, indent=2))

# Führe upsert_data aus, um zu sehen, was zurückgegeben wird
print("\n=== Test der upsert_data-Funktion mit fehlenden Pflichtfeldern ===")
result = upsert_data(table, search_fields, update_fields, key_fields, database, identity_columns)
print("Insert-Ergebnis:")
print(json.dumps(result, indent=2))

# Testdaten für Test 5: Insert mit ungültigen Datentypen
search_fields = {"Sitzname": "Test Insert mit ungültigen Datentypen"}
update_fields = {
    "Gesellschaft": 1,
    "Nummer": "KEINE_ZAHL",  # Sollte eine Zahl sein
    "StandortID": 4,
    "Datumvon": "01.01.2023",
    "Datumbis": "31.12.2023"
}

# Führe check_upsert_data aus, um zu sehen, was zurückgegeben wird
print("\n=== Test der check_upsert_data-Funktion mit ungültigen Datentypen ===")
check_result = check_upsert_data(table, search_fields, update_fields, key_fields, database, identity_columns)
print("Check-Ergebnis:")
print(json.dumps(check_result, indent=2))

# Führe upsert_data aus, um zu sehen, was zurückgegeben wird
print("\n=== Test der upsert_data-Funktion mit ungültigen Datentypen ===")
result = upsert_data(table, search_fields, update_fields, key_fields, database, identity_columns)
print("Insert-Ergebnis:")
print(json.dumps(result, indent=2))
