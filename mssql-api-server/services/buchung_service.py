"""
Buchung Service Modul

Dieses Modul enthält die Service-Klasse für die Verwaltung von Buchungen in der Datenbank.
Es bietet Funktionen zum Suchen, Erstellen und Aktualisieren von Buchungen mit automatischer
Generierung von Bemerkungen und Rechnungsnummern basierend auf Geschäftsregeln.
"""

import logging
from datetime import datetime, timedelta
from sqlalchemy.sql import text
from sqlalchemy.exc import SQLAlchemyError

class BuchungService:
    """
    Service-Klasse für die Verwaltung von Buchungen.
    
    Diese Klasse bietet Methoden zum Suchen, Erstellen und Aktualisieren von Buchungen
    mit automatischer Generierung von Bemerkungen und Rechnungsnummern basierend auf
    spezifischen Geschäftsregeln für verschiedene ArtRechnung-Codes.
    """
    
    def __init__(self, db_session):
        """
        Initialisiert den BuchungService mit einer Datenbankverbindung.
        
        Args:
            db_session: SQLAlchemy Datenbanksession
        """
        self.db_session = db_session
        self.logger = logging.getLogger(__name__)
    
    def find_buchungen(self, factorial_id=None, art_rechnung=None):
        """
        Sucht Buchungen basierend auf factorial_id und ArtRechnung.
        
        Args:
            factorial_id (int, optional): ID des factorial-Eintrags
            art_rechnung (int, optional): Art der Rechnung
            
        Returns:
            dict: Ergebnis der Suche mit Buchungen oder Fehlermeldung
        """
        try:
            # SQL-Abfrage vorbereiten
            query = "SELECT * FROM Buchungen WHERE 1=1"
            params = {}
            
            # Filter hinzufügen, wenn Parameter vorhanden sind
            if factorial_id is not None:
                query += " AND factorial_id = :factorial_id"
                params["factorial_id"] = factorial_id
            
            if art_rechnung is not None:
                query += " AND ArtRechnung = :art_rechnung"
                params["art_rechnung"] = art_rechnung
            
            # Abfrage ausführen
            result = self.db_session.execute(text(query), params)
            
            # Ergebnisse in Liste von Dictionaries umwandeln
            buchungen = []
            for row in result:
                buchung = dict(row._mapping)
                # Datum-Objekte in Strings umwandeln für JSON-Serialisierung
                if buchung.get("Datum_von"):
                    buchung["Datum_von"] = buchung["Datum_von"].strftime("%Y-%m-%d")
                if buchung.get("Datum_bis"):
                    buchung["Datum_bis"] = buchung["Datum_bis"].strftime("%Y-%m-%d")
                buchungen.append(buchung)
            
            return {"success": True, "buchungen": buchungen}
            
        except SQLAlchemyError as e:
            self.logger.error(f"Fehler beim Suchen von Buchungen: {str(e)}")
            return {"success": False, "error": f"Datenbankfehler: {str(e)}"}
    
    def generate_bemerkung(self, art_rechnung, datum_von):
        """
        Generiert automatisch eine Bemerkung basierend auf ArtRechnung und Datum
        
        Args:
            art_rechnung (int): Art der Rechnung (z.B. 9530, 9531, etc.)
            datum_von (datetime): Startdatum der Buchung
            
        Returns:
            str: Generierte Bemerkung oder None, wenn keine automatische Generierung möglich
        """
        # Monat und Jahr extrahieren
        monat = datum_von.month
        jahr = datum_von.year
        
        # Monatsnamen auf Deutsch
        monatsnamen = [
            "Januar", "Februar", "März", "April", "Mai", "Juni",
            "Juli", "August", "September", "Oktober", "November", "Dezember"
        ]
        monatsname = monatsnamen[monat - 1]  # -1 weil Listen bei 0 beginnen
        
        # Format bestimmen basierend auf ArtRechnung
        if art_rechnung == 9530:
            return f"Katheterinterventionsverguetung {monat}/{jahr}"
        elif art_rechnung == 9531:
            return f"Kathetermaterialmonatsabrechnung {monat}/{jahr}"
        elif art_rechnung in [9500, 9501, 9002]:
            return f"Monatsabrechnung {monat}/{jahr}"
        elif art_rechnung == 9101:
            return f"Verwaltung {monatsname}"
        elif art_rechnung == 9102:
            return f"LSI {monatsname}"
        elif art_rechnung == 1100:
            return f"Privatabrechnung {monat}/{jahr}"
        
        # Für andere ArtRechnung-Werte keine automatische Generierung
        return None
    
    def generate_rechnungsnummer(self, art_rechnung, factorial_id, datum_von):
        """
        Generiert automatisch eine Rechnungsnummer basierend auf ArtRechnung, factorial_id und Datum
        
        Args:
            art_rechnung (int): Art der Rechnung
            factorial_id (int): ID des factorial-Eintrags
            datum_von (datetime): Startdatum der Buchung
            
        Returns:
            str: Generierte Rechnungsnummer oder None, wenn keine automatische Generierung möglich
        """
        # Monat und Jahr extrahieren
        monat = datum_von.month
        jahr = datum_von.year
        
        # Für ArtRechnung 9101/9102: MM-JJJJ
        if art_rechnung in [9101, 9102]:
            monat_str = f"{monat:02d}"  # Mit führender Null
            return f"{monat_str}-{jahr}"
        
        # Für ArtRechnung 9500, 9501, 9530, 9531, 1100, 9002
        elif art_rechnung in [9500, 9501, 9530, 9531, 1100, 9002]:
            try:
                # Sitz über factorial_id finden
                query_sitz = text("""
                    SELECT TOP 1 Nummer FROM Sitze 
                    WHERE factorial_id = :factorial_id
                """)
                
                result_sitz = self.db_session.execute(query_sitz, {"factorial_id": factorial_id})
                sitz_row = result_sitz.fetchone()
                
                if not sitz_row:
                    return None  # Kein Sitz gefunden
                
                nummer = sitz_row[0]
                
                # Personendaten über Nummer finden
                query_person = text("""
                    SELECT PersonenName FROM Personendaten 
                    WHERE Nummer = :nummer
                """)
                
                result_person = self.db_session.execute(query_person, {"nummer": nummer})
                person_row = result_person.fetchone()
                
                if not person_row:
                    return None  # Keine Person gefunden
                
                personen_name = person_row[0]
                
                # Format je nach ArtRechnung
                if art_rechnung in [9530, 9531, 1100]:
                    # Bei 9530/9531/1100: {Nummer}-{PersonenName}-{M}-{JJJJ}-{ArtRechnung}
                    return f"{nummer}-{personen_name}-{monat}-{jahr}-{art_rechnung}"
                else:
                    # Bei 9500/9501/9002: {Nummer}-{PersonenName kleingeschrieben}-{M}-{JJJJ}
                    return f"{nummer}-{personen_name.lower()}-{monat}-{jahr}"
                
            except Exception as e:
                self.logger.error(f"Fehler bei der Generierung der Rechnungsnummer: {str(e)}")
                return None
        
        # Für andere ArtRechnung-Werte keine automatische Generierung
        return None
    
    def upsert_buchung(self, data):
        """
        Erstellt oder aktualisiert eine Buchung
        
        Args:
            data (dict): Buchungsdaten
            
        Returns:
            dict: Ergebnis der Operation
        """
        # Pflichtfelder prüfen
        required_fields = ["factorial_id", "ArtRechnung", "Betrag"]
        missing_fields = [field for field in required_fields if field not in data]
        
        if missing_fields:
            return {
                "success": False, 
                "error": f"Pflichtfelder fehlen: {', '.join(missing_fields)}"
            }
        
        # Datum_von und Datum_bis aus Datumvon und Datumbis konvertieren oder setzen
        # Wenn nicht vorhanden, setzen wir sie auf den ersten und letzten Tag des aktuellen Monats
        if "Datumvon" in data:
            try:
                data["Datum_von"] = datetime.strptime(data["Datumvon"], "%Y-%m-%d").date()
            except ValueError:
                return {"success": False, "error": f"Ungültiges Datumsformat für Datumvon: {data['Datumvon']}"}
        else:
            # Erster Tag des aktuellen Monats
            today = datetime.now()
            data["Datum_von"] = datetime(today.year, today.month, 1).date()
            data["Datumvon"] = data["Datum_von"].strftime("%Y-%m-%d")
        
        if "Datumbis" in data:
            try:
                data["Datum_bis"] = datetime.strptime(data["Datumbis"], "%Y-%m-%d").date()
            except ValueError:
                return {"success": False, "error": f"Ungültiges Datumsformat für Datumbis: {data['Datumbis']}"}
        else:
            # Letzter Tag des Monats von Datum_von
            next_month = data["Datum_von"].replace(day=28) + timedelta(days=4)
            data["Datum_bis"] = (next_month - timedelta(days=next_month.day)).date()
            data["Datumbis"] = data["Datum_bis"].strftime("%Y-%m-%d")
        
        # Saldo setzen, falls nicht vorhanden
        if "Saldo" not in data:
            # Basierend auf den Beispielen: 9500, 9530 und 1100 haben 'P', 9002 hat '0', andere haben 'M'
            if data["ArtRechnung"] in [9500, 9530, 1100]:
                data["Saldo"] = "P"
            elif data["ArtRechnung"] == 9002:
                data["Saldo"] = "0"
            else:
                data["Saldo"] = "M"
        
        # Automatische Bemerkung generieren für bestimmte ArtRechnung-Werte
        if data["ArtRechnung"] in [9530, 9531, 9500, 9501, 9101, 9102, 1100, 9002]:
            bemerkung = self.generate_bemerkung(data["ArtRechnung"], data["Datum_von"])
            data["Bemerkung"] = bemerkung
        
        # Automatische Rechnungsnummer generieren für bestimmte ArtRechnung-Werte
        if data["ArtRechnung"] in [9500, 9501, 9530, 9531, 9101, 9102, 1100, 9002]:
            rechnungsnummer = self.generate_rechnungsnummer(
                data["ArtRechnung"], 
                data["factorial_id"], 
                data["Datum_von"]
            )
            if rechnungsnummer:
                data["Rechnungsnummer"] = rechnungsnummer
        
        try:
            # Prüfen, ob die Buchung bereits existiert
            exists = False
            rows = None
            
            if "ID" in data:
                # Wenn ID vorhanden, prüfen ob Buchung existiert
                query_check = text("""
                    SELECT ID FROM Buchungen WHERE ID = :id
                """)
                result_check = self.db_session.execute(query_check, {"id": data["ID"]})
                rows = result_check.fetchall()
                exists = len(rows) > 0
            
            if exists:
                # Buchung aktualisieren
                update_fields = []
                update_params = {"id": data["ID"]}
                
                # Alle Felder außer ID für das Update vorbereiten
                for key, value in data.items():
                    if key != "ID":
                        update_fields.append(f"{key} = :{key}")
                        update_params[key] = value
                
                # Update-Query erstellen und ausführen
                query_update = text(f"""
                    UPDATE Buchungen 
                    SET {', '.join(update_fields)}
                    WHERE ID = :id
                """)
                
                self.db_session.execute(query_update, update_params)
                self.db_session.commit()
                
                return {
                    "success": True, 
                    "message": f"Buchung mit ID {data['ID']} aktualisiert",
                    "buchung": data
                }
            else:
                # Neue Buchung erstellen
                insert_fields = []
                insert_values = []
                insert_params = {}
                
                # Alle Felder für das Insert vorbereiten
                for key, value in data.items():
                    if key not in ["Datumvon", "Datumbis"]:  # Diese Felder überspringen, da wir Datum_von und Datum_bis verwenden
                        insert_fields.append(key)
                        insert_values.append(f":{key}")
                        insert_params[key] = value
                
                # Insert-Query erstellen und ausführen
                # Wir teilen die Abfrage in zwei Teile auf: INSERT und dann SELECT SCOPE_IDENTITY()
                query_insert = text(f"""
                    INSERT INTO Buchungen ({', '.join(insert_fields)})
                    VALUES ({', '.join(insert_values)})
                """)
                
                self.db_session.execute(query_insert, insert_params)
                
                # Nach dem INSERT die ID mit einer separaten Abfrage abrufen
                query_id = text("SELECT SCOPE_IDENTITY() AS ID")
                result_id = self.db_session.execute(query_id)
                new_id = result_id.scalar()
                
                self.db_session.commit()
                
                # ID zur Rückgabe hinzufügen
                data["ID"] = new_id
                
                return {
                    "success": True, 
                    "message": f"Neue Buchung mit ID {new_id} erstellt",
                    "buchung": data
                }
                
        except SQLAlchemyError as e:
            self.db_session.rollback()
            self.logger.error(f"Fehler beim Upsert der Buchung: {str(e)}")
            return {"success": False, "error": f"Datenbankfehler: {str(e)}"}
