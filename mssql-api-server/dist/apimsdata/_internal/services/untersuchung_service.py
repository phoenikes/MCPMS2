"""
Untersuchung Service für die Interaktion mit der Untersuchung-Tabelle in der SQLHK-Datenbank.
Bietet Methoden zum Suchen und Upserten von Untersuchungsdaten.
"""
import logging
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime

class UntersuchungService:
    """
    Service-Klasse für die Verwaltung von Untersuchungsdaten.
    Bietet Methoden zum Suchen und Upserten (Update oder Insert) von Untersuchungsdaten.
    """

    def __init__(self, db_service):
        """
        Initialisiert den UntersuchungService mit einem Datenbank-Service.
        
        Args:
            db_service: Der Datenbank-Service für die Ausführung von SQL-Abfragen.
        """
        self.db_service = db_service
        self.logger = logging.getLogger(__name__)
        self.table_name = "Untersuchung"
        self.db_name = "SQLHK"
        self.standard_db_name = "SuPDatabase"
        self.logger.info(f"UntersuchungService initialisiert mit Datenbank {self.db_name}")

    def find_untersuchung(self, filters: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        """
        Sucht nach Untersuchungen basierend auf den angegebenen Filtern.
        
        Args:
            filters: Ein Dictionary mit Filterkriterien.
                Mögliche Schlüssel: UntersuchungID, Datum, HerzkatheterID, PatientID, 
                UntersucherAbrechnungID, ZuweiserID, UntersuchungartID, Roentgen, 
                Herzteam, Materialpreis, DRGID
                
        Returns:
            Eine Liste von Dictionaries mit den gefundenen Untersuchungsdaten.
        """
        try:
            # Sicherstellen, dass wir in der richtigen Datenbank sind
            self.logger.info(f"Wechsle zur Datenbank {self.db_name}")
            result = self.db_service.change_database(self.db_name)
            if not result.get('success', False):
                self.logger.error(f"Fehler beim Wechseln zur Datenbank {self.db_name}: {result.get('error')}")
                return []
            
            # SQL-Abfrage vorbereiten
            sql = f"SELECT * FROM {self.table_name}"
            params = []
            
            # Filter hinzufügen, wenn vorhanden
            if filters and len(filters) > 0:
                where_clauses = []
                for key, value in filters.items():
                    if value is not None:
                        where_clauses.append(f"{key} = ?")
                        params.append(value)
                
                if where_clauses:
                    sql += " WHERE " + " AND ".join(where_clauses)
            
            # Abfrage ausführen
            self.logger.info(f"Führe SQL-Abfrage aus: {sql} mit Parametern: {params}")
            result = self.db_service.execute_query(sql, params)
            
            # Konvertiere das Ergebnis in eine Liste von Dictionaries
            if result and 'columns' in result and 'rows' in result:
                self.logger.info(f"Konvertiere Ergebnis mit {len(result['rows'])} Zeilen in Liste von Dictionaries")
                columns = result['columns']
                rows = result['rows']
                converted_result = []
                
                for row in rows:
                    row_dict = {}
                    for i, col_name in enumerate(columns):
                        row_dict[col_name] = row[i] if i < len(row) else None
                    converted_result.append(row_dict)
                
                return converted_result
            
            self.logger.warning(f"Unerwartetes Ergebnisformat oder leeres Ergebnis: {result}")
            return []
        except Exception as e:
            self.logger.error(f"Fehler beim Suchen von Untersuchungen: {str(e)}")
            return []
        finally:
            # Zurück zur Standarddatenbank wechseln
            self.logger.info(f"Wechsle zurück zur Standarddatenbank {self.standard_db_name}")
            try:
                self.db_service.change_database(self.standard_db_name)
            except Exception as e:
                self.logger.error(f"Fehler beim Rückwechsel zur Standarddatenbank: {str(e)}")

    def check_untersuchung_exists(self, datum: str, herzkatheter_id: int, patient_id: int, 
                                 untersucher_abrechnung_id: int, untersuchungart_id: int) -> Optional[int]:
        """
        Prüft, ob eine Untersuchung mit der angegebenen Kombination aus Datum, HerzkatheterID, 
        PatientID, UntersucherAbrechnungID und UntersuchungartID bereits existiert.
        
        Args:
            datum: Das Datum der Untersuchung im Format TT.MM.JJJJ
            herzkatheter_id: Die ID des Herzkatheters
            patient_id: Die ID des Patienten
            untersucher_abrechnung_id: Die ID des Untersuchers
            untersuchungart_id: Die ID der Untersuchungsart
            
        Returns:
            Die UntersuchungID, wenn eine Untersuchung existiert, sonst None.
        """
        try:
            # Sicherstellen, dass wir in der richtigen Datenbank sind
            self.logger.info(f"Wechsle zur Datenbank {self.db_name} für check_untersuchung_exists")
            result = self.db_service.change_database(self.db_name)
            if not result.get('success', False):
                self.logger.error(f"Fehler beim Wechseln zur Datenbank {self.db_name}: {result.get('error')}")
                return None
            
            # SQL-Abfrage vorbereiten
            sql = f"""
                SELECT UntersuchungID 
                FROM {self.table_name} 
                WHERE Datum = ? 
                AND HerzkatheterID = ? 
                AND PatientID = ? 
                AND UntersucherAbrechnungID = ?
                AND UntersuchungartID = ?
            """
            params = [datum, herzkatheter_id, patient_id, untersucher_abrechnung_id, untersuchungart_id]
            
            # Abfrage ausführen
            self.logger.info(f"Prüfe Existenz: {sql} mit Parametern: {params}")
            result = self.db_service.execute_query(sql, params)
            
            # Konvertiere das Ergebnis in ein Dictionary
            self.logger.info(f"Ergebnis der Existenzprüfung: {result}")
            if result and 'columns' in result and 'rows' in result:
                columns = result['columns']
                rows = result['rows']
                
                if rows and len(rows) > 0:
                    row = rows[0]
                    row_dict = {}
                    for i, col_name in enumerate(columns):
                        row_dict[col_name] = row[i] if i < len(row) else None
                    
                    untersuchung_id = row_dict.get('UntersuchungID')
                    self.logger.info(f"Gefundene UntersuchungID: {untersuchung_id}")
                    return untersuchung_id
            
            self.logger.info("Keine existierende Untersuchung gefunden")
            return None
        except Exception as e:
            self.logger.error(f"Fehler beim Prüfen der Existenz einer Untersuchung: {str(e)}")
            raise
        finally:
            # Zurück zur Standarddatenbank wechseln
            self.logger.info(f"Wechsle zurück zur Standarddatenbank {self.standard_db_name}")
            try:
                self.db_service.change_database(self.standard_db_name)
            except Exception as e:
                self.logger.error(f"Fehler beim Rückwechsel zur Standarddatenbank: {str(e)}")

    def upsert_untersuchung(self, data: Dict[str, Any]) -> Tuple[Dict[str, Any], str]:
        """
        Erstellt oder aktualisiert eine Untersuchung.
        
        Args:
            data: Ein Dictionary mit den Untersuchungsdaten.
                Erforderliche Schlüssel: Datum, PatientID
                Optionale Schlüssel mit Defaultwerten:
                - HerzkatheterID (Default: 1)
                - UntersucherAbrechnungID (Default: 1)
                - ZuweiserID (Default: 2)
                - UntersuchungartID (Default: 1)
                - Roentgen (Default: 1)
                - Herzteam (Default: 1)
                - Materialpreis (Default: 0)
                - DRGID (Default: 1)
                
        Returns:
            Ein Tuple mit dem erstellten/aktualisierten Datensatz und der Operation ('insert' oder 'update').
        """
        try:
            # Sicherstellen, dass wir in der richtigen Datenbank sind
            self.logger.info(f"Wechsle zur Datenbank {self.db_name} für upsert_untersuchung")
            result = self.db_service.change_database(self.db_name)
            if not result.get('success', False):
                self.logger.error(f"Fehler beim Wechseln zur Datenbank {self.db_name}: {result.get('error')}")
                raise ValueError(f"Fehler beim Wechseln zur Datenbank {self.db_name}: {result.get('error')}")
            
            # Pflichtfelder prüfen
            if 'Datum' not in data:
                raise ValueError("Datum ist ein Pflichtfeld")
            if 'PatientID' not in data:
                raise ValueError("PatientID ist ein Pflichtfeld")
            
            # Defaultwerte setzen
            herzkatheter_id = data.get('HerzkatheterID', 1)
            untersucher_abrechnung_id = data.get('UntersucherAbrechnungID', 1)
            zuweiser_id = data.get('ZuweiserID', 2)
            untersuchungart_id = data.get('UntersuchungartID', 1)
            roentgen = data.get('Roentgen', 1)
            herzteam = data.get('Herzteam', 1)
            materialpreis = data.get('Materialpreis', 0)
            drgid = data.get('DRGID', 1)
            
            # Prüfen, ob die Untersuchung bereits existiert
            untersuchung_id = self.check_untersuchung_exists(
                data['Datum'], 
                herzkatheter_id, 
                data['PatientID'], 
                untersucher_abrechnung_id,
                untersuchungart_id
            )
            
            if untersuchung_id:
                # Update durchführen
                self.logger.info(f"Aktualisiere Untersuchung mit ID: {untersuchung_id}")
                
                # Update-Felder und -Parameter vorbereiten
                update_fields = []
                update_params = []
                
                # Alle Felder außer UntersuchungID für das Update berücksichtigen
                for key, value in data.items():
                    if key != 'UntersuchungID' and value is not None:
                        update_fields.append(f"{key} = ?")
                        update_params.append(value)
                
                # UntersuchungID für die WHERE-Klausel hinzufügen
                update_params.append(untersuchung_id)
                
                # SQL-Abfrage vorbereiten
                sql = f"UPDATE {self.table_name} SET {', '.join(update_fields)} WHERE UntersuchungID = ?"
                
                # Abfrage ausführen
                self.logger.info(f"Führe SQL aus: {sql} mit Parametern: {update_params}")
                self.db_service.execute_query(sql, update_params)
                
                # Aktualisierte Daten abrufen
                updated_data = self.find_untersuchung({'UntersuchungID': untersuchung_id})
                self.logger.info(f"Aktualisierte Daten abgerufen: {updated_data}")
                if updated_data and len(updated_data) > 0:
                    return updated_data[0], 'update'
                return {'UntersuchungID': untersuchung_id}, 'update'
            else:
                # Insert durchführen
                self.logger.info("Erstelle neue Untersuchung")
                
                # Insert-Felder und -Werte vorbereiten
                insert_fields = []
                insert_values = []
                insert_params = []
                
                # Alle Felder außer UntersuchungID für das Insert berücksichtigen
                for key, value in data.items():
                    if key != 'UntersuchungID' and value is not None:
                        insert_fields.append(key)
                        insert_values.append('?')
                        insert_params.append(value)
                
                # Defaultwerte für nicht angegebene Felder hinzufügen
                if 'HerzkatheterID' not in data:
                    insert_fields.append('HerzkatheterID')
                    insert_values.append('?')
                    insert_params.append(herzkatheter_id)
                
                if 'UntersucherAbrechnungID' not in data:
                    insert_fields.append('UntersucherAbrechnungID')
                    insert_values.append('?')
                    insert_params.append(untersucher_abrechnung_id)
                
                if 'ZuweiserID' not in data:
                    insert_fields.append('ZuweiserID')
                    insert_values.append('?')
                    insert_params.append(zuweiser_id)
                
                if 'UntersuchungartID' not in data:
                    insert_fields.append('UntersuchungartID')
                    insert_values.append('?')
                    insert_params.append(untersuchungart_id)
                
                if 'Roentgen' not in data:
                    insert_fields.append('Roentgen')
                    insert_values.append('?')
                    insert_params.append(roentgen)
                
                if 'Herzteam' not in data:
                    insert_fields.append('Herzteam')
                    insert_values.append('?')
                    insert_params.append(herzteam)
                
                if 'Materialpreis' not in data:
                    insert_fields.append('Materialpreis')
                    insert_values.append('?')
                    insert_params.append(materialpreis)
                
                if 'DRGID' not in data:
                    insert_fields.append('DRGID')
                    insert_values.append('?')
                    insert_params.append(drgid)
                
                # SQL-Abfrage vorbereiten
                sql = f"INSERT INTO {self.table_name} ({', '.join(insert_fields)}) VALUES ({', '.join(insert_values)})"
                
                # Abfrage ausführen
                self.logger.info(f"Führe SQL aus: {sql} mit Parametern: {insert_params}")
                self.db_service.execute_query(sql, insert_params)
                
                # ID des neu eingefügten Datensatzes abrufen
                # Da wir die Eindeutigkeit über 5 Felder definieren, können wir diese verwenden, um den neuen Eintrag zu finden
                inserted_id_query = f"""
                    SELECT UntersuchungID 
                    FROM {self.table_name} 
                    WHERE Datum = ? 
                    AND HerzkatheterID = ? 
                    AND PatientID = ? 
                    AND UntersucherAbrechnungID = ? 
                    AND UntersuchungartID = ?
                """
                inserted_id_params = [
                    data['Datum'], 
                    data.get('HerzkatheterID', herzkatheter_id), 
                    data['PatientID'], 
                    data.get('UntersucherAbrechnungID', untersucher_abrechnung_id),
                    data.get('UntersuchungartID', untersuchungart_id)
                ]
                
                inserted_id_result = self.db_service.execute_query(inserted_id_query, inserted_id_params)
                
                # Konvertiere das Ergebnis in ein Dictionary
                if inserted_id_result and 'columns' in inserted_id_result and 'rows' in inserted_id_result:
                    self.logger.info(f"Konvertiere Ergebnis mit {len(inserted_id_result['rows'])} Zeilen in Dictionary")
                    columns = inserted_id_result['columns']
                    rows = inserted_id_result['rows']
                    
                    if rows and len(rows) > 0:
                        row = rows[0]
                        new_id_dict = {}
                        for i, col_name in enumerate(columns):
                            new_id_dict[col_name] = row[i] if i < len(row) else None
                        
                        new_id = new_id_dict.get('UntersuchungID')
                        self.logger.info(f"Neue UntersuchungID: {new_id}")
                        
                        # Vollständige Daten des neuen Eintrags abrufen
                        new_data = self.find_untersuchung({'UntersuchungID': new_id})
                        if new_data and len(new_data) > 0:
                            return new_data[0], 'insert'
                        return {'UntersuchungID': new_id}, 'insert'
                
                self.logger.warning(f"Unerwartetes Ergebnisformat oder leeres Ergebnis: {inserted_id_result}")
                return {}, 'insert'
        except Exception as e:
            self.logger.error(f"Fehler beim Upserten einer Untersuchung: {str(e)}")
            raise
        finally:
            # Zurück zur Standarddatenbank wechseln
            self.logger.info(f"Wechsle zurück zur Standarddatenbank {self.standard_db_name}")
            try:
                self.db_service.change_database(self.standard_db_name)
            except Exception as e:
                self.logger.error(f"Fehler beim Rückwechsel zur Standarddatenbank: {str(e)}")
