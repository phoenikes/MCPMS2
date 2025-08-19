#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Test-Skript für die upsert_data API (direkte API-Aufrufe)
"""

import sys
import os
import json
import requests
import datetime

# Konfiguration
BASE_URL = "http://localhost:7007"
DATABASE = "SuPDatabase"

def upsert_data(table, search_fields, update_fields, key_fields, database=None, identity_columns=None, operation="upsert"):
    """API-Aufruf für upsert_data"""
    url = f"{BASE_URL}/api/upsert_data"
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

def test_update_existing_record():
    """Test zum Aktualisieren eines existierenden Datensatzes"""
    print("\n=== Test zum Aktualisieren eines existierenden Datensatzes (ID=100) ===")
    
    # Aktueller Zeitstempel für eindeutige Beschreibung
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    new_name = f"Test Sitz Update {timestamp}"
    
    try:
        result = upsert_data(
            table="Sitze",
            database="SuPDatabase",
            search_fields={"ID": 100},
            update_fields={"Sitzname": new_name},
            key_fields=["ID"],
            identity_columns=["ID"],
            operation="update"
        )
        
        print(f"Ergebnis: {json.dumps(result, indent=2, ensure_ascii=False)}")
        
        if result.get('success'):
            print(f"\nOperation: {result['operation']} (Code: {result['operation_code']})")
            print(f"Betroffene Zeilen: {result.get('affected_rows', 0)}")
            if result['operation'] == 'update':
                print("Datensatz wurde erfolgreich aktualisiert")
                print("\nAktualisierter Datensatz:")
                for row in result.get('result', []):
                    print(f"ID: {row['ID']}, Sitzname: {row['Sitzname']}, Nummer: {row['Nummer']}")
            else:
                print("Unerwartete Operation")
        else:
            print(f"\nFehler: {result.get('error')}")
    except Exception as e:
        print(f"Fehler beim Ausführen des Tests: {str(e)}")

def test_update_kostenstelle():
    """Test zum Aktualisieren einer Kostenstelle"""
    print("\n=== Test zum Aktualisieren einer Kostenstelle ===")
    
    # Aktueller Zeitstempel für eindeutige Beschreibung
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    new_description = f"Kostenstelle Beschreibung Update {timestamp}"
    
    try:
        # Zuerst eine existierende Kostenstelle finden
        find_url = f"{BASE_URL}/api/execute_sql"
        find_payload = {
            "query": "SELECT TOP 1 * FROM Kostenstellen",
            "database": "SuPDatabase"
        }
        headers = {"Content-Type": "application/json"}
        find_response = requests.post(find_url, data=json.dumps(find_payload), headers=headers)
        find_result = find_response.json()
        
        if find_result.get('success') and find_result.get('rows'):
            kostenstelle = find_result['rows'][0]
            kostenstellen_id = kostenstelle['ID']
            
            # Dann die Kostenstelle aktualisieren
            result = upsert_data(
                table="Kostenstellen",
                database="SuPDatabase",
                search_fields={"ID": kostenstellen_id},
                update_fields={"Beschreibung": new_description},
                key_fields=["ID"],
                identity_columns=["ID"],
                operation="update"
            )
            
            print(f"Ergebnis: {json.dumps(result, indent=2, ensure_ascii=False)}")
            
            if result.get('success'):
                print(f"\nOperation: {result['operation']} (Code: {result['operation_code']})")
                print(f"Betroffene Zeilen: {result.get('affected_rows', 0)}")
                if result['operation'] == 'update':
                    print("Kostenstelle wurde erfolgreich aktualisiert")
                    print("\nAktualisierte Kostenstelle:")
                    for row in result.get('result', []):
                        print(f"ID: {row['ID']}, Name: {row.get('Name', 'N/A')}, Beschreibung: {row.get('Beschreibung', 'N/A')}")
                else:
                    print("Unerwartete Operation")
            else:
                print(f"\nFehler: {result.get('error')}")
        else:
            print("Konnte keine Kostenstelle zum Testen finden")
    except Exception as e:
        print(f"Fehler beim Ausführen des Tests: {str(e)}")

def test_insert_new_record():
    """Test zum Einfügen eines neuen Datensatzes"""
    print("\n=== Test zum Einfügen eines neuen Datensatzes ===")
    
    # Aktueller Zeitstempel für eindeutige Werte
    timestamp = datetime.datetime.now().strftime("%Y%m%d%H%M%S")
    new_nummer = f"T{timestamp}"
    new_name = f"Testsitz {timestamp}"
    
    try:
        result = upsert_data(
            table="Sitze",
            database="SuPDatabase",
            search_fields={"Nummer": new_nummer},
            update_fields={
                "Sitzname": new_name,
                "StandortID": 1,
                "Anteil": 1,
                "Datumvon": "01.01.2025",
                "Datumbis": "31.12.2025"
            },
            key_fields=["Nummer"],
            operation="insert"
        )
        
        print(f"Ergebnis: {json.dumps(result, indent=2, ensure_ascii=False)}")
        
        if result.get('success'):
            print(f"\nOperation: {result['operation']} (Code: {result['operation_code']})")
            print(f"Betroffene Zeilen: {result.get('affected_rows', 0)}")
            if result['operation'] == 'insert':
                print("Neuer Datensatz wurde erfolgreich eingefügt")
                print("\nEingefügter Datensatz:")
                for row in result.get('result', []):
                    print(f"ID: {row['ID']}, Sitzname: {row['Sitzname']}, Nummer: {row['Nummer']}")
            else:
                print("Unerwartete Operation")
        else:
            print(f"\nFehler: {result.get('error')}")
    except Exception as e:
        print(f"Fehler beim Ausführen des Tests: {str(e)}")

if __name__ == "__main__":
    print("=== Test der upsert_data API ===")
    
    # Test zum Aktualisieren eines existierenden Datensatzes
    test_update_existing_record()
    
    # Test zum Aktualisieren einer Kostenstelle
    test_update_kostenstelle()
    
    # Test zum Einfügen eines neuen Datensatzes
    test_insert_new_record()
