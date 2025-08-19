# -*- mode: python ; coding: utf-8 -*-

"""
PyInstaller Spec-Datei für MSSQL API Server
Diese Datei konfiguriert, wie PyInstaller die ausführbare Datei erstellt.
"""

import sys
from pathlib import Path

# Basispfad des Projekts
base_path = Path('.')

# Definiere den Block für die Analyse
block_cipher = None

a = Analysis(
    ['app.py'],  # Hauptskript der Anwendung
    pathex=[str(base_path)],
    binaries=[],
    datas=[
        # Füge hier alle zusätzlichen Dateien hinzu, die in die EXE eingebunden werden sollen
        ('config.py', '.'),
        ('logging_config.py', '.'),
        ('requirements.txt', '.'),
        ('README.md', '.'),
        ('.env', '.'),
        ('routes', 'routes'),
        ('services', 'services'),
        ('docs', 'docs'),
    ],
    hiddenimports=[
        'pyodbc',
        'sqlalchemy.dialects.mssql',
        'flask_cors',
        'logging',
        'routes.api_tools',
        'routes.health',
        'routes.schema_api',
        'routes.tools',
        'services.database_service',
        'services.database_schema_service',
        'services.upsert_service',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

# Erstelle das PYZ-Archiv
pyz = PYZ(
    a.pure, 
    a.zipped_data,
    cipher=block_cipher
)

# Erstelle die ausführbare Datei
exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='apimsdata',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=True,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='docs/api_icon.ico',  # Optional: Pfad zu einem Icon für die EXE
)

# Erstelle das Verzeichnis mit allen benötigten Dateien
coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='apimsdata',
)
