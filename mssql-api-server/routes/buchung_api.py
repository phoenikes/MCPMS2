"""
Buchung API Modul

Dieses Modul enthält die API-Routen für die Verwaltung von Buchungen.
Es bietet Endpunkte zum Suchen, Erstellen und Aktualisieren von Buchungen.

Endpunkte:
- GET /api/buchungen: Sucht Buchungen basierend auf factorial_id und ArtRechnung
- POST /api/buchungen/upsert: Erstellt oder aktualisiert eine Buchung
"""

from flask import Blueprint, request, jsonify
from services.buchung_service import BuchungService
import logging

# Blueprint für die Buchung-API erstellen
# Wir verwenden einen eindeutigen Namen und keinen url_prefix
buchung_api = Blueprint('buchung_api', __name__)
logger = logging.getLogger(__name__)

@buchung_api.route('/api/buchungen', methods=['GET'])
def find_buchungen():
    """
    Sucht Buchungen basierend auf factorial_id und ArtRechnung.
    
    Query-Parameter:
        factorial_id (optional): ID des factorial-Eintrags
        art_rechnung (optional): Art der Rechnung
        
    Returns:
        JSON-Response mit gefundenen Buchungen oder Fehlermeldung
    """
    try:
        # Query-Parameter extrahieren
        factorial_id = request.args.get('factorial_id')
        art_rechnung = request.args.get('art_rechnung')
        
        # Parameter konvertieren, wenn vorhanden
        if factorial_id:
            try:
                factorial_id = int(factorial_id)
            except ValueError:
                return jsonify({
                    "success": False, 
                    "error": f"Ungültiger Wert für factorial_id: {factorial_id}"
                }), 400
        
        if art_rechnung:
            try:
                art_rechnung = int(art_rechnung)
            except ValueError:
                return jsonify({
                    "success": False, 
                    "error": f"Ungültiger Wert für art_rechnung: {art_rechnung}"
                }), 400
        
        # Datenbankverbindung aus dem Flask-Kontext holen
        db_session = request.environ.get('db_session')
        
        # BuchungService initialisieren und Buchungen suchen
        buchung_service = BuchungService(db_session)
        result = buchung_service.find_buchungen(factorial_id, art_rechnung)
        
        # Ergebnis zurückgeben
        if result["success"]:
            return jsonify(result), 200
        else:
            return jsonify(result), 500
            
    except Exception as e:
        logger.error(f"Fehler beim Suchen von Buchungen: {str(e)}")
        return jsonify({
            "success": False, 
            "error": f"Serverfehler: {str(e)}"
        }), 500

@buchung_api.route('/api/buchungen/upsert', methods=['POST'])
def upsert_buchung():
    """
    Erstellt oder aktualisiert eine Buchung.
    
    JSON-Body:
        factorial_id (erforderlich): ID des factorial-Eintrags
        ArtRechnung (erforderlich): Art der Rechnung
        Betrag (erforderlich): Betrag der Buchung
        ID (optional): ID der Buchung (wenn vorhanden, wird aktualisiert)
        Datumvon (optional): Startdatum im Format YYYY-MM-DD
        Datumbis (optional): Enddatum im Format YYYY-MM-DD
        Saldo (optional): Saldo-Wert (wird automatisch gesetzt, wenn nicht angegeben)
        Bemerkung (optional): Bemerkung (wird automatisch generiert, wenn nicht angegeben)
        Rechnungsnummer (optional): Rechnungsnummer (wird automatisch generiert, wenn nicht angegeben)
        
    Returns:
        JSON-Response mit Ergebnis der Operation
    """
    try:
        # JSON-Daten aus dem Request-Body extrahieren
        data = request.json
        
        if not data:
            return jsonify({
                "success": False, 
                "error": "Keine Daten im Request-Body"
            }), 400
        
        # Datenbankverbindung aus dem Flask-Kontext holen
        db_session = request.environ.get('db_session')
        
        # BuchungService initialisieren und Buchung erstellen/aktualisieren
        buchung_service = BuchungService(db_session)
        result = buchung_service.upsert_buchung(data)
        
        # Ergebnis zurückgeben
        if result["success"]:
            return jsonify(result), 200
        else:
            return jsonify(result), 400
            
    except Exception as e:
        logger.error(f"Fehler beim Erstellen/Aktualisieren der Buchung: {str(e)}")
        return jsonify({
            "success": False, 
            "error": f"Serverfehler: {str(e)}"
        }), 500
