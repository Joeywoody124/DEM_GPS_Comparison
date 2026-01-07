# -*- coding: utf-8 -*-
"""
Section Processor for DEM GPS Comparison
Handles the core processing logic for comparing GPS elevations with DEM data
"""

import os
import numpy as np
import pandas as pd
from datetime import datetime
from osgeo import gdal, ogr, osr
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.backends.backend_pdf import PdfPages

from qgis.core import (
    QgsProject, QgsVectorLayer, QgsFeature, QgsGeometry,
    QgsPointXY, QgsField, QgsFields, QgsWkbTypes,
    QgsVectorFileWriter, QgsCoordinateTransform,
    QgsCoordinateReferenceSystem, QgsRasterLayer,
    QgsRasterDataProvider, QgsRectangle
)
from qgis.PyQt.QtCore import QVariant


class SectionProcessor:
    """Main processor for DEM GPS comparison."""
    
    def __init__(self, config, progress_callback=None, log_callback=None):
        """Initialize the processor.
        
        Args:
            config: Configuration dictionary
            progress_callback: Function to call for progress updates
            log_callback: Function to call for logging
        """
        self.config = config
        self.progress_callback = progress_callback or (lambda x: None)
        self.log_callback = log_callback or (lambda x: print(x))
        
        # Processing variables
        self.gps_layer = None
        self.dem_layer = None
        self.sections_layer = None
        self.results = []
        self.cancelled = False
        
    def log(self, message):
        """Log a message."""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.log_callback(f"[{timestamp}] {message}")
        
    def update_progress(self, value):
        """Update progress."""
        self.progress_callback(int(value))
        
    def cancel(self):
        """Cancel processing."""
        self.cancelled = True
        
    def process(self):
        """Main processing method."""
        try:
            self.log("Starting DEM GPS comparison processing...")
            
            # Step 1: Load layers
            if not self.load_layers():
                return False
                
            if self.cancelled:
                return False
                
            # Step 2: Generate or load sections
            if not self.prepare_sections():
                return False
                
            if self.cancelled:
                return False
                
            # Step 3: Process each section
            if not self.process_sections():
                return False
                
            if self.cancelled:
                return False
                
            # Step 4: Generate outputs
            if not self.generate_outputs():
                return False
                
            self.log("Processing completed successfully!")
            return True
            
        except Exception as e:
            self.log(f"Error during processing: {str(e)}")
            return False
            
    def load_layers(self):
        """Load required layers from project."""
        self.log("Loading layers...")
        self.update_progress(5)
        
        # Get layers by name from project
        project = QgsProject.instance()
        
        # Load GPS layer
        gps_layer_name = self.config.get('gps_layer')
        layers = project.mapLayersByName(gps_layer_name)
        if not layers:
            self.log(f"Error: GPS layer '{gps_layer_name}' not found")
            return False
        self.gps_layer = layers[0]
        
        # Load DEM layer
        dem_layer_name = self.config.get('dem_layer')
        layers = project.mapLayersByName(dem_layer_name)
        if not layers:
            self.log(f"Error: DEM layer '{dem_layer_name}' not found")
            return False
        self.dem_layer = layers[0]
        
        self.log("Layers loaded successfully")
        self.update_progress(10)
        return True
        
    def prepare_sections(self):
        """Prepare sections for processing."""
        self.log("Preparing sections...")
        self.update_progress(15)
        
        if self.config.get('use_existing_sections'):
            # Load existing sections
            section_layer_name = self.config.get('section_layer')
            layers = QgsProject.instance().mapLayersByName(section_layer_name)
            if not layers:
                self.log(f"Error: Section layer '{section_layer_name}' not found")
                return False
            self.sections_layer = layers[0]
            
        else:
            # Generate sections from GPS track
            self.sections_layer = self.generate_sections_from_gps()
            if not self.sections_layer:
                return False
                
        self.log(f"Prepared {self.sections_layer.featureCount()} sections")
        self.update_progress(25)
        return True
        
    def generate_sections_from_gps(self):
        """Generate section lines from GPS track."""
        self.log("Generating sections from GPS track...")
        
        section_length = self.config.get('section_length', 100)
        
        # Create a new memory layer for sections
        crs = self.gps_layer.crs()
        sections_layer = QgsVectorLayer(
            f"LineString?crs={crs.authid()}",
            "Generated_Sections",
            "memory"
        )
        
        # Add fields
        provider = sections_layer.dataProvider()
        fields = QgsFields()
        fields.append(QgsField("section_id", QVariant.Int))
        fields.append(QgsField("start_station", QVariant.Double))
        fields.append(QgsField("end_station", QVariant.Double))
        fields.append(QgsField("length", QVariant.Double))
        provider.addAttributes(fields)
        sections_layer.updateFields()
        
        # Get GPS points ordered by station
        station_field = self.config.get('gps_station_field')
        features = list(self.gps_layer.getFeatures())
        
        # Sort by station
        features.sort(key=lambda f: f[station_field] if f[station_field] is not None else 0)
        
        # Generate sections
        section_id = 1
        current_length = 0
        section_points = []
        
        for i, feature in enumerate(features):
            geom = feature.geometry()
            if geom.type() != QgsWkbTypes.PointGeometry:
                continue
                
            point = geom.asPoint()
            station = feature[station_field]
            
            if not section_points:
                section_points.append((point, station))
                continue
                
            # Calculate distance from last point
            last_point, last_station = section_points[-1]
            distance = np.sqrt((point.x() - last_point.x())**2 + 
                             (point.y() - last_point.y())**2)
            current_length += distance
            section_points.append((point, station))
            
            # Check if section is complete
            if current_length >= section_length:
                # Create section feature
                section_feature = QgsFeature()
                section_feature.setFields(sections_layer.fields())
                
                # Create line geometry
                line_points = [QgsPointXY(p[0]) for p in section_points]
                section_feature.setGeometry(QgsGeometry.fromPolylineXY(line_points))
                
                # Set attributes
                section_feature['section_id'] = section_id
                section_feature['start_station'] = section_points[0][1]
                section_feature['end_station'] = section_points[-1][1]
                section_feature['length'] = current_length
                
                provider.addFeature(section_feature)
                
                # Start new section
                section_id += 1
                current_length = 0
                section_points = [(point, station)]
                
        # Add last section if any points remain
        if len(section_points) > 1:
            section_feature = QgsFeature()
            section_feature.setFields(sections_layer.fields())
            
            line_points = [QgsPointXY(p[0]) for p in section_points]
            section_feature.setGeometry(QgsGeometry.fromPolylineXY(line_points))
            
            section_feature['section_id'] = section_id
            section_feature['start_station'] = section_points[0][1]
            section_feature['end_station'] = section_points[-1][1]
            section_feature['length'] = current_length
            
            provider.addFeature(section_feature)
            
        sections_layer.updateExtents()
        return sections_layer
        
    def process_sections(self):
        """Process each section to compare GPS and DEM elevations."""
        self.log("Processing sections...")
        
        total_sections = self.sections_layer.featureCount()
        if total_sections == 0:
            self.log("No sections to process")
            return False
            
        # Get field names
        elev_field = self.config.get('gps_elev_field')
        station_field = self.config.get('gps_station_field')
        buffer_distance = self.config.get('buffer_distance', 5.0)
        
        # Process each section
        for i, section_feature in enumerate(self.sections_layer.getFeatures()):
            if self.cancelled:
                return False
                
            section_id = section_feature['section_id']
            self.log(f"Processing section {section_id} ({i+1}/{total_sections})")
            
            # Get GPS points within section buffer
            section_geom = section_feature.geometry()
            buffer_geom = section_geom.buffer(buffer_distance, 5)
            
            gps_points = []
            for gps_feature in self.gps_layer.getFeatures():
                if buffer_geom.contains(gps_feature.geometry()):
                    point = gps_feature.geometry().asPoint()
                    elevation = gps_feature[elev_field]
                    station = gps_feature[station_field]
                    
                    if elevation is not None and station is not None:
                        # Get DEM elevation at this point
                        dem_elevation = self.get_dem_elevation(point)
                        if dem_elevation is not None:
                            gps_points.append({
                                'station': station,
                                'gps_elevation': elevation,
                                'dem_elevation': dem_elevation,
                                'difference': elevation - dem_elevation,
                                'x': point.x(),
                                'y': point.y()
                            })
            
            if gps_points:
                # Calculate statistics
                section_result = self.calculate_section_statistics(
                    section_id, gps_points, section_feature
                )
                self.results.append(section_result)
                
            # Update progress
            progress = 25 + int((i + 1) / total_sections * 50)
            self.update_progress(progress)
            
        self.log(f"Processed {len(self.results)} sections with data")
        return True
        
    def get_dem_elevation(self, point):
        """Get DEM elevation at a point using interpolation."""
        try:
            # Get DEM data provider
            provider = self.dem_layer.dataProvider()
            
            # Transform point to DEM CRS if needed
            if self.gps_layer.crs() != self.dem_layer.crs():
                transform = QgsCoordinateTransform(
                    self.gps_layer.crs(),
                    self.dem_layer.crs(),
                    QgsProject.instance()
                )
                transformed_point = transform.transform(point)
            else:
                transformed_point = point
                
            # Get pixel value
            results = provider.identify(
                transformed_point,
                QgsRasterDataProvider.IdentifyFormatValue
            ).results()
            
            if results and 1 in results:
                value = results[1]
                if value is not None and not np.isnan(value):
                    return float(value)
                    
        except Exception as e:
            self.log(f"Error getting DEM elevation: {str(e)}")
            
        return None
        
    def calculate_section_statistics(self, section_id, gps_points, section_feature):
        """Calculate statistics for a section."""
        df = pd.DataFrame(gps_points)
        
        differences = df['difference'].values
        
        result = {
            'section_id': section_id,
            'geometry': section_feature.geometry(),
            'start_station': section_feature['start_station'],
            'end_station': section_feature['end_station'],
            'length': section_feature['length'],
            'point_count': len(gps_points),
            'points_data': gps_points
        }
        
        # Calculate statistics based on config
        stats_config = self.config.get('statistics', {})
        
        if stats_config.get('mean', True):
            result['mean_difference'] = np.mean(differences)
            
        if stats_config.get('std', True):
            result['std_difference'] = np.std(differences)
            
        if stats_config.get('rmse', True):
            result['rmse'] = np.sqrt(np.mean(differences**2))
            
        if stats_config.get('percentiles', True):
            result['percentile_25'] = np.percentile(differences, 25)
            result['percentile_50'] = np.percentile(differences, 50)
            result['percentile_75'] = np.percentile(differences, 75)
            
        result['min_difference'] = np.min(differences)
        result['max_difference'] = np.max(differences)
        
        return result
        
    def generate_outputs(self):
        """Generate all outputs based on configuration."""
        self.log("Generating outputs...")
        self.update_progress(75)
        
        output_dir = self.config['output_settings']['directory']
        
        # Create output directory structure
        if self.config['output_settings'].get('create_subdirs', True):
            plots_dir = os.path.join(output_dir, 'plots')
            data_dir = os.path.join(output_dir, 'data')
            reports_dir = os.path.join(output_dir, 'reports')
            
            for directory in [plots_dir, data_dir, reports_dir]:
                os.makedirs(directory, exist_ok=True)
        else:
            plots_dir = data_dir = reports_dir = output_dir
            
        # Generate plots
        if self.config['plot_settings'].get('generate', True):
            self.generate_plots(plots_dir)
            
        # Export data
        export_config = self.config.get('export_settings', {})
        if export_config.get('csv', True):
            self.export_csv(data_dir)
            
        if export_config.get('shapefile', True):
            self.export_shapefile(data_dir)
            
        if export_config.get('geopackage', False):
            self.export_geopackage(data_dir)
            
        # Generate report
        if self.config['report_settings'].get('generate', True):
            self.generate_report(reports_dir)
            
        # Add results to map
        if self.config['output_settings'].get('add_to_map', True):
            self.add_results_to_map(data_dir)
            
        self.update_progress(100)
        return True
        
    def generate_plots(self, output_dir):
        """Generate elevation profile plots for each section."""
        self.log("Generating plots...")
        
        plot_format = self.config['plot_settings'].get('format', 'PNG').lower()
        dpi = self.config['plot_settings'].get('dpi', 300)
        
        for result in self.results:
            if not result['points_data']:
                continue
                
            section_id = result['section_id']
            df = pd.DataFrame(result['points_data'])
            df = df.sort_values('station')
            
            # Create figure
            fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 8), 
                                          gridspec_kw={'height_ratios': [3, 1]})
            
            # Plot elevations
            ax1.plot(df['station'], df['gps_elevation'], 'b-', 
                    label='GPS Elevation', linewidth=2)
            ax1.plot(df['station'], df['dem_elevation'], 'r--', 
                    label='DEM Elevation', linewidth=2)
            ax1.fill_between(df['station'], df['gps_elevation'], df['dem_elevation'],
                           alpha=0.3, color='gray')
            
            ax1.set_xlabel('Station (m)')
            ax1.set_ylabel('Elevation (m)')
            ax1.set_title(f'Section {section_id} - Elevation Profile')
            ax1.legend()
            ax1.grid(True, alpha=0.3)
            
            # Plot differences
            ax2.plot(df['station'], df['difference'], 'g-', linewidth=2)
            ax2.axhline(y=0, color='k', linestyle='-', alpha=0.5)
            ax2.fill_between(df['station'], 0, df['difference'],
                           alpha=0.3, color='green')
            
            ax2.set_xlabel('Station (m)')
            ax2.set_ylabel('Difference (m)')
            ax2.set_title('GPS - DEM Elevation Difference')
            ax2.grid(True, alpha=0.3)
            
            # Add statistics text
            stats_text = (
                f"Mean Diff: {result.get('mean_difference', 0):.3f} m\n"
                f"Std Dev: {result.get('std_difference', 0):.3f} m\n"
                f"RMSE: {result.get('rmse', 0):.3f} m"
            )
            ax1.text(0.02, 0.98, stats_text, transform=ax1.transAxes,
                    verticalalignment='top', bbox=dict(boxstyle='round', 
                    facecolor='wheat', alpha=0.5))
            
            plt.tight_layout()
            
            # Save plot
            filename = os.path.join(output_dir, f'section_{section_id}_profile.{plot_format}')
            plt.savefig(filename, dpi=dpi, bbox_inches='tight')
            plt.close()
            
        self.log(f"Generated {len(self.results)} plots")
        
    def export_csv(self, output_dir):
        """Export results to CSV files."""
        self.log("Exporting CSV files...")
        
        # Summary CSV
        summary_data = []
        for result in self.results:
            summary_data.append({
                'section_id': result['section_id'],
                'start_station': result['start_station'],
                'end_station': result['end_station'],
                'length': result['length'],
                'point_count': result['point_count'],
                'mean_difference': result.get('mean_difference', np.nan),
                'std_difference': result.get('std_difference', np.nan),
                'rmse': result.get('rmse', np.nan),
                'min_difference': result.get('min_difference', np.nan),
                'max_difference': result.get('max_difference', np.nan)
            })
            
        summary_df = pd.DataFrame(summary_data)
        summary_file = os.path.join(output_dir, 'section_summary.csv')
        summary_df.to_csv(summary_file, index=False)
        
        # Detailed points CSV
        all_points = []
        for result in self.results:
            for point in result['points_data']:
                point['section_id'] = result['section_id']
                all_points.append(point)
                
        if all_points:
            points_df = pd.DataFrame(all_points)
            points_file = os.path.join(output_dir, 'all_points_comparison.csv')
            points_df.to_csv(points_file, index=False)
            
        self.log("CSV export completed")
        
    def export_shapefile(self, output_dir):
        """Export results as shapefile."""
        self.log("Exporting shapefile...")
        
        # Create output layer
        fields = QgsFields()
        fields.append(QgsField("section_id", QVariant.Int))
        fields.append(QgsField("start_stat", QVariant.Double))
        fields.append(QgsField("end_stat", QVariant.Double))
        fields.append(QgsField("length", QVariant.Double))
        fields.append(QgsField("point_cnt", QVariant.Int))
        fields.append(QgsField("mean_diff", QVariant.Double))
        fields.append(QgsField("std_diff", QVariant.Double))
        fields.append(QgsField("rmse", QVariant.Double))
        fields.append(QgsField("min_diff", QVariant.Double))
        fields.append(QgsField("max_diff", QVariant.Double))
        
        output_file = os.path.join(output_dir, 'section_results.shp')
        
        # Get CRS from sections layer
        crs = self.sections_layer.crs()
        
        # Create shapefile writer
        writer = QgsVectorFileWriter(
            output_file,
            "UTF-8",
            fields,
            QgsWkbTypes.LineString,
            crs,
            "ESRI Shapefile"
        )
        
        if writer.hasError() != QgsVectorFileWriter.NoError:
            self.log(f"Error creating shapefile: {writer.errorMessage()}")
            return
            
        # Write features
        for result in self.results:
            feature = QgsFeature()
            feature.setGeometry(result['geometry'])
            feature.setAttributes([
                result['section_id'],
                result['start_station'],
                result['end_station'],
                result['length'],
                result['point_count'],
                result.get('mean_difference', None),
                result.get('std_difference', None),
                result.get('rmse', None),
                result.get('min_difference', None),
                result.get('max_difference', None)
            ])
            writer.addFeature(feature)
            
        del writer  # Flush to disk
        self.log("Shapefile export completed")
        
    def export_geopackage(self, output_dir):
        """Export results as GeoPackage."""
        self.log("Exporting GeoPackage...")
        
        output_file = os.path.join(output_dir, 'section_results.gpkg')
        
        # Create fields similar to shapefile
        fields = QgsFields()
        fields.append(QgsField("section_id", QVariant.Int))
        fields.append(QgsField("start_station", QVariant.Double))
        fields.append(QgsField("end_station", QVariant.Double))
        fields.append(QgsField("length", QVariant.Double))
        fields.append(QgsField("point_count", QVariant.Int))
        fields.append(QgsField("mean_difference", QVariant.Double))
        fields.append(QgsField("std_difference", QVariant.Double))
        fields.append(QgsField("rmse", QVariant.Double))
        fields.append(QgsField("min_difference", QVariant.Double))
        fields.append(QgsField("max_difference", QVariant.Double))
        
        # Get CRS
        crs = self.sections_layer.crs()
        
        # Create GeoPackage writer
        options = QgsVectorFileWriter.SaveVectorOptions()
        options.driverName = "GPKG"
        options.fileEncoding = "UTF-8"
        
        writer = QgsVectorFileWriter.create(
            output_file,
            fields,
            QgsWkbTypes.LineString,
            crs,
            QgsProject.instance().transformContext(),
            options
        )
        
        if writer.hasError() != QgsVectorFileWriter.NoError:
            self.log(f"Error creating GeoPackage: {writer.errorMessage()}")
            return
            
        # Write features
        for result in self.results:
            feature = QgsFeature()
            feature.setGeometry(result['geometry'])
            feature.setAttributes([
                result['section_id'],
                result['start_station'],
                result['end_station'],
                result['length'],
                result['point_count'],
                result.get('mean_difference', None),
                result.get('std_difference', None),
                result.get('rmse', None),
                result.get('min_difference', None),
                result.get('max_difference', None)
            ])
            writer.addFeature(feature)
            
        del writer
        self.log("GeoPackage export completed")
        
    def generate_report(self, output_dir):
        """Generate summary report."""
        self.log("Generating report...")
        
        report_format = self.config['report_settings'].get('format', 'HTML').lower()
        include_plots = self.config['report_settings'].get('include_plots', True)
        
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        if report_format == 'html':
            self.generate_html_report(output_dir, timestamp, include_plots)
        elif report_format == 'markdown':
            self.generate_markdown_report(output_dir, timestamp, include_plots)
        elif report_format == 'pdf':
            # PDF would require additional libraries like reportlab
            self.log("PDF report generation not implemented in this version")
            self.generate_html_report(output_dir, timestamp, include_plots)
            
    def generate_html_report(self, output_dir, timestamp, include_plots):
        """Generate HTML report."""
        html_content = f"""
<!DOCTYPE html>
<html>
<head>
    <title>DEM GPS Comparison Report</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 20px; }}
        h1, h2 {{ color: #333; }}
        table {{ border-collapse: collapse; width: 100%; margin: 20px 0; }}
        th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
        th {{ background-color: #f2f2f2; }}
        .summary {{ background-color: #f9f9f9; padding: 15px; margin: 20px 0; border-radius: 5px; }}
        .plot {{ text-align: center; margin: 20px 0; }}
        .plot img {{ max-width: 100%; height: auto; }}
    </style>
</head>
<body>
    <h1>DEM GPS Comparison Report</h1>
    <p><strong>Generated:</strong> {timestamp}</p>
    
    <div class="summary">
        <h2>Summary</h2>
        <p><strong>Total Sections Processed:</strong> {len(self.results)}</p>
        <p><strong>GPS Layer:</strong> {self.config.get('gps_layer')}</p>
        <p><strong>DEM Layer:</strong> {self.config.get('dem_layer')}</p>
    </div>
    
    <h2>Overall Statistics</h2>
"""
        
        # Calculate overall statistics
        all_differences = []
        for result in self.results:
            all_differences.extend([p['difference'] for p in result['points_data']])
            
        if all_differences:
            overall_mean = np.mean(all_differences)
            overall_std = np.std(all_differences)
            overall_rmse = np.sqrt(np.mean(np.array(all_differences)**2))
            
            html_content += f"""
    <div class="summary">
        <p><strong>Overall Mean Difference:</strong> {overall_mean:.3f} m</p>
        <p><strong>Overall Standard Deviation:</strong> {overall_std:.3f} m</p>
        <p><strong>Overall RMSE:</strong> {overall_rmse:.3f} m</p>
        <p><strong>Total Points Compared:</strong> {len(all_differences)}</p>
    </div>
"""
        
        # Section details table
        html_content += """
    <h2>Section Details</h2>
    <table>
        <tr>
            <th>Section ID</th>
            <th>Start Station</th>
            <th>End Station</th>
            <th>Length (m)</th>
            <th>Points</th>
            <th>Mean Diff (m)</th>
            <th>Std Dev (m)</th>
            <th>RMSE (m)</th>
        </tr>
"""
        
        for result in self.results:
            html_content += f"""
        <tr>
            <td>{result['section_id']}</td>
            <td>{result['start_station']:.2f}</td>
            <td>{result['end_station']:.2f}</td>
            <td>{result['length']:.2f}</td>
            <td>{result['point_count']}</td>
            <td>{result.get('mean_difference', 0):.3f}</td>
            <td>{result.get('std_difference', 0):.3f}</td>
            <td>{result.get('rmse', 0):.3f}</td>
        </tr>
"""
        
        html_content += """
    </table>
"""
        
        # Include plots if requested
        if include_plots and self.config['plot_settings'].get('generate', True):
            html_content += """
    <h2>Section Plots</h2>
"""
            plot_format = self.config['plot_settings'].get('format', 'PNG').lower()
            plots_dir = os.path.join(self.config['output_settings']['directory'], 'plots')
            
            for result in self.results:
                section_id = result['section_id']
                plot_file = f"section_{section_id}_profile.{plot_format}"
                plot_path = os.path.relpath(os.path.join(plots_dir, plot_file), output_dir)
                
                html_content += f"""
    <div class="plot">
        <h3>Section {section_id}</h3>
        <img src="{plot_path}" alt="Section {section_id} Profile">
    </div>
"""
        
        html_content += """
</body>
</html>
"""
        
        # Write HTML file
        report_file = os.path.join(output_dir, 'dem_gps_comparison_report.html')
        with open(report_file, 'w') as f:
            f.write(html_content)
            
        self.log(f"HTML report generated: {report_file}")
        
    def generate_markdown_report(self, output_dir, timestamp, include_plots):
        """Generate Markdown report."""
        md_content = f"""# DEM GPS Comparison Report

**Generated:** {timestamp}

## Summary

- **Total Sections Processed:** {len(self.results)}
- **GPS Layer:** {self.config.get('gps_layer')}
- **DEM Layer:** {self.config.get('dem_layer')}

## Overall Statistics

"""
        
        # Calculate overall statistics
        all_differences = []
        for result in self.results:
            all_differences.extend([p['difference'] for p in result['points_data']])
            
        if all_differences:
            overall_mean = np.mean(all_differences)
            overall_std = np.std(all_differences)
            overall_rmse = np.sqrt(np.mean(np.array(all_differences)**2))
            
            md_content += f"""- **Overall Mean Difference:** {overall_mean:.3f} m
- **Overall Standard Deviation:** {overall_std:.3f} m
- **Overall RMSE:** {overall_rmse:.3f} m
- **Total Points Compared:** {len(all_differences)}

"""
        
        # Section details table
        md_content += """## Section Details

| Section ID | Start Station | End Station | Length (m) | Points | Mean Diff (m) | Std Dev (m) | RMSE (m) |
|------------|---------------|-------------|------------|--------|---------------|-------------|----------|
"""
        
        for result in self.results:
            md_content += f"| {result['section_id']} | {result['start_station']:.2f} | {result['end_station']:.2f} | {result['length']:.2f} | {result['point_count']} | {result.get('mean_difference', 0):.3f} | {result.get('std_difference', 0):.3f} | {result.get('rmse', 0):.3f} |\n"
            
        # Include plots if requested
        if include_plots and self.config['plot_settings'].get('generate', True):
            md_content += "\n## Section Plots\n\n"
            plot_format = self.config['plot_settings'].get('format', 'PNG').lower()
            plots_dir = os.path.join(self.config['output_settings']['directory'], 'plots')
            
            for result in self.results:
                section_id = result['section_id']
                plot_file = f"section_{section_id}_profile.{plot_format}"
                plot_path = os.path.relpath(os.path.join(plots_dir, plot_file), output_dir)
                
                md_content += f"### Section {section_id}\n\n![Section {section_id} Profile]({plot_path})\n\n"
                
        # Write Markdown file
        report_file = os.path.join(output_dir, 'dem_gps_comparison_report.md')
        with open(report_file, 'w') as f:
            f.write(md_content)
            
        self.log(f"Markdown report generated: {report_file}")
        
    def add_results_to_map(self, data_dir):
        """Add results layer to QGIS map."""
        self.log("Adding results to map...")
        
        # Check which format was exported
        if self.config['export_settings'].get('shapefile', True):
            result_file = os.path.join(data_dir, 'section_results.shp')
            layer_name = "DEM_GPS_Comparison_Results"
        elif self.config['export_settings'].get('geopackage', False):
            result_file = os.path.join(data_dir, 'section_results.gpkg')
            layer_name = "DEM_GPS_Comparison_Results"
        else:
            self.log("No vector output to add to map")
            return
            
        # Load layer
        layer = QgsVectorLayer(result_file, layer_name, "ogr")
        if layer.isValid():
            QgsProject.instance().addMapLayer(layer)
            self.log(f"Added results layer to map: {layer_name}")
        else:
            self.log("Failed to add results layer to map")
