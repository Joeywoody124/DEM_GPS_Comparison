#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Package the DEM GPS Comparison plugin for distribution
Creates a ZIP file ready for QGIS installation
"""

import os
import zipfile
import shutil
from datetime import datetime

def create_plugin_package():
    """Create a distributable plugin package."""
    
    # Plugin name and files to include
    plugin_name = "dem_gps_comparison"
    
    # Files to include in the package
    required_files = [
        '__init__.py',
        'metadata.txt',
        'dem_gps_comparison.py',
        'dem_gps_comparison_dialog.py',
        'dem_gps_comparison_dialog_base.ui',
        'processing_thread.py',
        'section_processor.py',
        'resources.py',
        'resources.qrc',
        'icon.png',
        'icon.svg',
        'README.md',
        'PLUGIN_STRUCTURE.md',
        'INSTALLATION_FIX.md'
    ]
    
    # Create timestamp for package name
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    package_name = f"{plugin_name}_{timestamp}.zip"
    
    print(f"Creating plugin package: {package_name}")
    print("=" * 50)
    
    # Create the ZIP file
    with zipfile.ZipFile(package_name, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for file in required_files:
            if os.path.exists(file):
                # Add file to zip with proper path
                arcname = f"{plugin_name}/{file}"
                zipf.write(file, arcname)
                print(f"Added: {file}")
            else:
                print(f"Warning: {file} not found, skipping...")
    
    # Get package size
    size_mb = os.path.getsize(package_name) / (1024 * 1024)
    
    print("=" * 50)
    print(f"Package created successfully: {package_name}")
    print(f"Size: {size_mb:.2f} MB")
    print("\nInstallation instructions:")
    print("1. In QGIS: Plugins → Manage and Install Plugins")
    print("2. Go to 'Install from ZIP' tab")
    print(f"3. Browse and select: {os.path.abspath(package_name)}")
    print("4. Click 'Install Plugin'")
    print("5. Enable the plugin in the 'Installed' tab")
    
    return package_name

def create_development_package():
    """Create a package including development files."""
    
    plugin_name = "dem_gps_comparison"
    
    # All files including development files
    all_files = [
        '__init__.py',
        'metadata.txt',
        'dem_gps_comparison.py',
        'dem_gps_comparison_dialog.py',
        'dem_gps_comparison_dialog_base.ui',
        'processing_thread.py',
        'section_processor.py',
        'resources.py',
        'resources.qrc',
        'icon.png',
        'icon.svg',
        'README.md',
        'PLUGIN_STRUCTURE.md',
        'INSTALLATION_FIX.md',
        'test_plugin.py',
        'test_structure.py',
        'create_icon.py',
        'package_plugin.py'  # This file
    ]
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    package_name = f"{plugin_name}_dev_{timestamp}.zip"
    
    print(f"\nCreating development package: {package_name}")
    print("=" * 50)
    
    with zipfile.ZipFile(package_name, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for file in all_files:
            if os.path.exists(file):
                arcname = f"{plugin_name}/{file}"
                zipf.write(file, arcname)
                print(f"Added: {file}")
    
    size_mb = os.path.getsize(package_name) / (1024 * 1024)
    
    print("=" * 50)
    print(f"Development package created: {package_name}")
    print(f"Size: {size_mb:.2f} MB")
    
    return package_name

if __name__ == "__main__":
    # Check if we're in the right directory
    if not os.path.exists('metadata.txt'):
        print("Error: This script should be run from the plugin directory.")
        print("Please navigate to the dem_gps_comparison directory and run again.")
        exit(1)
    
    # Create both packages
    print("DEM GPS Comparison Plugin Packager")
    print("==================================\n")
    
    # Create standard package
    standard_package = create_plugin_package()
    
    # Ask if development package is needed
    response = input("\nCreate development package too? (y/n): ").lower()
    if response == 'y':
        dev_package = create_development_package()
    
    print("\nPackaging complete!")
