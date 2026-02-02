import sys
import os
import requests
import pandas as pd
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                             QPushButton, QLabel, QFileDialog, QTabWidget, QListWidget, QMessageBox)
from PyQt5.QtCore import Qt
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas as pdf_canvas

API_URL = "http://localhost:8000/api/"
# For demo, we can use the token. In real app, we'd have a login screen.
TOKEN = "9947e06695b683423adbb97fcbba8a523a591cac" 

class PitWallApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Pit Wall Control Station")
        self.setGeometry(100, 100, 1000, 700)
        
        self.current_file_path = None
        self.flight_data = None
        
        # UI Setup
        self.tabs = QTabWidget()
        self.setCentralWidget(self.tabs)
        
        self.setup_upload_tab()
        self.setup_analysis_tab()
        
        self.refresh_logs()

    def setup_upload_tab(self):
        self.upload_tab = QWidget()
        layout = QVBoxLayout()
        
        # File Selection
        file_layout = QHBoxLayout()
        self.btn_select = QPushButton("Select Race Log (CSV)")
        self.btn_select.clicked.connect(self.select_file)
        self.lbl_file = QLabel("No file selected")
        file_layout.addWidget(self.btn_select)
        file_layout.addWidget(self.lbl_file)
        layout.addLayout(file_layout)
        
        # Upload Button
        self.btn_upload = QPushButton("Upload to Pit Wall Server")
        self.btn_upload.clicked.connect(self.upload_file)
        self.btn_upload.setEnabled(False)
        layout.addWidget(self.btn_upload)
        
        # Status
        self.lbl_status = QLabel("Ready")
        layout.addWidget(self.lbl_status)
        
        # Recent Logs List
        layout.addWidget(QLabel("Recent Session Logs:"))
        self.list_logs = QListWidget()
        self.list_logs.itemClicked.connect(self.load_log_from_server)
        layout.addWidget(self.list_logs)
        
        self.btn_refresh = QPushButton("Refresh Logs")
        self.btn_refresh.clicked.connect(self.refresh_logs)
        layout.addWidget(self.btn_refresh)
        
        self.upload_tab.setLayout(layout)
        self.tabs.addTab(self.upload_tab, "Data Ingest")

    def setup_analysis_tab(self):
        self.analysis_tab = QWidget()
        layout = QVBoxLayout()
        
        self.canvas = PlotCanvas(self, width=5, height=4)
        layout.addWidget(self.canvas)
        
        self.btn_export = QPushButton("Export Race Report PDF")
        self.btn_export.clicked.connect(self.export_pdf)
        layout.addWidget(self.btn_export)
        
        self.analysis_tab.setLayout(layout)
        self.tabs.addTab(self.analysis_tab, "Telemetry Analysis")

    def select_file(self):
        fname, _ = QFileDialog.getOpenFileName(self, 'Open options', os.getcwd(), "CSV Files (*.csv)")
        if fname:
            self.current_file_path = fname
            self.lbl_file.setText(fname)
            self.btn_upload.setEnabled(True)
            
            # Load locally for preview
            try:
                self.flight_data = pd.read_csv(fname)
                self.update_plot()
                self.lbl_status.setText("Loaded locally.")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Could not read CSV: {str(e)}")

    def upload_file(self):
        if not self.current_file_path:
            return
            
        self.lbl_status.setText("Uploading...")
        try:
            files = {'file': open(self.current_file_path, 'rb')}
            headers = {'Authorization': f'Token {TOKEN}'}
            response = requests.post(f"{API_URL}upload/", files=files, headers=headers)
            
            if response.status_code == 201:
                self.lbl_status.setText("Upload Successful!")
                self.refresh_logs()
            else:
                self.lbl_status.setText(f"Upload Failed: {response.status_code}")
                try:
                    QMessageBox.warning(self, "Upload Failed", response.text)
                except:
                    pass
        except Exception as e:
            self.lbl_status.setText(f"Error: {str(e)}")

    def refresh_logs(self):
        try:
            headers = {'Authorization': f'Token {TOKEN}'}
            response = requests.get(f"{API_URL}flights/", headers=headers)
            if response.status_code == 200:
                self.list_logs.clear()
                flights = response.json()
                for f in flights:
                    # Model still uses 'stability_score' internally
                    self.list_logs.addItem(f"{f['id']}: {f['filename']} ({f['uploaded_at']}) - Stability: {f['stability_score']}")
        except Exception as e:
             print(f"Connection error: {e}")

    def load_log_from_server(self, item):
        try:
            flight_id = item.text().split(':')[0]
            headers = {'Authorization': f'Token {TOKEN}'}
            response = requests.get(f"{API_URL}flights/{flight_id}/stats", headers=headers)
            if response.status_code == 200:
                data = response.json()
                self.flight_data = pd.DataFrame(data['chart_data'])
                self.update_plot()
                self.tabs.setCurrentIndex(1) 
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))

    def update_plot(self):
        if self.flight_data is not None:
             self.canvas.plot_heatmap(self.flight_data)

    def export_pdf(self):
        if self.flight_data is None:
             QMessageBox.warning(self, "No Data", "No race data loaded to export.")
             return
             
        path, _ = QFileDialog.getSaveFileName(self, "Save PDF", "", "PDF Files (*.pdf)")
        if path:
            try:
                c = pdf_canvas.Canvas(path, pagesize=letter)
                c.drawString(100, 750, "Pit Wall Telemetry Report")
                c.drawString(100, 730, f"File: {self.current_file_path or 'Cloud Data'}")
                c.drawString(100, 710, "Analysis Summary:")
                
                # Stats
                avg_speed = self.flight_data['Speed_kmh'].mean()
                max_rpm = self.flight_data['Engine_RPM'].max()
                
                c.drawString(100, 690, f"Avg Speed: {avg_speed:.2f} km/h")
                c.drawString(100, 670, f"Max RPM: {max_rpm:.0f}")
                
                # Save plot to image
                self.canvas.figure.savefig("temp_telemetry.png")
                c.drawImage("temp_telemetry.png", 100, 350, width=400, height=250)
                
                c.save()
                QMessageBox.information(self, "Success", "Report Exported.")
                os.remove("temp_telemetry.png")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Export failed: {str(e)}")

class PlotCanvas(FigureCanvas):
    def __init__(self, parent=None, width=5, height=4, dpi=100):
        self.figure = Figure(figsize=(width, height), dpi=dpi)
        super().__init__(self.figure)
        self.setParent(parent)
        self.ax = self.figure.add_subplot(111)

    def plot_heatmap(self, df):
        self.ax.clear()
        if 'Speed_kmh' in df.columns and 'Engine_RPM' in df.columns:
            # Heatmap: RPM vs Speed 
            # This visualizes Gear Ratios (diagonal lines would be visible in real data)
            
            h = self.ax.hist2d(df['Speed_kmh'], df['Engine_RPM'], bins=40, cmap='inferno')
            self.ax.set_xlabel('Speed (km/h)')
            self.ax.set_ylabel('Engine RPM')
            self.ax.set_title('Engine Performance Map')
            self.figure.colorbar(h[3], ax=self.ax)
            self.draw()

if __name__ == '__main__':
    app = QApplication(sys.argv)
    ex = PitWallApp()
    ex.show()
    sys.exit(app.exec_())
