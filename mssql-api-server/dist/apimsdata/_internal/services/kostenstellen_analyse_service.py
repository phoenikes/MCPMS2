"""
KostenstellenAnalyse Service Modul

Dieses Modul enthält die Service-Klasse für die Verwaltung von KostenstellenAnalyse-Daten.
Es bietet Methoden zum Suchen, Erstellen und Aktualisieren von KostenstellenAnalyse-Einträgen.
"""

import logging
from typing import Dict, List, Any, Optional, Union
from sqlalchemy import text
from datetime import datetime

class KostenstellenAnalyseService:
    """
    Service-Klasse für die Verwaltung von KostenstellenAnalyse-Daten.
    
    Diese Klasse bietet Methoden zum Suchen, Erstellen und Aktualisieren von KostenstellenAnalyse-Einträgen
    in der Datenbank.
    """
    
    def __init__(self, db_session):
        """
        Initialisiert den KostenstellenAnalyseService mit einer Datenbankverbindung.
        
        Args:
            db_session: SQLAlchemy Datenbank-Session
        """
        self.db_session = db_session
        self.logger = logging.getLogger(__name__)
    
    def find_kostenstellen_analyse(self, kostenstelle: Optional[int] = None, 
                                  monat: Optional[int] = None,
                                  jahr: Optional[int] = None) -> Dict[str, Any]:
        """
        Sucht KostenstellenAnalyse-Einträge basierend auf den angegebenen Parametern.
        
        Args:
            kostenstelle: Nummer der Kostenstelle (optional)
            monat: Monat (optional)
            jahr: Jahr (optional)
            
        Returns:
            Dict mit Erfolgsindikator und gefundenen KostenstellenAnalyse-Einträgen oder Fehlermeldung
        """
        try:
            # SQL-Abfrage vorbereiten
            query = "SELECT * FROM KostenstellenAnalyse WHERE 1=1"
            params = {}
            
            # Filter hinzufügen, wenn Parameter angegeben sind
            if kostenstelle:
                query += " AND Kostenstelle = :kostenstelle"
                params["kostenstelle"] = kostenstelle
                
            if monat:
                query += " AND Monat = :monat"
                params["monat"] = monat
                
            if jahr:
                query += " AND Jahr = :jahr"
                params["jahr"] = jahr
            
            # Abfrage ausführen
            self.logger.info(f"Suche KostenstellenAnalyse mit Parametern: {params}")
            result = self.db_session.execute(text(query), params)
            
            # Ergebnisse in Liste umwandeln
            rows = []
            for row in result:
                row_dict = dict(row._mapping)
                rows.append(row_dict)
            
            return {
                "success": True,
                "data": rows,
                "count": len(rows)
            }
            
        except Exception as e:
            self.logger.error(f"Fehler beim Suchen von KostenstellenAnalyse: {str(e)}")
            return {
                "success": False,
                "error": f"Datenbankfehler: {str(e)}"
            }
    
    def upsert_kostenstellen_analyse(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Erstellt oder aktualisiert einen KostenstellenAnalyse-Eintrag.
        
        Args:
            data: Dictionary mit den KostenstellenAnalyse-Daten
            
        Returns:
            Dict mit Erfolgsindikator und erstelltem/aktualisiertem KostenstellenAnalyse-Eintrag oder Fehlermeldung
        """
        try:
            # Pflichtfelder prüfen
            required_fields = ["Kostenstelle", "Monat", "Jahr"]
            for field in required_fields:
                if field not in data or data[field] is None:
                    return {
                        "success": False,
                        "error": f"Pflichtfeld '{field}' fehlt oder ist null"
                    }
            
            # Prüfen, ob der Eintrag bereits existiert
            id_value = data.get("ID")
            exists = False
            
            if id_value:
                # Nach ID suchen
                check_query = "SELECT COUNT(*) as count FROM KostenstellenAnalyse WHERE ID = :id"
                result = self.db_session.execute(text(check_query), {"id": id_value})
                count = result.scalar()
                exists = count > 0
            else:
                # Nach Kombination aus Kostenstelle, Monat und Jahr suchen
                check_query = """
                    SELECT ID FROM KostenstellenAnalyse 
                    WHERE Kostenstelle = :kostenstelle 
                    AND Monat = :monat 
                    AND Jahr = :jahr
                """
                params = {
                    "kostenstelle": data["Kostenstelle"],
                    "monat": data["Monat"],
                    "jahr": data["Jahr"]
                }
                result = self.db_session.execute(text(check_query), params)
                row = result.fetchone()
                if row:
                    exists = True
                    id_value = row[0]
                    data["ID"] = id_value
            
            # Aktualisieren oder Einfügen basierend auf Existenz
            if exists:
                # UPDATE
                self.logger.info(f"Aktualisiere KostenstellenAnalyse mit ID: {id_value}")
                
                # SQL für UPDATE vorbereiten
                update_fields = []
                params = {"id": id_value}
                
                for key, value in data.items():
                    if key != "ID":
                        update_fields.append(f"{key} = :{key}")
                        params[key] = value
                
                update_query = f"""
                    UPDATE KostenstellenAnalyse 
                    SET {', '.join(update_fields)} 
                    WHERE ID = :id
                """
                
                # UPDATE ausführen
                self.db_session.execute(text(update_query), params)
                self.db_session.commit()
                
                # Aktualisierte Daten abrufen
                select_query = "SELECT * FROM KostenstellenAnalyse WHERE ID = :id"
                result = self.db_session.execute(text(select_query), {"id": id_value})
                updated_data = dict(result.fetchone()._mapping)
                
                return {
                    "success": True,
                    "message": "KostenstellenAnalyse erfolgreich aktualisiert",
                    "data": updated_data,
                    "operation": "update"
                }
            else:
                # INSERT
                self.logger.info("Erstelle neuen KostenstellenAnalyse-Eintrag")
                
                # SQL für INSERT vorbereiten
                columns = ", ".join(data.keys())
                placeholders = ", ".join([f":{key}" for key in data.keys()])
                insert_query = f"""
                    INSERT INTO KostenstellenAnalyse ({columns})
                    VALUES ({placeholders});
                """
                self.db_session.execute(text(insert_query), data)
                self.db_session.commit()
                
                # ID des neuen Eintrags abfragen
                id_query = """
                    SELECT TOP 1 ID FROM KostenstellenAnalyse 
                    WHERE Kostenstelle = :kostenstelle 
                    AND Monat = :monat 
                    AND Jahr = :jahr
                    ORDER BY ID DESC
                """
                id_params = {
                    "kostenstelle": data["Kostenstelle"],
                    "monat": data["Monat"],
                    "jahr": data["Jahr"]
                }
                result = self.db_session.execute(text(id_query), id_params)
                row = result.fetchone()
                new_id = row[0] if row else None
                
                # Eingefügte Daten abrufen
                select_query = "SELECT * FROM KostenstellenAnalyse WHERE ID = :id"
                result = self.db_session.execute(text(select_query), {"id": new_id})
                inserted_data = dict(result.fetchone()._mapping)
                
                return {
                    "success": True,
                    "message": "KostenstellenAnalyse erfolgreich erstellt",
                    "data": inserted_data,
                    "operation": "insert"
                }
                
        except Exception as e:
            self.logger.error(f"Fehler beim Erstellen/Aktualisieren von KostenstellenAnalyse: {str(e)}")
            self.db_session.rollback()
            return {
                "success": False,
                "error": f"Datenbankfehler: {str(e)}"
            }
