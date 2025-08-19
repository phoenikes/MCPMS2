#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Hilfsfunktionen für Tests der Upsert-API.
Enthält Funktionen zum Erstellen von Testdaten für verschiedene Tabellen.
"""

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
    """Generiert einen zufälligen String."""
    return ''.join(random.choice(string.ascii_letters) for _ in range(length))

def generate_random_number(min_val=1000, max_val=9999):
    """Generiert eine zufällige Zahl."""
    return random.randint(min_val, max_val)

def get_date_string(days_offset=0):
    """Generiert ein Datum im Format DD.MM.YYYY mit optionalem Offset in Tagen."""
    date = datetime.datetime.now() + datetime.timedelta(days=days_offset)
    return date.strftime("%d.%m.%Y")

def get_date_iso(days_offset=0):
    """Generiert ein Datum im ISO-Format YYYY-MM-DD mit optionalem Offset in Tagen."""
    date = datetime.datetime.now() + datetime.timedelta(days=days_offset)
    return date.strftime("%Y-%m-%d")

def create_test_person(person_nummer, database="SuPDatabase"):
    """
    Erstellt einen Testdatensatz in der Personendaten-Tabelle.
    Diese Funktion wird benötigt, da Sitze einen Fremdschlüssel auf Personendaten.Nummer hat.
    """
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
        sql = f"""
        INSERT INTO Personendaten (Nummer, PersonenName, Personenvorname, PersonenGebDatum, gender)
        VALUES ({person_nummer}, 'Testperson {person_nummer}', 'Test', '{get_date_iso(-10000)}', 1)
        """
        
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
    """
    Löscht alle Testdaten, die von den Tests erstellt wurden.
    """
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
