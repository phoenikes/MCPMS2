# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview
MS SQL Server API - A Flask-based REST API server for Microsoft SQL Server database operations with comprehensive schema analysis, dynamic database switching, and MCP (Model Context Protocol) compatible endpoints. Runs on port 7007.

## Common Development Commands

### Running the Server
```bash
# Start the API server
python app.py

# The server runs on http://localhost:7007
```

### Testing
```bash
# Run all API tests with HTML report generation
python Test/run_tests.py

# Run individual API tests
python Test/apitest.py

# Test database connection
python Test/db_connection_test.py

# Test specific functionality
python Test/test_schema_api.py
python Test/test_database_selection.py
python Test/test_buchung_api.py
python Test/test_untersuchung_api.py
```

### Building Executable
```bash
# Build standalone EXE with PyInstaller
build_exe.bat

# Or using PowerShell
powershell -ExecutionPolicy Bypass -File build_and_deploy.ps1

# The executable will be in dist/apimsdata/
```

## High-Level Architecture

### Core Components

**Main Application Structure:**
- `app.py` - Flask application entry point, registers blueprints, handles request lifecycle
- `config.py` - Environment configuration and connection string management
- `logging_config.py` - Centralized logging configuration with multiple log files

**Service Layer (`services/`):**
- `database_service.py` - Core database operations using SQLAlchemy 2.0, handles connection pooling and session management
- `database_schema_service.py` - Schema analysis and metadata extraction
- `buchung_service.py` - Business logic for Buchung (booking) operations
- `untersuchung_service.py` - Medical examination data processing
- `kostenstellen_analyse_service.py` - Cost center analysis logic
- `upsert_service.py` - Insert/Update operations with validation

**API Routes (`routes/`):**
- `api_tools.py` - Standard database operations (execute_sql, list_tables, describe_table)
- `schema_api.py` - Database schema analysis endpoints
- `buchung_api.py` - Booking-related API endpoints
- `untersuchung_api.py` - Medical examination API endpoints
- `kostenstellen_analyse_api.py` - Cost center analysis endpoints
- `health.py` - Health check endpoints
- `tools.py` - MCP-format compatible endpoints

### Key Architectural Patterns

**Database Connection Management:**
- Uses SQLAlchemy 2.0 with connection pooling
- Supports both Windows Authentication and SQL Server Authentication
- Dynamic database switching per request or persistent session change
- Connection details configured via environment variables

**Request Flow:**
1. Request arrives at Flask route handler
2. `before_request` creates database session and assigns request ID
3. Route handler delegates to appropriate service
4. Service performs database operations via DatabaseService
5. `after_request` logs access details and closes session
6. Response formatted as JSON (standard or MCP format)

**Error Handling:**
- Comprehensive logging to separate files (access.log, error.log, database.log)
- SQLAlchemy exceptions caught and logged with context
- Standardized error responses with appropriate HTTP status codes

**MCP Integration:**
- Dual endpoint structure: standard (`/api/*`) and MCP-format (`/tools/*`)
- MCP endpoints return results wrapped in `{"content": [{"text": "..."}]}` format
- Designed for integration with external AI/automation tools

## Database Configuration

**Environment Variables (.env):**
```
SQL_SERVER=SERVER_NAME
SQL_DATABASE=DEFAULT_DB
SQL_TRUSTED_CONNECTION=True
SQL_USERNAME=username (if not using Windows Auth)
SQL_PASSWORD=password (if not using Windows Auth)
FLASK_PORT=7007
FLASK_HOST=0.0.0.0
```

**Dynamic Database Selection:**
- Per-request: Include `"database": "db_name"` in request body
- Persistent: Use `/api/change_database` endpoint
- List available: `/api/list_databases`

## API Endpoint Categories

**Core Database Operations:**
- SQL execution with optional database parameter
- Table listing and description
- Database switching and listing

**Schema Analysis:**
- Complete database structure analysis
- Table relationships and foreign keys
- Column details with data types and constraints

**Business Domain APIs:**
- Buchung (Bookings) - Financial/accounting operations
- Untersuchung (Examinations) - Medical examination data
- Kostenstellen (Cost Centers) - Cost analysis and reporting

**Health & Monitoring:**
- Basic health check
- Database connectivity verification
- Comprehensive health status with details

## Testing Strategy

The project includes comprehensive test coverage:
- API endpoint testing with result persistence
- Database connection verification
- Schema analysis validation
- Business logic testing for each service module
- Automated test runner with HTML report generation

Test results are saved to `Test/api_test_results.json` and can be viewed as HTML reports.