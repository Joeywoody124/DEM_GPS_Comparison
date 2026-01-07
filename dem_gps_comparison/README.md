# DEM GPS Comparison Plugin for QGIS 3.40.4

## Overview
This QGIS plugin compares GPS track elevations with Digital Elevation Model (DEM) data along defined sections. It's designed for engineering and surveying applications where elevation accuracy assessment is critical.

## Features
- **GPS Track Processing**: Load and process GPS tracks with elevation and station data
- **DEM Comparison**: Compare GPS elevations with DEM raster values
- **Section Analysis**: Analyze data along user-defined or auto-generated sections
- **Statistical Analysis**: Calculate mean difference, standard deviation, RMSE, and percentiles
- **Visualization**: Generate elevation profile plots for each section
- **Multiple Export Formats**: Export results as CSV, Shapefile, or GeoPackage
- **Comprehensive Reports**: Generate HTML or Markdown reports with statistics and plots

## Installation

### Method 1: Manual Installation
1. Download or clone this repository
2. Copy the entire `dem_gps_comparison` folder to your QGIS plugins directory:
   - Windows: `C:\Users\[YourUsername]\AppData\Roaming\QGIS\QGIS3\profiles\default\python\plugins\`
   - Linux: `~/.local/share/QGIS/QGIS3/profiles/default/python/plugins/`
   - macOS: `~/Library/Application Support/QGIS/QGIS3/profiles/default/python/plugins/`
3. Restart QGIS or reload plugins
4. Enable the plugin in QGIS: Plugins → Manage and Install Plugins → Installed → Check "DEM GPS Comparison"

### Method 2: From ZIP File
1. Download the plugin as a ZIP file
2. In QGIS: Plugins → Manage and Install Plugins → Install from ZIP
3. Browse to the ZIP file and install
4. Enable the plugin

## Usage

### Quick Start
1. Load your GPS track layer (point geometry with elevation field)
2. Load your DEM raster layer
3. Click the DEM GPS Comparison icon in the toolbar or access via Plugins menu
4. Configure the analysis parameters in the dialog
5. Click "Run Processing" to start the analysis

### Input Requirements

#### GPS Track Layer
- **Geometry Type**: Point
- **Required Fields**:
  - Elevation field (numeric)
  - Station/chainage field (numeric)
- **Coordinate System**: Any projected CRS (will be transformed as needed)

#### DEM Layer
- **Type**: Raster (single band)
- **Format**: Any GDAL-supported format (GeoTIFF, ASCII Grid, etc.)
- **Coordinate System**: Any CRS (transformation handled automatically)

### Dialog Tabs

#### Input Data Tab
- Select GPS track layer and specify elevation/station fields
- Select DEM raster layer
- Choose section definition method:
  - Use existing line layer for sections
  - Auto-generate sections from GPS track with specified length

#### Parameters Tab
- **Buffer Distance**: Search radius around section lines for GPS points
- **Interpolation Method**: DEM sampling method (Bilinear, Nearest, Cubic)
- **Statistics Options**: Choose which statistics to calculate
- **Plot Settings**: Configure plot generation and format

#### Output Tab
- **Output Directory**: Where to save results
- **Report Options**: Report format and content
- **Export Options**: Choose export formats for results

### Output Files

The plugin creates organized output in the specified directory:

```
output_directory/
├── plots/              # Elevation profile plots
│   ├── section_1_profile.png
│   ├── section_2_profile.png
│   └── ...
├── data/               # Exported data
│   ├── section_summary.csv
│   ├── all_points_comparison.csv
│   └── section_results.shp (or .gpkg)
└── reports/            # Generated reports
    └── dem_gps_comparison_report.html
```

## Configuration

### Save/Load Configuration
- Save current settings to JSON file for reuse
- Load previously saved configurations
- Useful for standardizing analysis parameters across projects

### Example Configuration
```json
{
    "gps_layer": "GPS_Track",
    "gps_elev_field": "Elevation",
    "gps_station_field": "Station",
    "dem_layer": "DEM_Layer",
    "section_length": 100,
    "buffer_distance": 5.0,
    "statistics": {
        "mean": true,
        "std": true,
        "rmse": true,
        "percentiles": true
    }
}
```

## Troubleshooting

### Common Issues

1. **"No module named 'pandas'" Error**
   - Install pandas in QGIS Python environment
   - Windows: Open OSGeo4W Shell and run: `python -m pip install pandas matplotlib`

2. **Empty Results**
   - Check that GPS points fall within DEM extent
   - Verify elevation field contains valid numeric values
   - Ensure station field is properly populated

3. **Projection Issues**
   - Plugin handles CRS transformation automatically
   - For best results, use projected coordinate systems (not geographic)

4. **Large Datasets**
   - Processing may be slow for very large datasets
   - Consider splitting into smaller sections
   - Use "Cancel" button to stop processing if needed

## Technical Details

### Dependencies
All dependencies are included in standard QGIS installation:
- PyQt5
- qgis.core and qgis.gui
- numpy
- pandas
- matplotlib
- GDAL/OGR

### Processing Workflow
1. Load and validate input layers
2. Generate or load section definitions
3. For each section:
   - Buffer section line geometry
   - Find GPS points within buffer
   - Extract DEM values at GPS locations
   - Calculate elevation differences
   - Compute statistics
4. Generate outputs (plots, exports, reports)

### Performance Considerations
- Uses Qt threading to keep UI responsive
- Progress bar shows processing status
- Efficient spatial indexing for point-in-polygon operations
- Batch processing of DEM queries

## Development

### Plugin Structure
```
dem_gps_comparison/
├── __init__.py                  # Plugin entry point
├── dem_gps_comparison.py        # Main plugin class
├── dem_gps_comparison_dialog.py # UI dialog
├── processing_thread.py         # Background processing
├── section_processor.py         # Core processing logic
├── metadata.txt                 # Plugin metadata
└── resources.py                 # Qt resources
```

### Extending the Plugin
- Add new statistics in `section_processor.py`
- Customize plot appearance in `generate_plots()`
- Add new export formats in `generate_outputs()`

## License
This plugin is released under the GNU General Public License v2.0.

## Support
For issues, feature requests, or contributions:
- Create an issue on the project repository
- Contact the plugin author (see metadata.txt)

## Changelog

### Version 1.0.0 (2025-01-20)
- Initial release
- Core functionality for DEM/GPS comparison
- Multiple export formats
- Plot generation
- Report generation

## Credits
Developed for engineering and surveying applications requiring precise elevation validation.
