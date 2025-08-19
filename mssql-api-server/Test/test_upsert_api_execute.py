#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Test-Skript für die upsert_data API
"""

import sys
import os
import json
import requests

# Hinzufügen des übergeordneten Verzeichnisses zum Pfad für Importe
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Importieren der API-Funktionen
from APIs import check_upsert_data, BASE_URL

def test_update_existing_record():
    """Test mit einem existierenden Datensatz (ID=100)"""
    print("\n=== Test mit existierendem Datensatz (ID=100) ===")
    
    try:
        # Direkter API-Aufruf mit requests
        url = f"{BASE_URL}/api/upsert_data"
        data = {
            "table": "Sitze",
            "database": "SuPDatabase",
            "search_fields": {
                "ID": 100
            },
            "update_fields": {
                "Anteil": 3
            },
            "key_fields": ["ID"],
            "identity_columns": ["ID"]
        }
        
        headers = {"Content-Type": "application/json"}
        response = requests.post(url, json=data, headers=headers)
        
        if response.status_code == 200:
            result = response.json()
            print(f"Ergebnis: {json.dumps(result, indent=2, ensure_ascii=False)}")
            
            if result.get('success'):
                print(f"\nOperation: {result['operation']} (Code: {result['operation_code']})")
                print(f"Betroffene Zeilen: {result['affected_rows']}")
                
                if result['operation'] == 'update':
                    print("Datensatz wurde erfolgreich aktualisiert")
                    print("\nAktualisierte Daten:")
                    for row in result['result']:
                        print(f"ID: {row['ID']}, Sitzname: {row['Sitzname']}, Anteil: {row['Anteil']}")
                else:
                    print("Datensatz wurde eingefügt (unerwartetes Ergebnis)")
            else:
                print(f"\nFehler: {result.get('error')}")
        else:
            print(f"\nHTTP-Fehler: {response.status_code}")
            print(response.text)
    except Exception as e:
        print(f"Fehler beim Ausführen des Tests: {str(e)}")

def test_insert_new_record():
    """Test mit einem nicht existierenden Datensatz (ID=99999)"""
    print("\n=== Test mit nicht existierendem Datensatz (ID=99999) ===")
    
    try:
        # Direkter API-Aufruf mit requests
        url = f"{BASE_URL}/api/upsert_data"
        data = {
            "table": "Sitze",
            "database": "SuPDatabase",
            "search_fields": {
                "ID": 99999
            },
            "update_fields": {
                "Sitzname": "Test Sitz",
                "Nummer": 9999,
                "Anteil": 5
            },
            "key_fields": ["ID"],
            "identity_columns": ["ID"]
        }
        
        headers = {"Content-Type": "application/json"}
        response = requests.post(url, json=data, headers=headers)
        
        if response.status_code == 200:
            result = response.json()
            print(f"Ergebnis: {json.dumps(result, indent=2, ensure_ascii=False)}")
            
            if result.get('success'):
                print(f"\nOperation: {result['operation']} (Code: {result['operation_code']})")
                print(f"Betroffene Zeilen: {result['affected_rows']}")
                
                if result['operation'] == 'insert':
                    print("Datensatz wurde erfolgreich eingefügt")
                else:
                    print("Datensatz wurde aktualisiert (unerwartetes Ergebnis)")
            else:
                print(f"\nFehler: {result.get('error')}")
        else:
            print(f"\nHTTP-Fehler: {response.status_code}")
            print(response.text)
    except Exception as e:
        print(f"Fehler beim Ausführen des Tests: {str(e)}")

def test_multiple_search_fields():
    """Test mit mehreren Suchfeldern für existierenden Datensatz"""
    print("\n=== Test mit mehreren Suchfeldern für existierenden Datensatz ===")
    
    try:
        # Direkter API-Aufruf mit requests
        url = f"{BASE_URL}/api/upsert_data"
        data = {
            "table": "Personendaten",
            "database": "SuPDatabase",
            "search_fields": {
                "PersonenName": "Karlein", 
                "Personenvorname": "Jürgen"
            },
            "update_fields": {
                "factorial_id": 9999999
            },
            "key_fields": ["ID"],
            "identity_columns": ["ID"]
        }
        
        headers = {"Content-Type": "application/json"}
        response = requests.post(url, json=data, headers=headers)
        
        if response.status_code == 200:
            result = response.json()
            print(f"Ergebnis: {json.dumps(result, indent=2, ensure_ascii=False)}")
            
            if result.get('success'):
                print(f"\nOperation: {result['operation']} (Code: {result['operation_code']})")
                print(f"Betroffene Zeilen: {result['affected_rows']}")
                
                if result['operation'] == 'update':
                    print("Datensatz wurde erfolgreich aktualisiert")
                    print("\nAktualisierte Daten:")
                    for row in result['result']:
                        print(f"ID: {row['ID']}, Name: {row['PersonenName']}, Vorname: {row['Personenvorname']}, factorial_id: {row['factorial_id']}")
                else:
                    print("Datensatz wurde eingefügt (unerwartetes Ergebnis)")
            else:
                print(f"\nFehler: {result.get('error')}")
        else:
            print(f"\nHTTP-Fehler: {response.status_code}")
            print(response.text)
    except Exception as e:
        print(f"Fehler beim Ausführen des Tests: {str(e)}")

if __name__ == "__main__":
    print("=== Test der upsert_data API ===")
    
    # Test mit existierendem Datensatz (Update)
    test_update_existing_record()
    
    # Test mit nicht existierendem Datensatz (Insert)
    test_insert_new_record()
    
    # Test mit mehreren Suchfeldern
    test_multiple_search_fields()
