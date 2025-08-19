"""
Health-Check-Endpunkte
"""
import logging
from flask import Blueprint, jsonify
from services.database_service import db_service
from logging_config import log_database_error

logger = logging.getLogger('health')

health_bp = Blueprint('health', __name__)

@health_bp.route('/health', methods=['GET'])
def health_check():
    """Allgemeiner Health-Check"""
    return jsonify({
        "status": "healthy",
        "service": "MS SQL Server API"
    })

@health_bp.route('/health/database', methods=['GET'])
def database_health():
    """Datenbank-spezifischer Health-Check"""
    try:
        logger.info("Führe Datenbank-Health-Check aus...")
        result = db_service.test_connection()
        
        if result.get("status") == "connected":
            logger.info(f"Datenbank-Health-Check erfolgreich: {result}")
            return jsonify({
                "status": "healthy",
                "database": result
            })
        else:
            error_msg = result.get("error", "Unbekannter Fehler")
            logger.warning(f"Datenbank-Health-Check fehlgeschlagen: {error_msg}")
            log_database_error(error_msg, operation="Health-Check")
            
            return jsonify({
                "status": "unhealthy",
                "database": result
            }), 503
            
    except Exception as e:
        logger.error(f"Datenbank-Health-Check-Exception: {str(e)}")
        log_database_error(e, operation="Health-Check")
        
        return jsonify({
            "status": "unhealthy",
            "error": str(e)
        }), 503
