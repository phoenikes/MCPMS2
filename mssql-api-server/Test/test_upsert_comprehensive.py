#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Umfassender Test der Upsert-Funktion mit verschiedenen Szenarien.
Testet 10 verschiedene Fälle, um die Robustheit der Funktion zu bestätigen.
"""

import sys
import os
import logging
from pprint import pprint
import random
import string
import datetime

# Füge den Projektpfad zum Systempfad hinzu
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Importiere die zu testenden Funktionen
from APIs import upsert_data, check_upsert_data

# Konfiguriere Logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger(__name__)

# Testdatenbank
DATABASE = "SuPDatabase"

def generate_random_string(length=10):
    """Generiert einen zufälligen String."""
    return ''.join(random.choice(string.ascii_letters) for _ in range(length))

def generate_random_number(min_val=1000, max_val=9999):
    """Generiert eine zufällige Zahl."""
    return random.randint(min_val, max_val)

def get_date_string(days_offset=0):
    """Generiert ein Datum im Format DD.MM.YYYY mit optionalem Offset in Tagen."""
    date = datetime.datetime.now() + datetime.timedelta(days=days_offset)
    return date.strftime("%d.%m.%Y")

def run_test(test_name, data, expected_success=True, expected_operation=None):
    """Führt einen Test mit den angegebenen Daten durch."""
    print(f"\n=== Test: {test_name} ===")
    
    # Prüfe zuerst, ob der Datensatz existiert
    check_result = check_upsert_data(**data)
    print("Check-Ergebnis:")
    pprint(check_result)
    
    # Prüfe, ob das Ergebnis den Erwartungen entspricht
    if check_result.get('success') != expected_success:
        print(f"FEHLER: Check-Ergebnis success={check_result.get('success')}, erwartet war {expected_success}")
    else:
        print(f"OK: Check-Ergebnis success={check_result.get('success')}")
    
    if expected_operation and check_result.get('operation') != expected_operation:
        print(f"FEHLER: Check-Operation={check_result.get('operation')}, erwartet war {expected_operation}")
    else:
        print(f"OK: Check-Operation={check_result.get('operation', 'N/A')}")
    
    # Führe den Upsert durch
    result = upsert_data(**data)
    print("\nUpsert-Ergebnis:")
    pprint(result)
    
    # Prüfe, ob das Ergebnis den Erwartungen entspricht
    if result.get('success') != expected_success:
        print(f"FEHLER: Upsert-Ergebnis success={result.get('success')}, erwartet war {expected_success}")
    else:
        print(f"OK: Upsert-Ergebnis success={result.get('success')}")
    
    if expected_operation and result.get('operation') != expected_operation:
        print(f"FEHLER: Upsert-Operation={result.get('operation')}, erwartet war {expected_operation}")
    else:
        print(f"OK: Upsert-Operation={result.get('operation', 'N/A')}")
    
    return result

def main():
    """Hauptfunktion für die Tests."""
    print("Starte umfassende Tests der Upsert-Funktion...")
    
    # Generiere eine eindeutige Basis-ID für die Tests
    base_id = generate_random_number(10000, 99999)
    
    # Test 1: Einfügen eines neuen Datensatzes mit eindeutiger ID
    test1_data = {
        "table": "Sitze",
        "database": DATABASE,
        "search_fields": {"ID": base_id + 1},  # Eindeutige ID
        "update_fields": {
            "Sitzname": f"Test Sitz {base_id + 1}",
            "Nummer": base_id + 1,
            "Anteil": 1,
            "StandortID": 4,
            "Datumvon": get_date_string(),
            "Datumbis": get_date_string(365)
        },
        "key_fields": ["ID"],
        "identity_columns": ["ID"]
    }
    test1_result = run_test("Einfügen eines neuen Datensatzes mit eindeutiger ID", test1_data, expected_operation="insert")
    
    # Test 2: Aktualisieren des gerade eingefügten Datensatzes
    if test1_result.get('success'):
        # Bei einem INSERT ist das result-Array möglicherweise leer, da der neue Datensatz nicht zurückgegeben wird
        # Wir verwenden die ID aus dem search_fields
        inserted_id = base_id + 1
        if test1_result.get('result') and len(test1_result.get('result')) > 0:
            inserted_id = test1_result.get('result')[0].get('ID', base_id + 1)
        test2_data = {
            "table": "Sitze",
            "database": DATABASE,
            "search_fields": {"ID": inserted_id},
            "update_fields": {
                "Sitzname": f"Aktualisierter Sitz {inserted_id}"
            },
            "key_fields": ["ID"]
        }
        run_test("Aktualisieren des gerade eingefügten Datensatzes", test2_data, expected_operation="update")
    
    # Test 3: Einfügen mit mehreren Feldern im search_fields
    test3_data = {
        "table": "Sitze",
        "database": DATABASE,
        "search_fields": {
            "Nummer": base_id + 2,
            "StandortID": 4
        },
        "update_fields": {
            "Sitzname": f"Test Sitz {base_id + 2}",
            "Nummer": base_id + 2,
            "Anteil": 2,
            "StandortID": 4,
            "Datumvon": get_date_string(),
            "Datumbis": get_date_string(365)
        },
        "key_fields": ["ID"],
        "identity_columns": ["ID"]
    }
    test3_result = run_test("Einfügen mit mehreren Feldern im search_fields", test3_data, expected_operation="insert")
    
    # Test 4: Aktualisieren mit mehreren Feldern im search_fields
    if test3_result.get('success'):
        test4_data = {
            "table": "Sitze",
            "database": DATABASE,
            "search_fields": {
                "Nummer": base_id + 2,
                "StandortID": 4
            },
            "update_fields": {
                "Sitzname": f"Aktualisierter Sitz {base_id + 2}",
                "Anteil": 3
            },
            "key_fields": ["ID"]
        }
        run_test("Aktualisieren mit mehreren Feldern im search_fields", test4_data, expected_operation="update")
    
    # Test 5: Einfügen mit fehlenden Pflichtfeldern (sollte fehlschlagen)
    test5_data = {
        "table": "Sitze",
        "database": DATABASE,
        "search_fields": {"ID": base_id + 3},
        "update_fields": {
            "Sitzname": f"Test Sitz {base_id + 3}"
            # Fehlende Pflichtfelder: Nummer, StandortID, Datumvon, Datumbis
        },
        "key_fields": ["ID"],
        "identity_columns": ["ID"]
    }
    run_test("Einfügen mit fehlenden Pflichtfeldern", test5_data, expected_success=False, expected_operation="insert")
    
    # Test 6: Einfügen mit ungültigen Datentypen (sollte fehlschlagen)
    test6_data = {
        "table": "Sitze",
        "database": DATABASE,
        "search_fields": {"ID": base_id + 4},
        "update_fields": {
            "Sitzname": f"Test Sitz {base_id + 4}",
            "Nummer": "UNGÜLTIG",  # Sollte eine Zahl sein
            "StandortID": 4,
            "Datumvon": get_date_string(),
            "Datumbis": get_date_string(365)
        },
        "key_fields": ["ID"],
        "identity_columns": ["ID"]
    }
    run_test("Einfügen mit ungültigen Datentypen", test6_data, expected_success=False, expected_operation="insert")
    
    # Test 7: Einfügen eines neuen Datensatzes mit komplexen Daten
    test7_data = {
        "table": "Sitze",
        "database": DATABASE,
        "search_fields": {"ID": base_id + 5},
        "update_fields": {
            "Sitzname": f"Komplexer Test Sitz {base_id + 5}",
            "Nummer": base_id + 5,
            "Anteil": 5,
            "StandortID": 4,
            "Datumvon": get_date_string(),
            "Datumbis": get_date_string(365),
            "Gesellschaft": 1,
            "KostenstelleID": 2,
            "ArtSitz": 1,
            "bereich": 1
        },
        "key_fields": ["ID"],
        "identity_columns": ["ID"]
    }
    test7_result = run_test("Einfügen eines neuen Datensatzes mit komplexen Daten", test7_data, expected_operation="insert")
    
    # Test 8: Aktualisieren mit NULL-Werten
    if test7_result.get('success'):
        # Bei einem INSERT ist das result-Array möglicherweise leer, da der neue Datensatz nicht zurückgegeben wird
        # Wir verwenden die ID aus dem search_fields
        inserted_id = base_id + 5
        if test7_result.get('result') and len(test7_result.get('result')) > 0:
            inserted_id = test7_result.get('result')[0].get('ID', base_id + 5)
        test8_data = {
            "table": "Sitze",
            "database": DATABASE,
            "search_fields": {"ID": inserted_id},
            "update_fields": {
                "Gesellschaft": None,
                "KostenstelleID": None
            },
            "key_fields": ["ID"]
        }
        run_test("Aktualisieren mit NULL-Werten", test8_data, expected_operation="update")
    
    # Test 9: Einfügen mit leerem search_fields (sollte als INSERT behandelt werden)
    test9_data = {
        "table": "Sitze",
        "database": DATABASE,
        "search_fields": {},  # Leeres search_fields
        "update_fields": {
            "Sitzname": f"Test Sitz Leeres Search {base_id + 6}",
            "Nummer": base_id + 6,
            "Anteil": 6,
            "StandortID": 4,
            "Datumvon": get_date_string(),
            "Datumbis": get_date_string(365)
        },
        "key_fields": ["ID"],
        "identity_columns": ["ID"]
    }
    run_test("Einfügen mit leerem search_fields", test9_data, expected_operation="insert")
    
    # Test 10: Aktualisieren eines nicht existierenden Datensatzes (sollte zu INSERT werden)
    test10_data = {
        "table": "Sitze",
        "database": DATABASE,
        "search_fields": {"ID": 999999},  # Eine ID, die sicher nicht existiert
        "update_fields": {
            "Sitzname": f"Test Sitz Nicht Existierend {base_id + 7}",
            "Nummer": base_id + 7,
            "Anteil": 7,
            "StandortID": 4,
            "Datumvon": get_date_string(),
            "Datumbis": get_date_string(365)
        },
        "key_fields": ["ID"],
        "identity_columns": ["ID"]
    }
    run_test("Aktualisieren eines nicht existierenden Datensatzes", test10_data, expected_operation="insert")
    
    print("\nAlle Tests abgeschlossen!")

if __name__ == "__main__":
    main()
