import os
import math
import time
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

class HardwareAssetSimulator:
    def __init__(self, log_file="../data/route_history.csv"):
        self.log_file = log_file
        self.is_immobilized = False
        self.client_id = "GJ-01-VTRACK-875"
        
        os.makedirs(os.path.dirname(self.log_file) if os.path.dirname(self.log_file) else '.', exist_ok=True)
        self._init_csv_headers()

    def _init_csv_headers(self):

        if not os.path.exists(self.log_file):
            with open(self.log_file, mode='w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(["Timestamp", "Latitude", "Longitude", "Speed (km/h)", "Relay State", "Alert Node"])

    @staticmethod
    def haversine_distance(lat1, lon1, lat2, lon2):
        R = 6371000.0
        p1, p2 = math.radians(lat1), math.radians(lat2)
        d_lat = math.radians(lat2 - lat1)
        d_lon = math.radians(lon2 - lon1)
        a = math.sin(d_lat/2)**2 + math.cos(p1) * math.cos(p2) * math.sin(d_lon/2)**2
        return R * (2 * math.atan2(math.sqrt(a), math.sqrt(1 - a)))

    def process_and_transmit(self, current_lat, current_lon, speed):
        ts = datetime.now().strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z"
        distance = self.haversine_distance(SAFE_ZONE_LAT, SAFE_ZONE_LON, current_lat, current_lon)
        
        is_outside = distance > GEOFENCE_RADIUS_METERS
        alert = "NONE"
        mode = "IN_TRANSIT" if speed > 0 else "PARKED"

        if self.is_immobilized and speed > 1.0:
            mode = "CRITICAL_THEFT"
            alert = "UNAUTHORIZED_VEHICLE_MOVEMENT"
        elif is_outside:
            mode = "SECURITY_BREACH"
            alert = "GEOFENCE_VIOLATION_OUT_OF_BOUNDS"

        packet = {
            "node_telemetry": {
                "device": {"id": self.client_id, "type": "VIRTUAL_EDGE_NODE", "protocol": "MQTT_v3.1"},
                "gps_metrics": {"timestamp": ts, "lat": round(current_lat, 6), "lon": round(current_lon, 6), "speed": speed},
                "security_grid": {"distance_m": round(distance, 2), "relay_switch": "OPEN" if self.is_immobilized else "CLOSED", "state": mode, "fault": alert},
                "links": {"maps_url": f"https://www.google.com/maps/dir/{START_LAT},{START_LON}/{current_lat},{current_lon}"}
            }
        }

        self._commit_to_csv(packet)
        self._display_live_dashboard(packet)
        return packet

    def _commit_to_csv(self, packet):
        gps = packet["node_telemetry"]["gps_metrics"]
        grid = packet["node_telemetry"]["security_grid"]
        with open(self.log_file, mode='a', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow([gps["timestamp"], gps["lat"], gps["lon"], gps["speed"], grid["relay_switch"], grid["fault"]])

    def _display_live_dashboard(self, packet):
        gps = packet["node_telemetry"]["gps_metrics"]
        grid = packet["node_telemetry"]["security_grid"]
        links = packet["node_telemetry"]["links"]
        
        status_color = GREEN
        if grid["state"] == "SECURITY_BREACH": status_color = YELLOW
        if grid["state"] == "CRITICAL_THEFT": status_color = RED

        print(f"{CYAN}[VIRTUAL-NODE]{RESET} Transmission Successful to Cloud Broker.")
        print(f"  ├─ GPS Coordinates: [{gps['lat']}, {gps['lon']}] | Target Velocity: {gps['speed']} km/h")
        print(f"  ├─ Distance to Safe Base: {grid['distance_m']}m")
        print(f"  ├─ Immobilizer Relay: {BOLD}{grid['relay_switch']}{RESET} | Operational Mode: {status_color}{BOLD}{grid['state']}{RESET}")
        
        if grid["fault"] != "NONE":
            print(f"  ⚡ {RED}{BOLD}[ALARM TRIGGERED] -> {grid['fault']}{RESET}")
        print(f"  └─ Dynamic Map Vector: {BLUE}{links['maps_url']}{RESET}\n")

    def trigger_ota_lock(self):
        print(f"{YELLOW}[DOWNLINK] Sending Remote MQTT Engine Interruption Packet...{RESET}")
        time.sleep(1)
        self.is_immobilized = True
        print(f"{GREEN}[SUCCESS] Over-the-Air Ignition Lock Latched Inductor State: OPEN.{RESET}\n")

if __name__ == "__main__":
    os.system('color' if os.name == 'nt' else '')
    print(f"{BOLD}{BLUE}=================================================================={RESET}")
    print(f"{BOLD}{BLUE}   HARDWARE-IN-THE-LOOP (HIL) TELEMATICS SIMULATOR - ACTIVE       {RESET}")
    print(f"{BOLD}{BLUE}=================================================================={RESET}\n")
    
    sim = HardwareAssetSimulator()
    
    sim.process_and_transmit(START_LAT, START_LON, 0.0)
    time.sleep(1.5)
    
    sim.process_and_transmit(23.018200, 72.576500, 38.6) 
    time.sleep(1.5)
    
    sim.process_and_transmit(23.029500, 72.561200, 60.0)
    time.sleep(1.5)
    
    sim.trigger_ota_lock()
    sim.process_and_transmit(23.031200, 72.559800, 15.4)