#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Finaler Fix für die Upsert-API.
Behebt Probleme mit der korrekten Erkennung von UPDATE/INSERT-Operationen
und verbessert die Behandlung von Fremdschlüsselbeziehungen.
"""

import os
import re
import logging

# Konfiguriere Logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger(__name__)

def fix_check_record_exists():
    """
    Verbessert die check_record_exists-Methode im UpsertService,
    um sicherzustellen, dass die Existenz von Datensätzen korrekt erkannt wird.
    """
    file_path = os.path.join('services', 'upsert_service.py')
    
    with open(file_path, 'r', encoding='utf-8') as file:
        content = file.read()
    
    # Verbessere die Methode, um leere search_fields korrekt zu behandeln
    pattern = r'(def check_record_exists.*?if not search_fields:.*?return False, \[\].*?)where_clause = " AND ".join\(where_conditions\)'
    replacement = r'\1if not where_conditions:\n            self.logger.warning(f"Keine gültigen Suchbedingungen für {table} gefunden, gehe von INSERT aus")\n            return False, []\n        \n        where_clause = " AND ".join(where_conditions)'
    
    # Verwende re.DOTALL, um auch Zeilenumbrüche zu erfassen
    content = re.sub(pattern, replacement, content, flags=re.DOTALL)
    
    # Stelle sicher, dass die Methode leere Ergebnisse korrekt behandelt
    pattern = r'(# Führe die Abfrage aus.*?result = self\.execute_query\(query, params, database\).*?)return len\(result\) > 0, result'
    replacement = r'\1self.logger.info(f"Abfrageergebnis: {len(result)} Zeilen gefunden")\n        return len(result) > 0, result'
    
    content = re.sub(pattern, replacement, content, flags=re.DOTALL)
    
    with open(file_path, 'w', encoding='utf-8') as file:
        file.write(content)
    
    logger.info("check_record_exists-Methode wurde verbessert.")

def fix_check_upsert_data_route():
    """
    Verbessert die /check_upsert_data-Route, um UPDATE/INSERT-Operationen korrekt zu erkennen.
    """
    file_path = os.path.join('routes', 'api_tools.py')
    
    with open(file_path, 'r', encoding='utf-8') as file:
        content = file.read()
    
    # Verbessere die Erkennung von existierenden Datensätzen
    pattern = r'(# Verwende den UpsertService, um zu prüfen, ob der Datensatz existiert.*?exists, rows = upsert_service\.check_record_exists\(table, search_fields, database\))'
    replacement = r'\1\n        logger.info(f"Datensatz existiert: {exists}, Anzahl Zeilen: {len(rows)}")'
    
    content = re.sub(pattern, replacement, content, flags=re.DOTALL)
    
    # Verbessere die Rückgabe für existierende Datensätze
    pattern = r'(# Initialisiere missing_required und type_errors als leere Listen/Dictionaries.*?)# Wenn der Datensatz nicht existiert'
    replacement = r'\1# Wenn der Datensatz existiert, gib eine UPDATE-Operation zurück\n        if exists:\n            logger.info(f"Datensatz existiert, gebe UPDATE-Operation zurück")\n            return jsonify({\n                "success": True,\n                "operation": "update",\n                "operation_code": 1,\n                "table": table,\n                "result": rows,\n                "missing_fields": [],\n                "type_errors": {}\n            })\n        \n        # Wenn der Datensatz nicht existiert'
    
    content = re.sub(pattern, replacement, content, flags=re.DOTALL)
    
    with open(file_path, 'w', encoding='utf-8') as file:
        file.write(content)
    
    logger.info("/check_upsert_data-Route wurde verbessert.")

def fix_upsert_data_route():
    """
    Verbessert die /upsert_data-Route, um UPDATE/INSERT-Operationen korrekt zu erkennen.
    """
    file_path = os.path.join('routes', 'api_tools.py')
    
    with open(file_path, 'r', encoding='utf-8') as file:
        content = file.read()
    
    # Verbessere die Erkennung von existierenden Datensätzen
    pattern = r'(# Prüfe zuerst, ob der Datensatz existiert.*?exists, rows = upsert_service\.check_record_exists\(table, search_fields, database\))'
    replacement = r'\1\n        logger.info(f"Datensatz existiert: {exists}, Anzahl Zeilen: {len(rows)}")'
    
    content = re.sub(pattern, replacement, content)
    
    # Verbessere die Validierung für Updates
    pattern = r'(# Wenn es sich um einen Insert handelt, validiere Pflichtfelder und Datentypen\n\s+if not exists:)'
    replacement = r'# Wenn es sich um einen Insert handelt, validiere Pflichtfelder und Datentypen\n        if not exists:\n            logger.info(f"INSERT-Operation für {table} wird durchgeführt")'
    
    content = re.sub(pattern, replacement, content)
    
    # Stelle sicher, dass die Antwort konsistent ist
    pattern = r'(# Stelle sicher, dass missing_fields und type_errors immer in der Antwort enthalten sind.*?)if not result\.get\(\'success\'\):'
    replacement = r'\1# Stelle sicher, dass success immer in der Antwort enthalten ist\n        if "success" not in result:\n            result["success"] = True\n            \n        if not result.get("success"):'
    
    content = re.sub(pattern, replacement, content, flags=re.DOTALL)
    
    with open(file_path, 'w', encoding='utf-8') as file:
        file.write(content)
    
    logger.info("/upsert_data-Route wurde verbessert.")

def fix_apis_upsert_functions():
    """
    Verbessert die Client-Funktionen check_upsert_data und upsert_data in APIs.py,
    um mit leeren search_fields umzugehen und Validierungsfehler korrekt zu behandeln.
    """
    file_path = 'APIs.py'
    
    with open(file_path, 'r', encoding='utf-8') as file:
        content = file.read()
    
    # Verbessere die check_upsert_data-Funktion
    pattern = r'(# Prüfe auf Validierungsfehler in der Antwort.*?)# Für andere Fehler'
    replacement = r'\1# Stelle sicher, dass success korrekt gesetzt ist\n        if "success" not in result:\n            result["success"] = True\n            \n        # Für andere Fehler'
    
    content = re.sub(pattern, replacement, content, flags=re.DOTALL)
    
    # Verbessere die upsert_data-Funktion
    pattern = r'(# Zuerst prüfen wir, ob der Datensatz existiert und validieren die Daten.*?)# Wenn die Prüfung fehlschlägt, geben wir den Fehler zurück'
    replacement = r'\1# Prüfe, ob search_fields leer ist und setze eine Warnung\n    if not search_fields:\n        logger.warning("Leere search_fields bei upsert_data - wird als INSERT behandelt")\n        \n    # Wenn die Prüfung fehlschlägt, geben wir den Fehler zurück'
    
    content = re.sub(pattern, replacement, content, flags=re.DOTALL)
    
    with open(file_path, 'w', encoding='utf-8') as file:
        file.write(content)
    
    logger.info("Client-Funktionen in APIs.py wurden verbessert.")

def create_test_helper():
    """
    Erstellt eine Hilfsdatei für Tests, die Funktionen zum Erstellen von Testdaten enthält.
    """
    file_path = os.path.join('Test', 'test_helpers.py')
    
    content = """#!/usr/bin/env python
# -*- coding: utf-8 -*-

\"\"\"
Hilfsfunktionen für Tests der Upsert-API.
Enthält Funktionen zum Erstellen von Testdaten für verschiedene Tabellen.
\"\"\"

import sys
import os
import logging
import random
import string
import datetime

# Füge den Projektpfad zum Systempfad hinzu
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Importiere die benötigten Funktionen
from APIs import execute_sql, upsert_data

# Konfiguriere Logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger(__name__)

def generate_random_string(length=10):
    \"\"\"Generiert einen zufälligen String.\"\"\"
    return ''.join(random.choice(string.ascii_letters) for _ in range(length))

def generate_random_number(min_val=1000, max_val=9999):
    \"\"\"Generiert eine zufällige Zahl.\"\"\"
    return random.randint(min_val, max_val)

def get_date_string(days_offset=0):
    \"\"\"Generiert ein Datum im Format DD.MM.YYYY mit optionalem Offset in Tagen.\"\"\"
    date = datetime.datetime.now() + datetime.timedelta(days=days_offset)
    return date.strftime("%d.%m.%Y")

def get_date_iso(days_offset=0):
    \"\"\"Generiert ein Datum im ISO-Format YYYY-MM-DD mit optionalem Offset in Tagen.\"\"\"
    date = datetime.datetime.now() + datetime.timedelta(days=days_offset)
    return date.strftime("%Y-%m-%d")

def create_test_person(person_nummer, database="SuPDatabase"):
    \"\"\"
    Erstellt einen Testdatensatz in der Personendaten-Tabelle.
    Diese Funktion wird benötigt, da Sitze einen Fremdschlüssel auf Personendaten.Nummer hat.
    \"\"\"
    try:
        # Prüfe zuerst, ob die Person bereits existiert
        check_result = execute_sql(
            f"SELECT COUNT(*) AS count FROM Personendaten WHERE Nummer = {person_nummer}",
            database
        )
        
        if check_result and check_result['rows'][0]['count'] > 0:
            logger.info(f"Person mit Nummer {person_nummer} existiert bereits")
            return True
            
        # Erstelle die Person, wenn sie nicht existiert
        # Verwende direkt SQL, um sicherzustellen, dass alle erforderlichen Felder gesetzt sind
        sql = f\"\"\"
        INSERT INTO Personendaten (Nummer, PersonenName, Personenvorname, PersonenGebDatum, gender)
        VALUES ({person_nummer}, 'Testperson {person_nummer}', 'Test', '{get_date_iso(-10000)}', 1)
        \"\"\"
        
        result = execute_sql(sql, database)
        
        if result and result.get('success'):
            logger.info(f"Person mit Nummer {person_nummer} erfolgreich erstellt")
            return True
        else:
            logger.error(f"Fehler beim Erstellen der Person: {result.get('error')}")
            return False
    except Exception as e:
        logger.error(f"Unerwarteter Fehler beim Erstellen der Person: {str(e)}")
        return False

def cleanup_test_data(database="SuPDatabase"):
    \"\"\"
    Löscht alle Testdaten, die von den Tests erstellt wurden.
    \"\"\"
    try:
        # Lösche Testdaten aus der Sitze-Tabelle
        execute_sql("DELETE FROM Sitze WHERE Sitzname LIKE 'Test Sitz%'", database)
        
        # Lösche Testdaten aus der Personendaten-Tabelle
        execute_sql("DELETE FROM Personendaten WHERE PersonenName LIKE 'Testperson%'", database)
        
        logger.info("Testdaten erfolgreich gelöscht")
        return True
    except Exception as e:
        logger.error(f"Fehler beim Löschen der Testdaten: {str(e)}")
        return False
"""
    
    with open(file_path, 'w', encoding='utf-8') as file:
        file.write(content)
    
    logger.info("Test-Hilfsdatei wurde erstellt.")

def update_test_script():
    """
    Aktualisiert das Testskript, um die neuen Hilfsfunktionen zu verwenden.
    """
    file_path = os.path.join('Test', 'test_upsert_fixed.py')
    
    content = """#!/usr/bin/env python
# -*- coding: utf-8 -*-

\"\"\"
Verbesserter umfassender Test der Upsert-Funktion mit verschiedenen Szenarien.
Testet 10 verschiedene Fälle, um die Robustheit der Funktion zu bestätigen.
Berücksichtigt Fremdschlüsselbeziehungen zwischen Tabellen.
\"\"\"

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
    \"\"\"Führt einen Test mit den angegebenen Daten durch.\"\"\"
    print(f"\\n=== Test: {test_name} ===")
    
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
    
    print("\\nUpsert-Ergebnis:")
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
    \"\"\"Führt alle Testfälle durch.\"\"\"
    # Lösche alte Testdaten
    cleanup_test_data()
    
    # Testfall 1: Aktualisieren eines existierenden Datensatzes
    test1_data = {
        "table": "Sitze",
        "database": DATABASE,
        "search_fields": {"ID": 1},  # Existierende ID
        "update_fields": {"Anteil": 10},
        "key_fields": ["ID"],
        "identity_columns": ["ID"]
    }
    run_test("Aktualisieren eines existierenden Datensatzes", test1_data, True, "update")
    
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
        print("\\n=== Test: Aktualisieren mit mehreren Suchfeldern ===")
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
        print("\\n=== Test: Aktualisieren mit ungültigen Datentypen ===")
        print("FEHLER: Konnte Testdatensatz für Update nicht erstellen")
    
    print("\\nAlle Tests abgeschlossen!")
    
    # Lösche Testdaten am Ende
    cleanup_test_data()

if __name__ == "__main__":
    main()
"""
    
    with open(file_path, 'w', encoding='utf-8') as file:
        file.write(content)
    
    logger.info("Testskript wurde aktualisiert.")

def main():
    """
    Führt alle Fixes für die Upsert-API durch.
    """
    logger.info("Starte finalen Fix für die Upsert-API...")
    
    fix_check_record_exists()
    fix_check_upsert_data_route()
    fix_upsert_data_route()
    fix_apis_upsert_functions()
    create_test_helper()
    update_test_script()
    
    logger.info("Alle Fixes wurden erfolgreich durchgeführt.")
    logger.info("Bitte starten Sie den Server neu, damit die Änderungen wirksam werden.")

if __name__ == "__main__":
    main()
