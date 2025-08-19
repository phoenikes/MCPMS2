#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Build-Skript für die Erstellung der MSSQL API Server EXE
Dieses Skript automatisiert den Prozess der EXE-Erstellung.
"""

import os
import subprocess
import shutil
import sys
import time
from pathlib import Path

def main():
    """
    Hauptfunktion für den Build-Prozess
    """
    print("=== MSSQL API Server EXE Build-Skript ===")
    print(f"Startzeit: {time.strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Prüfe, ob wir uns im richtigen Verzeichnis befinden
    if not os.path.exists("app.py"):
        print("FEHLER: Dieses Skript muss im Hauptverzeichnis des Projekts ausgeführt werden!")
        sys.exit(1)
    
    # Prüfe, ob PyInstaller installiert ist
    try:
        subprocess.run(["pyinstaller", "--version"], check=True, capture_output=True)
        print("PyInstaller ist installiert.")
    except (subprocess.SubprocessError, FileNotFoundError):
        print("FEHLER: PyInstaller ist nicht installiert. Bitte installieren Sie es mit 'pip install pyinstaller'.")
        sys.exit(1)
    
    # Prüfe, ob Pillow installiert ist (für die Icon-Erstellung)
    try:
        import PIL
        print("Pillow ist installiert.")
    except ImportError:
        print("FEHLER: Pillow ist nicht installiert. Bitte installieren Sie es mit 'pip install pillow'.")
        sys.exit(1)
    
    # Erstelle Icon
    print("\n1. Erstelle Icon...")
    try:
        subprocess.run(["python", "docs/api_icon.py"], check=True)
        print("[OK] Icon erfolgreich erstellt.")
    except subprocess.SubprocessError:
        print("WARNUNG: Fehler bei der Icon-Erstellung. Der Build wird fortgesetzt.")
    
    # Erstelle EXE
    print("\n2. Erstelle EXE mit PyInstaller...")
    try:
        # -y Flag hinzugefügt, um das Ausgabeverzeichnis automatisch zu leeren
        subprocess.run(["pyinstaller", "apimsdata.spec", "-y"], check=True)
        print("[OK] EXE erfolgreich erstellt.")
    except subprocess.SubprocessError as e:
        print(f"FEHLER: PyInstaller fehlgeschlagen: {e}")
        sys.exit(1)
    
    # Kopiere .env-Datei, falls sie nicht automatisch kopiert wurde
    dist_path = Path("dist/apimsdata")
    if not os.path.exists(dist_path / ".env") and os.path.exists(".env"):
        print("\n3. Kopiere .env-Datei in das Ausgabeverzeichnis...")
        shutil.copy(".env", dist_path / ".env")
        print("[OK] .env-Datei kopiert.")
    
    # Erstelle Zip-Datei für einfache Verteilung
    print("\n4. Erstelle Zip-Archiv für die Verteilung...")
    output_zip = "apimsdata.zip"
    if os.path.exists(output_zip):
        os.remove(output_zip)
    
    shutil.make_archive("apimsdata", "zip", "dist", "apimsdata")
    print(f"[OK] Zip-Archiv erstellt: {output_zip}")
    
    print("\n=== Build abgeschlossen ===")
    print(f"Die EXE befindet sich im Verzeichnis: {os.path.abspath(dist_path)}")
    print(f"Zip-Archiv für die Verteilung: {os.path.abspath(output_zip)}")
    print(f"Endzeit: {time.strftime('%Y-%m-%d %H:%M:%S')}")

if __name__ == "__main__":
    main()
