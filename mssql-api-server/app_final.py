"""
Hauptanwendung für den MS SQL Server API Server
"""
import os
import time
import uuid
import logging
from flask import Flask, jsonify, request, g
from flask_cors import CORS
from dotenv import load_dotenv
from routes.api_tools import api_bp
from routes.health import health_bp
from routes.tools import tools_bp
from routes.schema_api import schema_bp
from routes.buchung_api import buchung_api
from config import FLASK_HOST, FLASK_PORT, FLASK_DEBUG, DATABASE_NAME, SERVER_NAME, SQL_TRUSTED_CONNECTION, SQL_USERNAME, SQL_PASSWORD
from logging_config import setup_logging, log_api_access
from services.database_service import DatabaseService

# Umgebungsvariablen laden
load_dotenv()

# Logging-System initialisieren
loggers = setup_logging()
logger = logging.getLogger(__name__)

def create_app():
    """Flask-App erstellen und konfigurieren"""
    app = Flask(__name__)
    
    # Konfiguration hinzufügen
    app.config['DEFAULT_DATABASE'] = DATABASE_NAME
    
    # CORS aktivieren (für alle Domains)
    CORS(app, resources={
        r"/api/*": {"origins": "*"},
        r"/health/*": {"origins": "*"},
        r"/tools/*": {"origins": "*"},
        r"/api/schema/*": {"origins": "*"},
        r"/api/buchungen/*": {"origins": "*"}
    })
    
    # Request-Handler für Logging und Datenbankverbindung
    @app.before_request
    def before_request():
        # Eindeutige Request-ID generieren
        g.request_id = str(uuid.uuid4())
        
        # Startzeit der Anfrage speichern
        g.start_time = time.time()
        
        # Request-ID in den Thread-Kontext für Logging setzen
        logger.info(f"Neue Anfrage: {request.method} {request.path}", 
                   extra={'request_id': g.request_id})
        
        # Datenbankverbindung für die Anfrage erstellen
        try:
            # Datenbankservice initialisieren
            db_service = DatabaseService(
                server=SERVER_NAME,
                database=DATABASE_NAME,
                trusted_connection=SQL_TRUSTED_CONNECTION,
                username=SQL_USERNAME,
                password=SQL_PASSWORD
            )
            
            # Session erstellen und in der Anfrage-Umgebung speichern
            session = db_service.create_session()
            request.environ['db_session'] = session
            
            logger.debug(f"Datenbankverbindung für Anfrage {g.request_id} erstellt")
        except Exception as e:
            logger.error(f"Fehler beim Erstellen der Datenbankverbindung: {str(e)}")
            # Fehler nicht werfen, damit die Anfrage fortgesetzt werden kann
            # Die API-Endpunkte müssen selbst prüfen, ob eine Datenbankverbindung vorhanden ist
    
    @app.after_request
    def after_request(response):
        # Dauer der Anfrage berechnen
        if hasattr(g, 'start_time'):
            duration_ms = (time.time() - g.start_time) * 1000
            
            # Response-Größe ermitteln, falls vorhanden
            response_size = None
            if response.data:
                response_size = len(response.data)
            
            # Zugriff protokollieren
            log_api_access(
                method=request.method,
                path=request.path,
                status_code=response.status_code,
                duration_ms=duration_ms,
                response_size=response_size,
                request_id=getattr(g, 'request_id', 'unknown')
            )
        
        # Datenbankverbindung schließen, falls vorhanden
        if 'db_session' in request.environ:
            try:
                db_session = request.environ['db_session']
                db_session.close()
                logger.debug(f"Datenbanksession für Anfrage {g.request_id} geschlossen")
            except Exception as e:
                logger.error(f"Fehler beim Schließen der Datenbanksession: {str(e)}")
                # Fehler nicht werfen, damit die Antwort zurückgegeben werden kann
        
        return response
    
    # Root-Endpunkt für API-Übersicht
    @app.route('/')
    def index():
        """API-Übersicht"""
        return jsonify({
            "name": "MS SQL Server API",
            "version": "1.0.0",
            "description": "REST-API für MS SQL Server-Operationen",
            "endpoints": {
                "root": "/",
                "health": "/health",
                "database_health": "/health/database",
                "api_tools": "/api/tools",
                "execute_sql": "/api/execute_sql",
                "list_tables": "/api/list_tables",
                "describe_table": "/api/describe_table",
                "list_databases": "/api/list_databases",
                "buchungen": "/api/buchungen",
                "buchungen_upsert": "/api/buchungen/upsert"
            }
        })
    
    # Erweiterte Fehlerbehandlung
    @app.errorhandler(404)
    def not_found(error):
        # Detaillierte Informationen zum Fehler protokollieren
        error_logger = logging.getLogger('error')
        error_logger.warning(
            f"404 Nicht gefunden: {request.method} {request.path}", 
            exc_info=True
        )
        
        return jsonify({
            "error": "Endpunkt nicht gefunden",
            "status_code": 404,
            "path": request.path,
            "method": request.method
        }), 404
    
    @app.errorhandler(500)
    def server_error(error):
        # Detaillierte Informationen zum Fehler protokollieren
        error_logger = logging.getLogger('error')
        error_logger.error(
            f"500 Serverfehler: {str(error)}", 
            exc_info=True
        )
        
        # Zusätzliche Kontextinformationen sammeln
        context = {
            "path": request.path,
            "method": request.method,
            "headers": dict(request.headers),
            "remote_addr": request.remote_addr
        }
        
        # Versuche, Anfrageparameter zu protokollieren (ohne sensible Daten)
        try:
            if request.is_json:
                # Sensible Daten maskieren
                json_data = request.get_json()
                if isinstance(json_data, dict):
                    masked_data = {}
                    for k, v in json_data.items():
                        if k.lower() in ['password', 'pwd', 'secret', 'key']:
                            masked_data[k] = '******'
                        else:
                            masked_data[k] = v
                    context['json_data'] = masked_data
        except Exception as e:
            context['json_parse_error'] = str(e)
        
        logger.error(f"Schwerwiegender Serverfehler: {str(error)}", extra={'context': context})
        
        return jsonify({
            "error": "Interner Serverfehler",
            "status_code": 500,
            "request_id": getattr(g, 'request_id', 'unknown')
        }), 500
    
    # Allgemeine Ausnahmebehandlung
    @app.errorhandler(Exception)
    def handle_exception(error):
        error_logger = logging.getLogger('error')
        error_logger.error(f"Unbehandelte Ausnahme: {str(error)}", exc_info=True)
        
        return jsonify({
            "error": "Unerwarteter Fehler",
            "status_code": 500,
            "type": error.__class__.__name__,
            "message": str(error)
        }), 500
    
    # Blueprints registrieren mit eindeutigen Namen
    # Wichtig: Wir müssen eindeutige Namen für die Blueprints verwenden, um Konflikte zu vermeiden
    app.register_blueprint(api_bp, name='api_tools_bp')
    app.register_blueprint(health_bp, name='health_bp')
    app.register_blueprint(tools_bp, name='tools_bp')
    app.register_blueprint(schema_bp, name='schema_bp')
    app.register_blueprint(buchung_api, name='buchung_api_bp')
    
    # Log der registrierten Blueprints
    logger.info("Folgende Blueprints wurden registriert:")
    logger.info(f"  - API-Tools mit Routen: {[rule.rule for rule in app.url_map.iter_rules() if rule.endpoint.startswith('api_tools_bp')]}")
    logger.info(f"  - Health mit Routen: {[rule.rule for rule in app.url_map.iter_rules() if rule.endpoint.startswith('health_bp')]}")
    logger.info(f"  - Tools mit Routen: {[rule.rule for rule in app.url_map.iter_rules() if rule.endpoint.startswith('tools_bp')]}")
    logger.info(f"  - Schema mit Routen: {[rule.rule for rule in app.url_map.iter_rules() if rule.endpoint.startswith('schema_bp')]}")
    logger.info(f"  - Buchung mit Routen: {[rule.rule for rule in app.url_map.iter_rules() if rule.endpoint.startswith('buchung_api_bp')]}")
    
    return app

if __name__ == '__main__':
    app = create_app()
    logger.info(f"Server startet auf {FLASK_HOST}:{FLASK_PORT}")
    logger.info(f"Debug-Modus: {FLASK_DEBUG}")
    
    app.run(
        host=FLASK_HOST,
        port=FLASK_PORT,
        debug=FLASK_DEBUG,
        threaded=True
    )
