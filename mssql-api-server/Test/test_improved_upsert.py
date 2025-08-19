"""
Test für die verbesserte Upsert-API

Dieser Test prüft die verbesserte Upsert-API mit Pflichtfeld- und Datentyp-Validierung.
"""
import sys
import os
import unittest
import json
import requests
from pprint import pprint

# Füge den Projektpfad zum Systempfad hinzu, um den Import zu ermöglichen
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from APIs import check_upsert_data, upsert_data
from services.upsert_service import upsert_service

class TestImprovedUpsertAPI(unittest.TestCase):
    """Testklasse für die verbesserte Upsert-API"""
    
    def setUp(self):
        """Initialisiert die Testumgebung"""
        self.database = "SuPDatabase"
    
    def test_01_update_existing_record(self):
        """Test für das Update eines existierenden Datensatzes"""
        print("\n=== Test 1: Update eines existierenden Datensatzes (ID=100 in Sitze) ===")
        
        # Daten für das Update
        data = {
            "table": "Sitze",
            "database": self.database,
            "search_fields": {"ID": 100},
            "update_fields": {"Anteil": 5},
            "key_fields": ["ID"],
            "identity_columns": ["ID"]
        }
        
        # Prüfe zuerst, ob der Datensatz existiert
        check_result = check_upsert_data(**data)
        print("Check-Ergebnis:")
        pprint(check_result)
        
        self.assertTrue(check_result.get('success'), "Check sollte erfolgreich sein")
        self.assertEqual(check_result.get('operation'), "update", "Operation sollte 'update' sein")
        
        # Führe das Update durch
        result = upsert_data(**data)
        print("\nUpdate-Ergebnis:")
        pprint(result)
        
        self.assertTrue(result.get('success'), "Update sollte erfolgreich sein")
        self.assertEqual(result.get('operation'), "update", "Operation sollte 'update' sein")
        self.assertEqual(result.get('operation_code'), 1, "Operation-Code sollte 1 (Update) sein")
        
        # Prüfe, ob die Daten aktualisiert wurden
        if result.get('result'):
            updated_record = result['result'][0]
            self.assertEqual(updated_record.get('Anteil'), 5, "Anteil sollte auf 5 aktualisiert sein")
    
    def test_02_insert_new_record(self):
        """Test für das Einfügen eines neuen Datensatzes"""
        print("\n=== Test 2: Insert eines neuen Datensatzes in Sitze ===")
        
        # Daten für den Insert
        data = {
            "table": "Sitze",
            "database": self.database,
            "search_fields": {"ID": 99999},  # Eine ID, die sicher nicht existiert
            "update_fields": {
                "Sitzname": "Test Sitz",
                "Nummer": 9999,
                "Anteil": 1,
                "StandortID": 4,
                "Datumvon": "01.01.2025",
                "Datumbis": "31.12.2025"
            },
            "key_fields": ["ID"],
            "identity_columns": ["ID"]
        }
        
        # Prüfe zuerst, ob der Datensatz existiert
        check_result = check_upsert_data(**data)
        print("Check-Ergebnis:")
        pprint(check_result)
        
        self.assertTrue(check_result.get('success'), "Check sollte erfolgreich sein")
        self.assertEqual(check_result.get('operation'), "insert", "Operation sollte 'insert' sein")
        
        # Führe den Insert durch
        result = upsert_data(**data)
        print("\nInsert-Ergebnis:")
        pprint(result)
        
        self.assertTrue(result.get('success'), "Insert sollte erfolgreich sein")
        self.assertEqual(result.get('operation'), "insert", "Operation sollte 'insert' sein")
        self.assertEqual(result.get('operation_code'), 2, "Operation-Code sollte 2 (Insert) sein")
    
    def test_03_update_with_multiple_search_fields(self):
        """Test für das Update mit mehreren Suchfeldern"""
        print("\n=== Test 3: Update mit mehreren Suchfeldern (Personendaten) ===")
        
        # Daten für das Update
        data = {
            "table": "Personendaten",
            "database": self.database,
            "search_fields": {
                "PersonenName": "Karlein",
                "Personenvorname": "Jürgen"
            },
            "update_fields": {
                "factorial_id": 12345
            },
            "key_fields": ["ID"],
            "identity_columns": ["ID"]
        }
        
        # Prüfe zuerst, ob der Datensatz existiert
        check_result = check_upsert_data(**data)
        print("Check-Ergebnis:")
        pprint(check_result)
        
        self.assertTrue(check_result.get('success'), "Check sollte erfolgreich sein")
        
        # Führe die Operation durch
        result = upsert_data(**data)
        print("\nOperation-Ergebnis:")
        pprint(result)
        
        self.assertTrue(result.get('success'), "Operation sollte erfolgreich sein")
    
    def test_04_insert_with_missing_required_fields(self):
        """Test für das Einfügen mit fehlenden Pflichtfeldern"""
        print("\n=== Test 4: Insert mit fehlenden Pflichtfeldern ===")
        
        # Daten für den Insert mit fehlenden Pflichtfeldern
        table = "Sitze"
        database = self.database
        search_fields = {"ID": 99998}
        update_fields = {
            "Anteil": 1
            # Sitzname und Nummer fehlen, sind aber Pflichtfelder
        }
        key_fields = ["ID"]
        identity_columns = ["ID"]
        
        # Prüfe zuerst, ob der Datensatz existiert
        exists, rows = upsert_service.check_record_exists(table, search_fields, database)
        self.assertFalse(exists, "Datensatz sollte nicht existieren")
        
        # Kombiniere Felder für die Validierung
        combined_fields = {**search_fields, **update_fields}
        
        # Entferne Identity-Spalten
        for col in identity_columns:
            if col in combined_fields:
                del combined_fields[col]
        
        # Validiere Pflichtfelder
        valid_fields, missing_fields = upsert_service.validate_required_fields(table, combined_fields, database)
        
        print("Validierungsergebnis:")
        print(f"Gültige Felder: {valid_fields}")
        print(f"Fehlende Pflichtfelder: {missing_fields}")
        
        # Hier erwarten wir einen Fehler wegen fehlender Pflichtfelder
        self.assertFalse(valid_fields, "Validierung sollte fehlschlagen")
        self.assertTrue(len(missing_fields) > 0, "Es sollten fehlende Felder gemeldet werden")
        
        # Führe den Insert durch (sollte fehlschlagen)
        result = upsert_data(table, search_fields, update_fields, key_fields, database, identity_columns)
        print("\nInsert-Ergebnis:")
        pprint(result)
        
        self.assertFalse(result.get('success', True), "Insert sollte fehlschlagen")
        self.assertTrue("error" in result, "Es sollte ein Fehler gemeldet werden")
    
    def test_05_insert_with_invalid_data_types(self):
        """Test für das Einfügen mit ungültigen Datentypen"""
        print("\n=== Test 5: Insert mit ungültigen Datentypen ===")
        
        # Daten für den Insert mit ungültigen Datentypen
        table = "Sitze"
        database = self.database
        search_fields = {"ID": 99997}
        update_fields = {
            "Sitzname": "Test Sitz",
            "Nummer": "Dies ist keine Zahl",  # Nummer sollte eine Zahl sein
            "Anteil": 1
        }
        key_fields = ["ID"]
        identity_columns = ["ID"]
        
        # Prüfe zuerst, ob der Datensatz existiert
        exists, rows = upsert_service.check_record_exists(table, search_fields, database)
        self.assertFalse(exists, "Datensatz sollte nicht existieren")
        
        # Kombiniere Felder für die Validierung
        combined_fields = {**search_fields, **update_fields}
        
        # Entferne Identity-Spalten
        for col in identity_columns:
            if col in combined_fields:
                del combined_fields[col]
        
        # Validiere Datentypen
        valid_types, type_errors = upsert_service.validate_field_types(table, combined_fields, database)
        
        print("Validierungsergebnis:")
        print(f"Gültige Datentypen: {valid_types}")
        print(f"Typfehler: {type_errors}")
        
        # Hier erwarten wir einen Fehler wegen ungültiger Datentypen
        self.assertFalse(valid_types, "Typvalidierung sollte fehlschlagen")
        self.assertTrue(len(type_errors) > 0, "Es sollten Typfehler gemeldet werden")
        
        # Führe den Insert durch (sollte fehlschlagen)
        result = upsert_data(table, search_fields, update_fields, key_fields, database, identity_columns)
        print("\nInsert-Ergebnis:")
        pprint(result)
        
        self.assertFalse(result.get('success', True), "Insert sollte fehlschlagen")
        self.assertTrue("error" in result, "Es sollte ein Fehler gemeldet werden")

if __name__ == "__main__":
    unittest.main()
