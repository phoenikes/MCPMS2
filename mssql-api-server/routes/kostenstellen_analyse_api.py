"""
KostenstellenAnalyse API Modul

Dieses Modul enthält die API-Routen für die Verwaltung von KostenstellenAnalyse-Daten.
Es bietet Endpunkte zum Suchen, Erstellen und Aktualisieren von KostenstellenAnalyse-Einträgen.

Endpunkte:
- GET /api/kostenstellen_analyse: Sucht KostenstellenAnalyse-Einträge basierend auf KostenstelleNr, Abrechnungsmonat und Abrechnungsjahr
- POST /api/kostenstellen_analyse/upsert: Erstellt oder aktualisiert einen KostenstellenAnalyse-Eintrag
"""

from flask import Blueprint, request, jsonify
from services.kostenstellen_analyse_service import KostenstellenAnalyseService
import logging

# Blueprint für die KostenstellenAnalyse-API erstellen
# Wir verwenden einen eindeutigen Namen und keinen url_prefix
kostenstellen_analyse_api = Blueprint('kostenstellen_analyse_api', __name__)
logger = logging.getLogger(__name__)

@kostenstellen_analyse_api.route('/api/kostenstellen_analyse', methods=['GET'])
def find_kostenstellen_analyse():
    """
    Sucht KostenstellenAnalyse-Einträge basierend auf KostenstelleNr, Abrechnungsmonat und Abrechnungsjahr.
    
    Query-Parameter:
        kostenstelle (optional): Nummer der Kostenstelle
        monat (optional): Monat
        jahr (optional): Jahr
        
    Returns:
        JSON-Response mit gefundenen KostenstellenAnalyse-Einträgen oder Fehlermeldung
    """
    try:
        # Query-Parameter extrahieren
        kostenstelle = request.args.get('kostenstelle')
        monat = request.args.get('monat')
        jahr = request.args.get('jahr')
        
        # Parameter konvertieren, wenn vorhanden
        if kostenstelle:
            try:
                kostenstelle = int(kostenstelle)
            except ValueError:
                return jsonify({
                    "success": False, 
                    "error": f"Ungültiger Wert für kostenstelle: {kostenstelle}"
                }), 400
        
        if monat:
            try:
                monat = int(monat)
            except ValueError:
                return jsonify({
                    "success": False, 
                    "error": f"Ungültiger Wert für monat: {monat}"
                }), 400
        
        if jahr:
            try:
                jahr = int(jahr)
            except ValueError:
                return jsonify({
                    "success": False, 
                    "error": f"Ungültiger Wert für jahr: {jahr}"
                }), 400
        
        # Datenbankverbindung aus dem Flask-Kontext holen
        db_session = request.environ.get('db_session')
        
        # KostenstellenAnalyseService initialisieren und KostenstellenAnalyse-Einträge suchen
        kostenstellen_service = KostenstellenAnalyseService(db_session)
        result = kostenstellen_service.find_kostenstellen_analyse(
            kostenstelle, 
            monat, 
            jahr
        )
        
        # Ergebnis zurückgeben
        if result["success"]:
            return jsonify(result), 200
        else:
            return jsonify(result), 500
            
    except Exception as e:
        logger.error(f"Fehler beim Suchen von KostenstellenAnalyse-Einträgen: {str(e)}")
        return jsonify({
            "success": False, 
            "error": f"Serverfehler: {str(e)}"
        }), 500

@kostenstellen_analyse_api.route('/api/kostenstellen_analyse/upsert', methods=['POST'])
def upsert_kostenstellen_analyse():
    """
    Erstellt oder aktualisiert einen KostenstellenAnalyse-Eintrag.
    
    JSON-Body:
        Kostenstelle (erforderlich): Nummer der Kostenstelle
        Monat (erforderlich): Monat
        Jahr (erforderlich): Jahr
        ID (optional): ID des KostenstellenAnalyse-Eintrags (wenn vorhanden, wird aktualisiert)
        [weitere Felder]: Alle weiteren Felder der KostenstellenAnalyse-Tabelle können angegeben werden
        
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
        
        # KostenstellenAnalyseService initialisieren und KostenstellenAnalyse-Eintrag erstellen/aktualisieren
        kostenstellen_service = KostenstellenAnalyseService(db_session)
        result = kostenstellen_service.upsert_kostenstellen_analyse(data)
        
        # Ergebnis zurückgeben
        if result["success"]:
            return jsonify(result), 200
        else:
            return jsonify(result), 400
            
    except Exception as e:
        logger.error(f"Fehler beim Erstellen/Aktualisieren des KostenstellenAnalyse-Eintrags: {str(e)}")
        return jsonify({
            "success": False, 
            "error": f"Serverfehler: {str(e)}"
        }), 500
