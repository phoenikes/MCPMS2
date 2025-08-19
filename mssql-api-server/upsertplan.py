"""
Upsert-Funktion Entwicklungsplan

Dieser Plan beschreibt die schrittweise Entwicklung und Verbesserung der Upsert-Funktion
für die MSSQL-API. Die Funktion soll prüfen, ob ein Datensatz existiert, und dann
entsprechend ein Update oder Insert durchführen.

Anforderungen:
1. Prüfen, ob ein Datensatz bereits in der Datenbank existiert
2. Wenn ja, dann Update durchführen
3. Wenn nein, dann Insert durchführen
4. Bei Insert: Prüfen, ob alle Pflichtfelder vorhanden sind
5. Fehlerbehandlung und Rückmeldung über fehlende oder falsche Felder

Schritte:
"""

# =====================================================================
# 1. Analyse der Datenbankstruktur
# =====================================================================
"""
Schritt 1: Analyse der Datenbankstruktur
- Identifizieren von Tabellen, Feldern und deren Eigenschaften
- Ermitteln von Pflichtfeldern (NOT NULL) für jede Tabelle
- Ermitteln von Primärschlüsseln und Identity-Spalten
- Ermitteln von Datentypen für Validierung
"""

# =====================================================================
# 2. Verbesserung der check_upsert_data-Funktion
# =====================================================================
"""
Schritt 2: Verbesserung der check_upsert_data-Funktion
- Korrekte Parameterübergabe für SQL-Abfragen
- Verbesserte Fehlerbehandlung
- Rückgabe detaillierter Informationen über den gefundenen Datensatz
"""

# =====================================================================
# 3. Implementierung der Pflichtfeld-Validierung
# =====================================================================
"""
Schritt 3: Implementierung der Pflichtfeld-Validierung
- Abfrage der Tabellendefinition aus der Datenbank
- Identifizierung von NOT NULL-Feldern ohne Defaultwerte
- Prüfung, ob alle Pflichtfelder in den übergebenen Daten vorhanden sind
- Rückgabe einer Liste fehlender Pflichtfelder
"""

# =====================================================================
# 4. Implementierung der Datentyp-Validierung
# =====================================================================
"""
Schritt 4: Implementierung der Datentyp-Validierung
- Abfrage der Datentypen für alle Felder aus der Datenbank
- Validierung der übergebenen Werte gegen die erwarteten Datentypen
- Konvertierung von Werten in passende Datentypen, wenn möglich
- Rückgabe einer Liste von Feldern mit ungültigen Werten
"""

# =====================================================================
# 5. Verbesserung der upsert_data-Funktion
# =====================================================================
"""
Schritt 5: Verbesserung der upsert_data-Funktion
- Integration der Pflichtfeld- und Datentyp-Validierung
- Verbesserte Fehlerbehandlung
- Korrekte Rückgabe der Anzahl betroffener Zeilen
- Detaillierte Rückmeldungen über Erfolg oder Fehler
"""

# =====================================================================
# 6. Erstellung von umfassenden Tests
# =====================================================================
"""
Schritt 6: Erstellung von umfassenden Tests
- Test für erfolgreiche Updates
- Test für erfolgreiche Inserts
- Test für fehlende Pflichtfelder
- Test für ungültige Datentypen
- Test für Sonderfälle (NULL-Werte, leere Strings, etc.)
"""

# =====================================================================
# 7. Dokumentation und Beispiele
# =====================================================================
"""
Schritt 7: Dokumentation und Beispiele
- Aktualisierung der Dokumentation in module_upsert.py
- Erstellung von Beispielaufrufen für verschiedene Szenarien
- Dokumentation der Fehlerbehandlung und möglicher Fehlermeldungen
"""

# =====================================================================
# 8. Integration in bestehende Anwendungen
# =====================================================================
"""
Schritt 8: Integration in bestehende Anwendungen
- Beispiele für die Integration in bestehende Anwendungen
- Best Practices für die Verwendung der Upsert-Funktion
"""

# =====================================================================
# Testdaten für die Entwicklung
# =====================================================================
"""
Testdaten für die Entwicklung:

1. Tabelle: Sitze
   - Existierender Datensatz: ID=100
   - Pflichtfelder: ID, Sitzname, Nummer
   - Testdaten für Update: {"Anteil": 3}
   - Testdaten für Insert: {"Sitzname": "Test Sitz", "Nummer": 9999}

2. Tabelle: Personendaten
   - Existierender Datensatz: ID=1476, PersonenName="Karlein", Personenvorname="Jürgen"
   - Pflichtfelder: ID, PersonenName, Personenvorname
   - Testdaten für Update: {"factorial_id": 9999999}
   - Testdaten für Insert: {"PersonenName": "Mustermann", "Personenvorname": "Max"}
"""
