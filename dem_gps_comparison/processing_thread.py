# -*- coding: utf-8 -*-
"""
Processing Thread for DEM GPS Comparison
Handles background processing to keep UI responsive
"""

from qgis.PyQt.QtCore import QThread, pyqtSignal
from .section_processor import SectionProcessor


class ProcessingThread(QThread):
    """Thread for running the processing in the background."""
    
    # Signals
    progress = pyqtSignal(int)  # Progress percentage
    log = pyqtSignal(str)  # Log messages
    finished = pyqtSignal()  # Processing finished successfully
    error = pyqtSignal(str)  # Error occurred
    
    def __init__(self, config, iface):
        """Initialize the processing thread.
        
        Args:
            config: Configuration dictionary
            iface: QGIS interface
        """
        super().__init__()
        self.config = config
        self.iface = iface
        self.processor = None
        self._is_cancelled = False
        
    def run(self):
        """Run the processing."""
        try:
            # Create processor with callbacks
            self.processor = SectionProcessor(
                self.config,
                progress_callback=self.progress.emit,
                log_callback=self.log.emit
            )
            
            # Run processing
            success = self.processor.process()
            
            if success and not self._is_cancelled:
                self.finished.emit()
            elif self._is_cancelled:
                self.log.emit("Processing cancelled")
            else:
                self.error.emit("Processing failed")
                
        except Exception as e:
            self.error.emit(f"Error during processing: {str(e)}")
            
    def cancel(self):
        """Cancel the processing."""
        self._is_cancelled = True
        if self.processor:
            self.processor.cancel()
