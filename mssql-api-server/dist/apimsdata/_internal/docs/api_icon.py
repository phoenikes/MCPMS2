#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Erstellt ein einfaches Icon für die MSSQL API Server EXE
"""

import os
from PIL import Image, ImageDraw, ImageFont

def create_api_icon():
    """
    Erstellt ein einfaches Icon für die API
    """
    # Erstelle ein 256x256 Bild mit transparentem Hintergrund
    img = Image.new('RGBA', (256, 256), color=(0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    # Zeichne einen blauen Kreis als Hintergrund
    draw.ellipse((20, 20, 236, 236), fill=(0, 120, 212, 255))
    
    # Zeichne einen weißen Rand
    draw.ellipse((20, 20, 236, 236), outline=(255, 255, 255, 255), width=5)
    
    # Füge Text hinzu
    try:
        # Versuche, eine Schriftart zu laden
        font = ImageFont.truetype("arial.ttf", 80)
    except IOError:
        # Fallback auf die Standardschriftart
        font = ImageFont.load_default()
    
    # Zeichne "API" in weiß
    draw.text((75, 85), "API", fill=(255, 255, 255, 255), font=font)
    
    # Speichere das Icon als ICO-Datei
    img.save("docs/api_icon.ico", format="ICO")
    
    print("Icon erfolgreich erstellt: docs/api_icon.ico")

if __name__ == "__main__":
    create_api_icon()
