#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Test script to verify the DEM GPS Comparison plugin structure
Run this from the plugin directory to check for any issues
"""

import os
import sys
import importlib.util

def test_plugin_structure():
    """Test the plugin structure and imports."""
    print("Testing DEM GPS Comparison Plugin Structure...")
    print("=" * 50)
    
    # Check current directory
    current_dir = os.path.dirname(os.path.abspath(__file__))
    print(f"Plugin directory: {current_dir}")
    
    # Check required files
    required_files = [
        '__init__.py',
        'metadata.txt',
        'dem_gps_comparison.py',
        'dem_gps_comparison_dialog.py',
        'processing_thread.py',
        'section_processor.py',
        'resources.py',
        'icon.png',
        'dem_gps_comparison_dialog_base.ui'
    ]
    
    print("\nChecking required files:")
    missing_files = []
    for file in required_files:
        file_path = os.path.join(current_dir, file)
        if os.path.exists(file_path):
            print(f"  ✓ {file}")
        else:
            print(f"  ✗ {file} (MISSING)")
            missing_files.append(file)
    
    # Check optional files
    optional_files = [
        'resources.qrc',
        'README.md',
        'PLUGIN_STRUCTURE.md',
        'test_plugin.py'
    ]
    
    print("\nChecking optional files:")
    for file in optional_files:
        file_path = os.path.join(current_dir, file)
        if os.path.exists(file_path):
            print(f"  ✓ {file}")
        else:
            print(f"  - {file} (not present)")
    
    # Try to import modules
    print("\nTesting module imports:")
    modules_to_test = [
        ('__init__', 'classFactory'),
        ('dem_gps_comparison', 'DemGpsComparison'),
        ('dem_gps_comparison_dialog', 'DemGpsComparisonDialog'),
        ('processing_thread', 'ProcessingThread'),
        ('section_processor', 'SectionProcessor')
    ]
    
    failed_imports = []
    for module_name, class_name in modules_to_test:
        try:
            # Add current directory to path if not already there
            if current_dir not in sys.path:
                sys.path.insert(0, current_dir)
            
            # Import the module
            module = importlib.import_module(module_name)
            
            # Check if the expected class exists
            if hasattr(module, class_name):
                print(f"  ✓ {module_name}.{class_name}")
            else:
                print(f"  ✗ {module_name}.{class_name} (class not found)")
                failed_imports.append((module_name, class_name))
        except ImportError as e:
            print(f"  ✗ {module_name} (import failed: {str(e)})")
            failed_imports.append((module_name, str(e)))
    
    # Parse metadata.txt
    print("\nChecking metadata.txt:")
    metadata_path = os.path.join(current_dir, 'metadata.txt')
    if os.path.exists(metadata_path):
        try:
            import configparser
            config = configparser.ConfigParser()
            config.read(metadata_path)
            
            required_metadata = [
                ('general', 'name'),
                ('general', 'qgisMinimumVersion'),
                ('general', 'description'),
                ('general', 'version'),
                ('general', 'author'),
                ('general', 'email')
            ]
            
            for section, key in required_metadata:
                if config.has_option(section, key):
                    value = config.get(section, key)
                    print(f"  ✓ {section}/{key}: {value[:50]}...")
                else:
                    print(f"  ✗ {section}/{key} (MISSING)")
        except Exception as e:
            print(f"  ✗ Error parsing metadata.txt: {str(e)}")
    
    # Summary
    print("\n" + "=" * 50)
    print("SUMMARY:")
    if missing_files:
        print(f"Missing files: {', '.join(missing_files)}")
    else:
        print("All required files present.")
    
    if failed_imports:
        print(f"Failed imports: {len(failed_imports)}")
        for item in failed_imports:
            print(f"  - {item}")
    else:
        print("All imports successful.")
    
    # Return success status
    return len(missing_files) == 0 and len(failed_imports) == 0

if __name__ == "__main__":
    # Check if we're in the right directory
    if not os.path.exists('metadata.txt'):
        print("Error: This script should be run from the plugin directory.")
        print("Please navigate to the dem_gps_comparison directory and run again.")
        sys.exit(1)
    
    # Run the test
    success = test_plugin_structure()
    
    if success:
        print("\n✓ Plugin structure is valid!")
        sys.exit(0)
    else:
        print("\n✗ Plugin structure has issues that need to be fixed.")
        sys.exit(1)
