"""
API-Routen für die Untersuchungstabelle.
Bietet Endpunkte zum Suchen und Upserten von Untersuchungsdaten.
"""
import logging
from flask import Blueprint, request, jsonify, current_app
from services.untersuchung_service import UntersuchungService

# Blueprint für die Untersuchung-API erstellen
untersuchung_bp = Blueprint('Untersuchung', __name__)
logger = logging.getLogger(__name__)

@untersuchung_bp.route('/api/untersuchung', methods=['GET'])
def get_untersuchung():
    """
    Sucht nach Untersuchungen basierend auf den angegebenen Filtern.
    
    Query-Parameter:
        UntersuchungID: Die ID der Untersuchung
        Datum: Das Datum der Untersuchung im Format TT.MM.JJJJ
        HerzkatheterID: Die ID des Herzkatheters
        PatientID: Die ID des Patienten
        UntersucherAbrechnungID: Die ID des Untersuchers
        ZuweiserID: Die ID des Zuweisers
        UntersuchungartID: Die ID der Untersuchungsart
        Roentgen: Die ID der Röntgendaten
        Herzteam: Die ID des Herzteams
        DRGID: Die ID der DRG
        
    Returns:
        JSON-Response mit den gefundenen Untersuchungsdaten.
    """
    try:
        import traceback
        # Request-ID für Logging
        request_id = request.environ.get('HTTP_X_REQUEST_ID', 'keine-id')
        logger.info(f"[{request_id}] Neue Anfrage an GET /api/untersuchung")
        
        # Datenbank-Service aus dem Anwendungskontext holen
        logger.info(f"[{request_id}] Hole Datenbank-Service aus dem Anwendungskontext")
        db_service = current_app.config.get('db_service')
        if not db_service:
            error_msg = "Datenbank-Service nicht im Anwendungskontext gefunden"
            logger.error(f"[{request_id}] {error_msg}")
            return jsonify({
                'error': error_msg,
                'success': False
            }), 500
        
        # UntersuchungService initialisieren
        logger.info(f"[{request_id}] Initialisiere UntersuchungService")
        try:
            untersuchung_service = UntersuchungService(db_service)
            logger.info(f"[{request_id}] UntersuchungService erfolgreich initialisiert")
        except Exception as e:
            error_msg = f"Fehler bei der Initialisierung des UntersuchungService: {str(e)}"
            logger.error(f"[{request_id}] {error_msg}")
            logger.error(f"[{request_id}] Stacktrace: {traceback.format_exc()}")
            return jsonify({
                'error': error_msg,
                'details': traceback.format_exc(),
                'success': False
            }), 500
        
        # Filter aus Query-Parametern extrahieren
        filters = {}
        logger.info(f"[{request_id}] Query-Parameter: {request.args}")
        
        # Integer-Parameter
        int_params = ['UntersuchungID', 'HerzkatheterID', 'PatientID', 'UntersucherAbrechnungID', 
                      'ZuweiserID', 'UntersuchungartID', 'Roentgen', 'Herzteam', 'DRGID']
        
        for param in int_params:
            if request.args.get(param):
                try:
                    filters[param] = int(request.args.get(param))
                except ValueError:
                    logger.error(f"Ungültiger Wert für {param}: {request.args.get(param)}")
                    return jsonify({
                        'error': f'Ungültiger Wert für {param}. Muss eine Ganzzahl sein.'
                    }), 400
        
        # String-Parameter
        if request.args.get('Datum'):
            datum = request.args.get('Datum')
            logger.info(f"[{request_id}] Datum-Parameter erhalten: '{datum}'")
            filters['Datum'] = datum
            
        # Fallback für kleingeschriebenen Parameter 'datum'
        elif request.args.get('datum'):
            datum = request.args.get('datum')
            logger.info(f"[{request_id}] datum-Parameter (kleingeschrieben) erhalten: '{datum}'")
            filters['Datum'] = datum
        
        # Float-Parameter (für Materialpreis)
        if request.args.get('Materialpreis'):
            try:
                filters['Materialpreis'] = float(request.args.get('Materialpreis'))
            except ValueError:
                logger.error(f"Ungültiger Wert für Materialpreis: {request.args.get('Materialpreis')}")
                return jsonify({
                    'error': 'Ungültiger Wert für Materialpreis. Muss eine Zahl sein.'
                }), 400
        
        logger.info(f"Angewendete Filter: {filters}")
        
        # Untersuchungen suchen
        logger.info(f"[{request_id}] Suche Untersuchungen mit den angegebenen Filtern: {filters}")
        try:
            # Detaillierte Logging vor der Suche
            logger.info(f"[{request_id}] Verwende Datenbank: {untersuchung_service.db_name}")
            logger.info(f"[{request_id}] Tabelle: {untersuchung_service.table_name}")
            
            # Führe die Suche durch
            result = untersuchung_service.find_untersuchung(filters)
            
            # Überprüfe das Ergebnis genauer
            if result is None:
                logger.error(f"[{request_id}] Untersuchung-Service gab None zurück")
                return jsonify({
                    'success': False,
                    'error': 'Untersuchung-Service gab None zurück',
                    'count': 0,
                    'data': []
                }), 500
            
            logger.info(f"[{request_id}] Gefundene Untersuchungen: {len(result)}")
            logger.info(f"[{request_id}] Ergebnistyp: {type(result)}")
            
            # Wenn Ergebnis leer ist, trotzdem 200 OK zurückgeben, aber mit leerer Liste
            return jsonify({
                'success': True,
                'count': len(result),
                'data': result
            })
        except Exception as e:
            error_msg = f"Fehler beim Suchen von Untersuchungen: {str(e)}"
            logger.error(f"[{request_id}] {error_msg}")
            logger.error(f"[{request_id}] Stacktrace: {traceback.format_exc()}")
            return jsonify({
                'error': error_msg,
                'details': traceback.format_exc(),
                'success': False
            }), 500
    except Exception as e:
        import traceback
        request_id = request.environ.get('HTTP_X_REQUEST_ID', 'keine-id')
        error_msg = f"Unerwarteter Fehler beim Abrufen von Untersuchungen: {str(e)}"
        logger.error(f"[{request_id}] {error_msg}")
        logger.error(f"[{request_id}] Stacktrace: {traceback.format_exc()}")
        return jsonify({
            'error': error_msg,
            'details': traceback.format_exc(),
            'success': False
        }), 500

@untersuchung_bp.route('/api/untersuchung/upsert', methods=['POST'])
def upsert_untersuchung():
    """
    Erstellt oder aktualisiert eine Untersuchung.
    
    JSON-Body:
        Datum: Das Datum der Untersuchung im Format TT.MM.JJJJ (Pflichtfeld)
        PatientID: Die ID des Patienten (Pflichtfeld)
        HerzkatheterID: Die ID des Herzkatheters (Default: 1)
        UntersucherAbrechnungID: Die ID des Untersuchers (Default: 1)
        ZuweiserID: Die ID des Zuweisers (Default: 2)
        UntersuchungartID: Die ID der Untersuchungsart (Default: 1)
        Roentgen: Die ID der Röntgendaten (Default: 1)
        Herzteam: Die ID des Herzteams (Default: 1)
        Materialpreis: Der Materialpreis (Default: 0)
        DRGID: Die ID der DRG (Default: 1)
        
    Returns:
        JSON-Response mit den erstellten/aktualisierten Untersuchungsdaten.
    """
    try:
        import traceback
        # Request-ID für Logging
        request_id = request.environ.get('HTTP_X_REQUEST_ID', 'keine-id')
        logger.info(f"[{request_id}] Neue Anfrage an POST /api/untersuchung/upsert")
        
        # Datenbank-Service aus dem Anwendungskontext holen
        logger.info(f"[{request_id}] Hole Datenbank-Service aus dem Anwendungskontext")
        db_service = current_app.config.get('db_service')
        if not db_service:
            error_msg = "Datenbank-Service nicht im Anwendungskontext gefunden"
            logger.error(f"[{request_id}] {error_msg}")
            return jsonify({
                'error': error_msg,
                'success': False
            }), 500
        
        # UntersuchungService initialisieren
        logger.info(f"[{request_id}] Initialisiere UntersuchungService")
        try:
            untersuchung_service = UntersuchungService(db_service)
            logger.info(f"[{request_id}] UntersuchungService erfolgreich initialisiert")
        except Exception as e:
            error_msg = f"Fehler bei der Initialisierung des UntersuchungService: {str(e)}"
            logger.error(f"[{request_id}] {error_msg}")
            logger.error(f"[{request_id}] Stacktrace: {traceback.format_exc()}")
            return jsonify({
                'error': error_msg,
                'details': traceback.format_exc(),
                'success': False
            }), 500
        
        # Daten aus dem Request-Body extrahieren
        data = request.get_json()
        
        # Pflichtfelder prüfen
        if 'Datum' not in data:
            return jsonify({
                'error': 'Datum ist ein Pflichtfeld'
            }), 400
        
        if 'PatientID' not in data:
            return jsonify({
                'error': 'PatientID ist ein Pflichtfeld'
            }), 400
        
        # Integer-Felder konvertieren
        int_fields = ['HerzkatheterID', 'PatientID', 'UntersucherAbrechnungID', 'ZuweiserID', 
                      'UntersuchungartID', 'Roentgen', 'Herzteam', 'DRGID']
        
        for field in int_fields:
            if field in data and data[field] is not None:
                try:
                    data[field] = int(data[field])
                except ValueError:
                    return jsonify({
                        'error': f'Ungültiger Wert für {field}. Muss eine Ganzzahl sein.'
                    }), 400
        
        # Float-Felder konvertieren (für Materialpreis)
        if 'Materialpreis' in data and data['Materialpreis'] is not None:
            try:
                data['Materialpreis'] = float(data['Materialpreis'])
            except ValueError:
                logger.error(f"Ungültiger Wert für Materialpreis: {data['Materialpreis']}")
                return jsonify({
                    'error': 'Ungültiger Wert für Materialpreis. Muss eine Zahl sein.'
                }), 400
        
        logger.info(f"[{request_id}] Führe Upsert-Operation mit Daten durch: {data}")
        try:
            result, operation = untersuchung_service.upsert_untersuchung(data)
            logger.info(f"[{request_id}] Upsert erfolgreich durchgeführt. Operation: {operation}")
            
            return jsonify({
                'success': True,
                'operation': operation,
                'data': result
            })
        except Exception as e:
            error_msg = f"Fehler beim Upserten einer Untersuchung: {str(e)}"
            logger.error(f"[{request_id}] {error_msg}")
            logger.error(f"[{request_id}] Stacktrace: {traceback.format_exc()}")
            return jsonify({
                'error': error_msg,
                'details': traceback.format_exc(),
                'success': False
            }), 500
    except Exception as e:
        import traceback
        request_id = request.environ.get('HTTP_X_REQUEST_ID', 'keine-id')
        error_msg = f"Unerwarteter Fehler beim Upserten einer Untersuchung: {str(e)}"
        logger.error(f"[{request_id}] {error_msg}")
        logger.error(f"[{request_id}] Stacktrace: {traceback.format_exc()}")
        return jsonify({
            'error': error_msg,
            'details': traceback.format_exc(),
            'success': False
        }), 500
