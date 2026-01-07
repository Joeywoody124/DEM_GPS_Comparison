# -*- coding: utf-8 -*-
"""
Test script for DEM GPS Comparison Plugin
Run this in the QGIS Python Console to test the plugin functionality
"""

from qgis.core import QgsProject, QgsVectorLayer, QgsRasterLayer
import qgis.utils

# Check if plugin is loaded
plugin_name = 'dem_gps_comparison'
if plugin_name in qgis.utils.plugins:
    print(f"✓ Plugin '{plugin_name}' is loaded")
    plugin = qgis.utils.plugins[plugin_name]
    
    # Test opening the dialog
    try:
        plugin.run()
        print("✓ Plugin dialog opened successfully")
    except Exception as e:
        print(f"✗ Error opening plugin dialog: {str(e)}")
else:
    print(f"✗ Plugin '{plugin_name}' is not loaded")
    print("Available plugins:", list(qgis.utils.plugins.keys()))

# Create test data if needed
def create_test_data():
    """Create sample layers for testing"""
    
    # Create a sample GPS track layer
    gps_layer = QgsVectorLayer(
        "LineString?crs=EPSG:4326&field=station:double&field=elevation:double",
        "Test GPS Track",
        "memory"
    )
    
    if gps_layer.isValid():
        print("✓ Created test GPS layer")
        QgsProject.instance().addMapLayer(gps_layer)
    else:
        print("✗ Failed to create test GPS layer")
    
    # Note: For full testing, you would need to:
    # 1. Add actual GPS track features with elevation and station data
    # 2. Load a real DEM raster file
    # 3. Create or generate section lines
    
    return gps_layer

# Uncomment to create test data
# test_layer = create_test_data()

print("\nPlugin test complete!")
print("To fully test the plugin:")
print("1. Load a GPS track layer with elevation and station fields")
print("2. Load a DEM raster layer")
print("3. Open the plugin dialog from the toolbar or menu")
print("4. Configure parameters and run processing")
