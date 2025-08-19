#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Verbesserter umfassender Test der Upsert-Funktion mit verschiedenen Szenarien.
Testet 10 verschiedene Fälle, um die Robustheit der Funktion zu bestätigen.
Berücksichtigt Fremdschlüsselbeziehungen zwischen Tabellen.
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
from Test.test_helpers import create_test_person, generate_random_number, get_date_string, cleanup_test_data

# Konfiguriere Logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger(__name__)

# Testdatenbank
DATABASE = "SuPDatabase"

def run_test(test_name, data, expected_success=True, expected_operation=None):
    """Führt einen Test mit den angegebenen Daten durch."""
    print(f"\n=== Test: {test_name} ===")
    
    # Wenn Nummer im search_fields oder update_fields vorhanden ist, erstelle zuerst die Person
    person_nummer = None
    if 'search_fields' in data and 'Nummer' in data['search_fields']:
        person_nummer = data['search_fields']['Nummer']
    elif 'update_fields' in data and 'Nummer' in data['update_fields']:
        person_nummer = data['update_fields']['Nummer']
        
    if person_nummer:
        if not create_test_person(person_nummer):
            print(f"FEHLER: Konnte Testperson mit Nummer {person_nummer} nicht erstellen")
            return False
    
    # Prüfe zuerst, ob der Datensatz existiert
    check_result = check_upsert_data(
        table=data['table'],
        search_fields=data['search_fields'],
        update_fields=data['update_fields'],
        key_fields=data['key_fields'],
        database=data.get('database'),
        identity_columns=data.get('identity_columns', [])
    )
    
    print("Check-Ergebnis:")
    pprint(check_result)
    
    # Prüfe, ob das Ergebnis den Erwartungen entspricht
    check_success = check_result.get('success', False)
    check_operation = check_result.get('operation')
    
    if check_success == expected_success:
        print(f"OK: Check-Ergebnis success={check_success}")
    else:
        print(f"FEHLER: Check-Ergebnis success={check_success}, erwartet war {expected_success}")
        
    if expected_operation and check_operation == expected_operation:
        print(f"OK: Check-Operation={check_operation}")
    elif expected_operation:
        print(f"FEHLER: Check-Operation={check_operation}, erwartet war {expected_operation}")
    
    # Führe die eigentliche Upsert-Operation durch
    upsert_result = upsert_data(
        table=data['table'],
        search_fields=data['search_fields'],
        update_fields=data['update_fields'],
        key_fields=data['key_fields'],
        database=data.get('database'),
        identity_columns=data.get('identity_columns', [])
    )
    
    print("\nUpsert-Ergebnis:")
    pprint(upsert_result)
    
    # Prüfe, ob das Ergebnis den Erwartungen entspricht
    upsert_success = upsert_result.get('success', False)
    upsert_operation = upsert_result.get('operation')
    
    if upsert_success == expected_success:
        print(f"OK: Upsert-Ergebnis success={upsert_success}")
    else:
        print(f"FEHLER: Upsert-Ergebnis success={upsert_success}, erwartet war {expected_success}")
        
    if expected_operation and upsert_operation == expected_operation:
        print(f"OK: Upsert-Operation={upsert_operation}")
    elif expected_operation:
        print(f"FEHLER: Upsert-Operation={upsert_operation}, erwartet war {expected_operation}")
        
    return upsert_success == expected_success

def main():
    """Führt alle Testfälle durch."""
    # Lösche alte Testdaten
    cleanup_test_data()
    
    # Testfall 1: Aktualisieren eines existierenden Datensatzes
    # Zuerst einen Datensatz einfügen, den wir dann aktualisieren können
    person_nummer = generate_random_number(10000, 19999)
    create_test_person(person_nummer)
    
    insert_data = {
        "table": "Sitze",
        "database": DATABASE,
        "search_fields": {},
        "update_fields": {
            "Sitzname": f"Test Sitz Update {person_nummer}",
            "Nummer": person_nummer,
            "Anteil": 5,
            "StandortID": 4,
            "Datumvon": get_date_string(),
            "Datumbis": get_date_string(365)
        },
        "key_fields": ["ID"],
        "identity_columns": ["ID"]
    }
    
    insert_result = upsert_data(**insert_data)
    
    if insert_result.get('success'):
        # Hole die ID des eingefügten Datensatzes
        inserted_id = None
        if 'result' in insert_result and insert_result['result']:
            inserted_id = insert_result['result'][0]['ID']
        else:
            # Suche nach dem Datensatz
            from APIs import execute_sql
            search_result = execute_sql(f"SELECT ID FROM Sitze WHERE Sitzname = 'Test Sitz Update {person_nummer}'", DATABASE)
            if search_result['success'] and search_result['rows']:
                inserted_id = search_result['rows'][0]['ID']
        
        if inserted_id:
            test1_data = {
                "table": "Sitze",
                "database": DATABASE,
                "search_fields": {"ID": inserted_id},
                "update_fields": {"Anteil": 10},
                "key_fields": ["ID"],
                "identity_columns": ["ID"]
            }
            run_test("Aktualisieren eines existierenden Datensatzes", test1_data, True, "update")
        else:
            print("\n=== Test: Aktualisieren eines existierenden Datensatzes ===")
            print("FEHLER: Konnte ID des eingefügten Datensatzes nicht ermitteln")
    else:
        print("\n=== Test: Aktualisieren eines existierenden Datensatzes ===")
        print("FEHLER: Konnte Testdatensatz für Update nicht erstellen")
    
    # Testfall 2: Einfügen eines neuen Datensatzes
    person_nummer = generate_random_number(10000, 19999)
    test2_data = {
        "table": "Sitze",
        "database": DATABASE,
        "search_fields": {"Sitzname": f"Test Sitz {person_nummer}"},
        "update_fields": {
            "Nummer": person_nummer,
            "Anteil": 1,
            "StandortID": 4,
            "Datumvon": get_date_string(),
            "Datumbis": get_date_string(365)
        },
        "key_fields": ["ID"],
        "identity_columns": ["ID"]
    }
    run_test("Einfügen eines neuen Datensatzes", test2_data, True, "insert")
    
    # Testfall 3: Einfügen mit mehreren Feldern im search_fields
    person_nummer = generate_random_number(10000, 19999)
    test3_data = {
        "table": "Sitze",
        "database": DATABASE,
        "search_fields": {
            "Nummer": person_nummer,
            "StandortID": 4
        },
        "update_fields": {
            "Sitzname": f"Test Sitz {person_nummer}",
            "Anteil": 2,
            "Datumvon": get_date_string(),
            "Datumbis": get_date_string(365)
        },
        "key_fields": ["ID"],
        "identity_columns": ["ID"]
    }
    run_test("Einfügen mit mehreren Feldern im search_fields", test3_data, True, "insert")
    
    # Testfall 4: Einfügen mit fehlenden Pflichtfeldern
    test4_data = {
        "table": "Sitze",
        "database": DATABASE,
        "search_fields": {"Sitzname": "Test Sitz Fehlende Felder"},
        "update_fields": {},
        "key_fields": ["ID"],
        "identity_columns": ["ID"]
    }
    run_test("Einfügen mit fehlenden Pflichtfeldern", test4_data, False, "insert")
    
    # Testfall 5: Einfügen mit ungültigen Datentypen
    person_nummer = generate_random_number(10000, 19999)
    test5_data = {
        "table": "Sitze",
        "database": DATABASE,
        "search_fields": {"Sitzname": "Test Sitz Ungültige Typen"},
        "update_fields": {
            "Nummer": person_nummer,
            "StandortID": "ungültig",  # Sollte eine Zahl sein
            "Datumvon": get_date_string(),
            "Datumbis": get_date_string(365)
        },
        "key_fields": ["ID"],
        "identity_columns": ["ID"]
    }
    run_test("Einfügen mit ungültigen Datentypen", test5_data, False, "insert")
    
    # Testfall 6: Einfügen eines neuen Datensatzes mit komplexen Daten
    person_nummer = generate_random_number(10000, 19999)
    test6_data = {
        "table": "Sitze",
        "database": DATABASE,
        "search_fields": {"Sitzname": f"Komplexer Test Sitz {person_nummer}"},
        "update_fields": {
            "Nummer": person_nummer,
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
    run_test("Einfügen eines neuen Datensatzes mit komplexen Daten", test6_data, True, "insert")
    
    # Testfall 7: Einfügen mit leerem search_fields
    person_nummer = generate_random_number(10000, 19999)
    test7_data = {
        "table": "Sitze",
        "database": DATABASE,
        "search_fields": {},
        "update_fields": {
            "Sitzname": f"Test Sitz Leeres Search {person_nummer}",
            "Nummer": person_nummer,
            "Anteil": 6,
            "StandortID": 4,
            "Datumvon": get_date_string(),
            "Datumbis": get_date_string(365)
        },
        "key_fields": ["ID"],
        "identity_columns": ["ID"]
    }
    run_test("Einfügen mit leerem search_fields", test7_data, True, "insert")
    
    # Testfall 8: Aktualisieren eines nicht existierenden Datensatzes
    person_nummer = generate_random_number(10000, 19999)
    test8_data = {
        "table": "Sitze",
        "database": DATABASE,
        "search_fields": {"ID": 99999},  # Nicht existierende ID
        "update_fields": {
            "Sitzname": f"Test Sitz Nicht Existierend {person_nummer}",
            "Nummer": person_nummer,
            "Anteil": 7,
            "StandortID": 4,
            "Datumvon": get_date_string(),
            "Datumbis": get_date_string(365)
        },
        "key_fields": ["ID"],
        "identity_columns": ["ID"]
    }
    run_test("Aktualisieren eines nicht existierenden Datensatzes", test8_data, True, "insert")
    
    # Testfall 9: Aktualisieren mit mehreren Suchfeldern
    # Zuerst einen Datensatz einfügen
    person_nummer = generate_random_number(10000, 19999)
    insert_data = {
        "table": "Sitze",
        "database": DATABASE,
        "search_fields": {},
        "update_fields": {
            "Sitzname": f"Test Sitz Multi Update {person_nummer}",
            "Nummer": person_nummer,
            "Anteil": 8,
            "StandortID": 4,
            "Datumvon": get_date_string(),
            "Datumbis": get_date_string(365)
        },
        "key_fields": ["ID"],
        "identity_columns": ["ID"]
    }
    
    # Erstelle zuerst die Testperson
    create_test_person(person_nummer)
    
    insert_result = upsert_data(**insert_data)
    
    if insert_result.get('success'):
        # Jetzt den Datensatz aktualisieren
        test9_data = {
            "table": "Sitze",
            "database": DATABASE,
            "search_fields": {
                "Sitzname": f"Test Sitz Multi Update {person_nummer}",
                "Nummer": person_nummer
            },
            "update_fields": {
                "Anteil": 9,
                "StandortID": 5
            },
            "key_fields": ["ID"],
            "identity_columns": ["ID"]
        }
        run_test("Aktualisieren mit mehreren Suchfeldern", test9_data, True, "update")
    else:
        print("\n=== Test: Aktualisieren mit mehreren Suchfeldern ===")
        print("FEHLER: Konnte Testdatensatz für Update nicht erstellen")
    
    # Testfall 10: Aktualisieren mit ungültigen Datentypen
    # Zuerst einen Datensatz einfügen
    person_nummer = generate_random_number(10000, 19999)
    insert_data = {
        "table": "Sitze",
        "database": DATABASE,
        "search_fields": {},
        "update_fields": {
            "Sitzname": f"Test Sitz Update Typen {person_nummer}",
            "Nummer": person_nummer,
            "Anteil": 10,
            "StandortID": 4,
            "Datumvon": get_date_string(),
            "Datumbis": get_date_string(365)
        },
        "key_fields": ["ID"],
        "identity_columns": ["ID"]
    }
    
    # Erstelle zuerst die Testperson
    create_test_person(person_nummer)
    
    insert_result = upsert_data(**insert_data)
    
    if insert_result.get('success'):
        # Jetzt den Datensatz mit ungültigen Datentypen aktualisieren
        test10_data = {
            "table": "Sitze",
            "database": DATABASE,
            "search_fields": {"Sitzname": f"Test Sitz Update Typen {person_nummer}"},
            "update_fields": {
                "Anteil": "ungültig"  # Sollte eine Zahl sein
            },
            "key_fields": ["ID"],
            "identity_columns": ["ID"]
        }
        run_test("Aktualisieren mit ungültigen Datentypen", test10_data, False, "update")
    else:
        print("\n=== Test: Aktualisieren mit ungültigen Datentypen ===")
        print("FEHLER: Konnte Testdatensatz für Update nicht erstellen")
    
    print("\nAlle Tests abgeschlossen!")
    
    # Lösche Testdaten am Ende
    cleanup_test_data()

if __name__ == "__main__":
    main()
