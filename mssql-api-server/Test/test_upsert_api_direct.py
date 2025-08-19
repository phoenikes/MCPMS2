#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Test-Skript für die check_upsert_data API (direkte API-Aufrufe)
"""

import sys
import os
import json
import requests

# Konfiguration
BASE_URL = "http://localhost:7007"
DATABASE = "SuPDatabase"

def check_upsert_data(table, search_fields, update_fields, key_fields, database=None, identity_columns=None, operation="upsert"):
    """API-Aufruf für check_upsert_data"""
    url = f"{BASE_URL}/api/check_upsert_data"
    payload = {
        "operation": operation,
        "table": table,
        "database": database,
        "search_fields": search_fields,
        "update_fields": update_fields,
        "key_fields": key_fields,
        "identity_columns": identity_columns
    }
    headers = {"Content-Type": "application/json"}
    response = requests.post(url, data=json.dumps(payload), headers=headers)
    return response.json()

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

def test_nonexisting_record():
    """Test mit einem nicht existierenden Datensatz"""
    print("\n=== Test mit nicht existierendem Datensatz (ID=99999) ===")
    
    try:
        result = check_upsert_data(
            table="Sitze",
            database="SuPDatabase",
            search_fields={"ID": 99999},
            update_fields={"Sitzname": "Neuer Sitz"},
            key_fields=["ID"],
            identity_columns=["ID"]
        )
        
        print(f"Ergebnis: {json.dumps(result, indent=2, ensure_ascii=False)}")
        
        if result.get('success'):
            print(f"\nOperation: {result['operation']} (Code: {result['operation_code']})")
            if result['operation'] == 'insert':
                print("Datensatz existiert nicht und sollte eingefügt werden")
            else:
                print("Datensatz existiert bereits und sollte aktualisiert werden")
        else:
            print(f"\nFehler: {result.get('error')}")
    except Exception as e:
        print(f"Fehler beim Ausführen des Tests: {str(e)}")

def test_multiple_search_fields():
    """Test mit mehreren Suchfeldern"""
    print("\n=== Test mit mehreren Suchfeldern ===")
    
    try:
        result = check_upsert_data(
            table="Sitze",
            database="SuPDatabase",
            search_fields={"Nummer": 2001, "Sitzname": "Test Sitz Update 2025-07-29 11:25:30"},
            update_fields={"Anteil": 4},  # Gültiges Feld mit korrektem Datentyp
            key_fields=["Nummer", "Sitzname"]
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

def test_existing_person_record():
    """Test mit einem existierenden Datensatz aus der Personendaten-Tabelle"""
    print("\n=== Test mit existierendem Datensatz aus Personendaten ===")
    
    try:
        result = check_upsert_data(
            table="Personendaten",
            database="SuPDatabase",
            search_fields={"Nummer": 1},
            update_fields={"Beschreibung": "Test Beschreibung"},
            key_fields=["Nummer"]
        )
        
        print(f"Ergebnis: {json.dumps(result, indent=2, ensure_ascii=False)}")
        
        if result.get('success'):
            print(f"\nOperation: {result['operation']} (Code: {result['operation_code']})")
            if result['operation'] == 'update':
                print("Datensatz existiert bereits und sollte aktualisiert werden")
                print("\nGefundene Datensätze:")
                for row in result['result']:
                    print(f"Nummer: {row['Nummer']}, Name: {row.get('Name', 'N/A')}")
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
        # Zuerst ID des Datensatzes finden
        find_result = check_upsert_data(
            table="Sitze",
            database="SuPDatabase",
            search_fields={"ID": 100},
            update_fields={},
            key_fields=["ID"]
        )
        
        if find_result.get('success') and find_result.get('result'):
            sitz = find_result['result'][0]
            nummer = sitz.get('Nummer')
            sitzname = sitz.get('Sitzname')
            
            # Dann mit mehreren Feldern suchen
            result = check_upsert_data(
                table="Sitze",
                database="SuPDatabase",
                search_fields={"Nummer": nummer, "Sitzname": sitzname},
                update_fields={"Beschreibung": "Testbeschreibung mit mehreren Suchfeldern"},
                key_fields=["Nummer", "Sitzname"]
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
        else:
            print("Konnte Testdatensatz nicht finden")
    except Exception as e:
        print(f"Fehler beim Ausführen des Tests: {str(e)}")

if __name__ == "__main__":
    print("=== Test der check_upsert_data API ===")
    
    # Test mit existierendem Datensatz in Sitze
    test_existing_record()
    
    # Test mit nicht existierendem Datensatz
    test_nonexisting_record()
    
    # Test mit mehreren Suchfeldern
    test_multiple_search_fields()
    
    # Test mit existierendem Datensatz in Personendaten
    test_existing_person_record()
    
    # Test mit mehreren Suchfeldern für existierenden Datensatz
    test_multiple_search_fields_existing()
