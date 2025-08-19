#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Test-Skript für die check_upsert_data API
"""

import sys
import os
import json

# Füge den übergeordneten Ordner zum Pfad hinzu, um die APIs zu importieren
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    from APIs import check_upsert_data
except ImportError:
    print("Fehler: APIs.py konnte nicht importiert werden.")
    sys.exit(1)

def test_existing_record():
    """Test mit einem existierenden Datensatz"""
    print("\n=== Test mit existierendem Datensatz (ID=100) ===")
    
    try:
        result = check_upsert_data(
            table="Sitze",
            database="SuPDatabase",
            search_fields={"ID": 100},
            update_fields={"Sitzname": "Test Sitz"},
            key_fields=["ID"],
            identity_columns=["ID"]
        )
        
        print(f"Ergebnis: {json.dumps(result, indent=2, ensure_ascii=False)}")
        
        if result.get('success'):
            print(f"\nOperation: {result['operation']} (Code: {result['operation_code']})")
            if result['operation'] == 'update':
                print("Datensatz existiert bereits und sollte aktualisiert werden")
                print("\nGefundene Datensätze:")
                for row in result['result']:
                    print(f"ID: {row['ID']}, Sitzname: {row['Sitzname']}, Nummer: {row['Nummer']}")
            else:
                print("Datensatz existiert nicht und sollte eingefügt werden")
        else:
            print(f"\nFehler: {result.get('error')}")
    except Exception as e:
        print(f"Fehler beim Ausführen des Tests: {str(e)}")
        
    # Zusätzlicher Test mit mehreren Suchfeldern in der Sitze-Tabelle
    print("\n=== Test mit mehreren Suchfeldern in Sitze-Tabelle ===")
    
    try:
        result = check_upsert_data(
            table="Sitze",
            database="SuPDatabase",
            search_fields={"ID": 100, "Nummer": 2001},
            update_fields={"Sitzname": "Test Sitz mit mehreren Suchfeldern"},
            key_fields=["ID", "Nummer"],
            identity_columns=["ID"]
        )
        
        print(f"Ergebnis: {json.dumps(result, indent=2, ensure_ascii=False)}")
        
        if result.get('success'):
            print(f"\nOperation: {result['operation']} (Code: {result['operation_code']})")
            if result['operation'] == 'update':
                print("Datensatz existiert bereits und sollte aktualisiert werden")
                print("\nGefundene Datensätze:")
                for row in result['result']:
                    print(f"ID: {row['ID']}, Sitzname: {row['Sitzname']}, Nummer: {row['Nummer']}")
            else:
                print("Datensatz existiert nicht und sollte eingefügt werden")
        else:
            print(f"\nFehler: {result.get('error')}")
    except Exception as e:
        print(f"Fehler beim Ausführen des Tests: {str(e)}")

def test_nonexisting_record():
    """Test mit einem nicht existierenden Datensatz (ID=99999)"""
    print("\n=== Test mit nicht existierendem Datensatz (ID=99999) ===")
    
    try:
        result = check_upsert_data(
            table="Sitze",
            database="SuPDatabase",
            search_fields={"ID": 99999},
            update_fields={"Abschlag": "Neuer Eintrag"},
            key_fields=["ID"],
            identity_columns=["ID"]
        )
        
        print(f"Ergebnis: {json.dumps(result, indent=2, ensure_ascii=False)}")
        
        if result.get('success'):
            print(f"\nOperation: {result['operation']} (Code: {result['operation_code']})")
            if result['operation'] == 'update':
                print("Datensatz existiert bereits und sollte aktualisiert werden")
                print("\nGefundene Datensätze:")
                for row in result['result']:
                    print(row)
            else:
                print("Datensatz existiert nicht und sollte eingefügt werden")
        else:
            print(f"\nFehler: {result.get('error')}")
    except Exception as e:
        print(f"Fehler beim Ausführen des Tests: {str(e)}")

def test_multiple_search_fields():
    """Test mit mehreren Suchfeldern"""
    print("\n=== Test mit mehreren Suchfeldern ===")
    
    try:
        result = check_upsert_data(
            table="Personendaten",
            database="SuPDatabase",
            search_fields={"PersonenName": "Müller", "Personenvorname": "Hans"},
            update_fields={"factorial_id": 12345},
            key_fields=["PersonenName", "Personenvorname"]
        )
        
        print(f"Ergebnis: {json.dumps(result, indent=2, ensure_ascii=False)}")
        
        if result.get('success'):
            print(f"\nOperation: {result['operation']} (Code: {result['operation_code']})")
            print(f"Anzahl gefundener Datensätze: {len(result['result'])}")
            if result['operation'] == 'update':
                print("Datensatz existiert bereits und sollte aktualisiert werden")
                print("\nGefundene Datensätze:")
                for row in result['result']:
                    print(row)
            else:
                print("Datensatz existiert nicht und sollte eingefügt werden")
        else:
            print(f"\nFehler: {result.get('error')}")
    except Exception as e:
        print(f"Fehler beim Ausführen des Tests: {str(e)}")

def test_existing_person_record():
    """Test mit einem existierenden Datensatz aus der Personendaten-Tabelle"""
    print("\n=== Test mit existierendem Personendatensatz (ID=1476) ===")
    
    try:
        result = check_upsert_data(
            table="Personendaten",
            database="SuPDatabase",
            search_fields={"ID": 1476},
            update_fields={"factorial_id": 9999999},
            key_fields=["ID"],
            identity_columns=["ID"]
        )
        
        print(f"Ergebnis: {json.dumps(result, indent=2, ensure_ascii=False)}")
        
        if result.get('success'):
            print(f"\nOperation: {result['operation']} (Code: {result['operation_code']})")
            if result['operation'] == 'update':
                print("Datensatz existiert bereits und sollte aktualisiert werden")
                print("\nGefundene Datensätze:")
                for row in result['result']:
                    print(f"ID: {row['ID']}, Name: {row['PersonenName']}, Vorname: {row['Personenvorname']}")
            else:
                print("Datensatz existiert nicht und sollte eingefügt werden")
        else:
            print(f"\nFehler: {result.get('error')}")
    except Exception as e:
        print(f"Fehler beim Ausführen des Tests: {str(e)}")

def test_multiple_search_fields_existing():
    """Test mit mehreren Suchfeldern für existierenden Datensatz"""
    print("\n=== Test mit mehreren Suchfeldern für existierenden Datensatz ===")
    
    try:
        result = check_upsert_data(
            table="Personendaten",
            database="SuPDatabase",
            search_fields={"PersonenName": "Karlein", "Personenvorname": "Jürgen"},
            update_fields={"factorial_id": 9999999},
            key_fields=["ID"],
            identity_columns=["ID"]
        )
        
        print(f"Ergebnis: {json.dumps(result, indent=2, ensure_ascii=False)}")
        
        if result.get('success'):
            print(f"\nOperation: {result['operation']} (Code: {result['operation_code']})")
            print(f"Anzahl gefundener Datensätze: {len(result.get('result', []))}")
            if result['operation'] == 'update':
                print("Datensatz existiert bereits und sollte aktualisiert werden")
                print("\nGefundene Datensätze:")
                for row in result['result']:
                    print(f"ID: {row['ID']}, Name: {row['PersonenName']}, Vorname: {row['Personenvorname']}")
            else:
                print("Datensatz existiert nicht und sollte eingefügt werden")
        else:
            print(f"\nFehler: {result.get('error')}")
    except Exception as e:
        print(f"Fehler beim Ausführen des Tests: {str(e)}")

if __name__ == "__main__":
    print("=== Test der check_upsert_data API ===")
    
    # Test mit existierendem Datensatz in Sitze
    test_existing_record()
    
    # Test mit nicht existierendem Datensatz
    test_nonexisting_record()
    
    # Test mit mehreren Suchfeldern (nicht existierend)
    test_multiple_search_fields()
    
    # Test mit existierendem Datensatz in Personendaten
    test_existing_person_record()
    
    # Test mit mehreren Suchfeldern für existierenden Datensatz
    test_multiple_search_fields_existing()
