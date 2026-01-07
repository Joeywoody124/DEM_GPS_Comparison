#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Create a simple icon.png file for the DEM GPS Comparison plugin
This creates a 24x24 pixel icon with a simple design
"""

try:
    from PIL import Image, ImageDraw
    
    # Create a new 24x24 image with transparent background
    img = Image.new('RGBA', (24, 24), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    # Draw a simple mountain/elevation profile icon
    # Mountain shape
    draw.polygon([(4, 20), (12, 8), (20, 20)], fill=(100, 100, 100, 255))
    
    # GPS point markers
    draw.ellipse((10, 6, 14, 10), fill=(255, 0, 0, 255))
    draw.ellipse((6, 14, 10, 18), fill=(255, 0, 0, 255))
    draw.ellipse((14, 14, 18, 18), fill=(255, 0, 0, 255))
    
    # Save the icon
    img.save('icon.png', 'PNG')
    print("Icon created successfully!")
    
except ImportError:
    print("PIL/Pillow not installed. Creating icon manually:")
    print("1. Create a 24x24 pixel PNG image")
    print("2. Design should represent DEM/GPS comparison")
    print("3. Save as 'icon.png' in the plugin directory")
    
    # Create a simple SVG alternative
    svg_content = '''<?xml version="1.0" encoding="UTF-8"?>
<svg width="24" height="24" xmlns="http://www.w3.org/2000/svg">
  <!-- Mountain shape -->
  <polygon points="4,20 12,8 20,20" fill="#646464" />
  <!-- GPS points -->
  <circle cx="12" cy="8" r="2" fill="#ff0000" />
  <circle cx="8" cy="16" r="2" fill="#ff0000" />
  <circle cx="16" cy="16" r="2" fill="#ff0000" />
</svg>'''
    
    with open('icon.svg', 'w') as f:
        f.write(svg_content)
    print("Created icon.svg as alternative")
