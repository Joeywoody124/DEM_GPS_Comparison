# QGIS Plugin Installation Fix Guide

## Error Resolution for DEM GPS Comparison Plugin

### The Error You Encountered
```
FileNotFoundError: [Errno 2] No such file or directory: 'C:\\Users/Joey Woody/AppData/Roaming/QGIS/QGIS3\\profiles\\default/python/plugins\\dem_gps_comparison\\dem_gps_comparison_dialog_base.ui'
```

This error indicates that an older version of the plugin (or a different version) is installed that expects a UI file that doesn't exist in the current version.

### Solution Steps

#### 1. Remove Old Plugin Installation
First, completely remove any existing installation:

1. Close QGIS
2. Navigate to your QGIS plugins directory:
   ```
   C:\Users\Joey Woody\AppData\Roaming\QGIS\QGIS3\profiles\default\python\plugins\
   ```
3. Delete the entire `dem_gps_comparison` folder if it exists
4. Also check and remove from:
   - Plugin Manager's installed plugins list
   - Any references in QGIS settings

#### 2. Clean Installation
1. Copy the entire folder from:
   ```
   E:\CLAUDE_Workspace\Claude\Report_Files\Codebase\DEM_To_GPS_Comp_Plugin\Current_Script_Copy\dem_gps_comparison
   ```
   
2. Paste it into:
   ```
   C:\Users\Joey Woody\AppData\Roaming\QGIS\QGIS3\profiles\default\python\plugins\
   ```

3. Ensure all these files are present in the plugin directory:
   - `__init__.py`
   - `dem_gps_comparison.py`
   - `dem_gps_comparison_dialog.py`
   - `dem_gps_comparison_dialog_base.ui` (created to prevent the error)
   - `processing_thread.py`
   - `section_processor.py`
   - `resources.py`
   - `resources.qrc`
   - `metadata.txt`
   - `icon.png` or `icon.svg`
   - `README.md`

#### 3. Restart QGIS and Enable Plugin
1. Start QGIS 3.40.4
2. Go to: Plugins → Manage and Install Plugins
3. Go to the "Installed" tab
4. Find "DEM GPS Comparison" and check the box to enable it
5. The plugin icon should appear in the toolbar

### Alternative: Using the QGIS Python Console
If the plugin still has issues, you can reload it from the Python Console:

```python
# First, try to unload the old version
import qgis.utils
if 'dem_gps_comparison' in qgis.utils.plugins:
    qgis.utils.unloadPlugin('dem_gps_comparison')

# Then reload
qgis.utils.loadPlugin('dem_gps_comparison')
qgis.utils.startPlugin('dem_gps_comparison')
```

### Verify Installation
Run this in the QGIS Python Console to verify:
```python
# Check if plugin is loaded
print('dem_gps_comparison' in qgis.utils.plugins)

# Get plugin instance
plugin = qgis.utils.plugins.get('dem_gps_comparison')
if plugin:
    print(f"Plugin loaded from: {plugin.plugin_dir}")
```

### If Issues Persist

1. **Check Python Dependencies**:
   ```python
   # In QGIS Python Console
   import pandas
   import matplotlib
   import numpy
   print("All dependencies available")
   ```

2. **Enable Debug Output**:
   - Set environment variable `QGIS_DEBUG=1`
   - Check QGIS message log for detailed error messages

3. **Manual Testing**:
   Use the included `test_structure.py` script:
   ```
   cd E:\CLAUDE_Workspace\Claude\Report_Files\Codebase\DEM_To_GPS_Comp_Plugin\Current_Script_Copy\dem_gps_comparison
   python test_structure.py
   ```

### Working with the Source Code

The plugin is now set up to work from your development directory. The main components are:

1. **Main Plugin File** (`dem_gps_comparison.py`): Handles QGIS integration
2. **Dialog** (`dem_gps_comparison_dialog.py`): User interface (programmatically created)
3. **Processing** (`section_processor.py`): Core analysis logic
4. **Threading** (`processing_thread.py`): Background processing

### Notes on the UI File
The current version creates the UI programmatically in `dem_gps_comparison_dialog.py`. The `dem_gps_comparison_dialog_base.ui` file was added as a placeholder to prevent import errors from older code that expected it.

### Contact for Support
If you continue to experience issues:
1. Check the QGIS message log (View → Panels → Log Messages)
2. Look for Python errors in the Python Console
3. Verify all files are copied correctly
4. Ensure you're using QGIS 3.40.4 as specified
