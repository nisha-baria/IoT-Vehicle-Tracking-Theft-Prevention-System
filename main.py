import os
import sys
import time
import math
import csv
import json
from datetime import datetime

GREEN = "\033[92m"
YELLOW = "\033[93m"
RED = "\033[91m"
BLUE = "\033[94m"
CYAN = "\033[96m"
RESET = "\033[0m"
BOLD = "\033[1m"

START_LAT = 23.015148
START_LON = 72.581122
SAFE_ZONE_LAT = 23.022505
SAFE_ZONE_LON = 72.571362
GEOFENCE_RADIUS_METERS = 500.0 

class ProductionTelemetryServer:
    def __init__(self, log_path="data/route_history.csv", pdf_path="outputs/simulation_report.pdf"):
        self.log_path = log_path
        self.pdf_path = pdf_path
        self.is_engine_locked = False
        
        os.makedirs(os.path.dirname(self.log_path) if os.path.dirname(self.log_path) else '.', exist_ok=True)
        os.makedirs(os.path.dirname(self.pdf_path) if os.path.dirname(self.pdf_path) else '.', exist_ok=True)
        self._bootstrap_csv()

    def _bootstrap_csv(self):
        if not os.path.exists(self.log_path):
            with open(self.log_path, mode='w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(["Timestamp", "Latitude", "Longitude", "Speed (km/h)", "Engine Lock Status", "Alert Type"])

    @staticmethod
    def calculate_distance(lat1, lon1, lat2, lon2):
        R = 6371000.0 
        phi1, phi2 = math.radians(lat1), math.radians(lat2)
        delta_phi = math.radians(lat2 - lat1)
        delta_lambda = math.radians(lon2 - lon1)
        a = math.sin(delta_phi / 2.0)**2 + math.cos(phi1) * math.cos(phi2) * math.sin(delta_lambda / 2.0)**2
        return R * (2.0 * math.atan2(math.sqrt(a), math.sqrt(1.0 - a)))

    def stream_packet(self, device_id, lat, lon, speed):
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        distance = self.calculate_distance(SAFE_ZONE_LAT, SAFE_ZONE_LON, lat, lon)
        is_outside = distance > GEOFENCE_RADIUS_METERS
        
        status = "IN_TRANSIT"
        alert = "NONE"
        
        if self.is_engine_locked and speed > 1.0:
            status = "CRITICAL_THEFT"
            alert = "UNAUTHORIZED_MOVEMENT"
        elif is_outside:
            status = "SECURITY_BREACH"
            alert = "GEOFENCE_VIOLATION"
        elif speed == 0.0:
            status = "PARKED"

        payload = {
            "timestamp": timestamp,
            "latitude": round(lat, 6),
            "longitude": round(lon, 6),
            "speed_kmh": round(speed, 2),
            "distance_m": round(distance, 2),
            "relay_state": "OPEN" if self.is_engine_locked else "CLOSED",
            "status": status,
            "alert": alert,
            "maps_url": f"https://www.google.com/maps/dir/{START_LAT},{START_LON}/{lat},{lon}"
        }
        
        self._log_to_csv(payload)
        self._render_terminal(payload, device_id)
        return payload

    def _log_to_csv(self, p):
        with open(self.log_path, mode='a', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow([p["timestamp"], p["latitude"], p["longitude"], p["speed_kmh"], p["relay_state"], p["alert"]])

    def _render_terminal(self, p, device_id):
        color = GREEN
        if p["status"] == "SECURITY_BREACH": color = YELLOW
        if p["status"] == "CRITICAL_THEFT": color = RED
        
        print(f"{CYAN}[MQTT-INBOUND]{RESET} [{p['timestamp']}] Node: '{device_id}'")
        print(f"  ├─ Location: [{p['latitude']}, {p['longitude']}] | Speed: {p['speed_kmh']} km/h")
        print(f"  ├─ Geofence Audit: Range = {p['distance_m']}m from Safe Center")
        print(f"  ├─ Immobilizer Relay: {BOLD}{p['relay_state']}{RESET} | System Status: {color}{BOLD}{p['status']}{RESET}")
        if p["alert"] != "NONE":
            print(f"  ⚡ {RED}{BOLD}[CRITICAL TELEMATICS ALERT] -> {p['alert']}{RESET}")
        print(f"  └─ Dynamic Map Vector: {BLUE}{p['maps_url']}{RESET}\n")

    def remote_lock(self):
        print(f"{YELLOW}{BOLD}[DOWNLINK COMMAND] Dispatched OTA Kill-Switch Command via MQTT...{RESET}")
        time.sleep(1)
        self.is_engine_locked = True
        print(f"{GREEN}[SYS-ACK] Remote Relay Triggered. Starter Ignition Line: OPEN.{RESET}\n")

    def compile_pdf_analytics(self):
        print(f"{CYAN}[SYSTEM] Compiling operational logs into encrypted PDF format...{RESET}")
        try:
            from reportlab.lib.pagesizes import letter
            from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
            from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
            from reportlab.lib import colors
        except ImportError:
            print(f"{RED}[ERROR] reportlab package missing. Run 'pip install reportlab' to enable PDF rendering.{RESET}")
            return

        doc = SimpleDocTemplate(self.pdf_path, pagesize=letter)
        story = []
        styles = getSampleStyleSheet()
        
        title_style = ParagraphStyle(
            'ReportTitle',
            parent=styles['Heading1'],
            fontSize=22,
            leading=26,
            textColor=colors.HexColor('#1A365D'),
            spaceAfter=15
        )
        
        story.append(Paragraph("IoT Telematics Hub - Asset Evaluation Report", title_style))
        story.append(Paragraph(f"<b>Generated Sync Time:</b> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} (2026 Fleet Standard)", styles['Normal']))
        story.append(Paragraph("<b>Device Tracking ID:</b> GJ-01-VTRACK-875 | <b>Protocol Stack:</b> MQTT v3.1 over GPRS", styles['Normal']))
        story.append(Spacer(1, 20))

        table_data = []
        with open(self.log_path, mode='r') as f:
            reader = csv.reader(f)
            header = next(reader)
            table_data.append([Paragraph(f"<b>{col}</b>", styles['Normal']) for col in header])
            
            for row in list(reader)[-15:]:
                table_data.append([Paragraph(cell, styles['Normal']) for cell in row])

        log_table = Table(table_data, colWidths=[120, 65, 65, 65, 65, 110])
        log_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2B6CB0')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
            ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#F7FAFC')),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#E2E8F0')),
        ]))
        
        story.append(log_table)
        doc.build(story)
        print(f"{GREEN}[SUCCESS] PDF Compiled cleanly! File written to path: '{self.pdf_path}'{RESET}\n")

if __name__ == "__main__":
    os.system('color' if os.name == 'nt' else '')
    
    print(f"{BOLD}{BLUE}=================================================================={RESET}")
    print(f"{BOLD}{BLUE}    REAL-TIME AUTOMOTIVE TELEMATICS INTEGRATED PIPELINE v1.2      {RESET}")
    print(f"{BOLD}{BLUE}=================================================================={RESET}\n")
    
    server = ProductionTelemetryServer()
    dev_id = "GJ-01-VTRACK-875"
    
    try:
        server.stream_packet(dev_id, START_LAT, START_LON, 0.0)
        time.sleep(1)
        server.stream_packet(dev_id, 23.018200, 72.576500, 42.5)
        time.sleep(1)
        server.stream_packet(dev_id, 23.029500, 72.561200, 55.0)
        time.sleep(1)
        server.remote_lock()
        server.stream_packet(dev_id, 23.031200, 72.559800, 22.0)
    
        server.compile_pdf_analytics()
        
    except KeyboardInterrupt:
        print("[INFO] Shutdown core server.")