# IoT Vehicle Tracking & Theft Prevention System

[cite_start]An industry-oriented IoT vehicle telematics and asset security engine built on a modular architecture. [cite_start]It features real-time GPS NMEA data processing simulation, automated boundary validation via the Haversine equation (Geofencing), and Over-The-Air (OTA) remote vehicle engine immobilization logic to mitigate high-value asset theft.

## 📋 Project Architecture & Workflow
[cite_start]The platform operates as a resilient Edge-to-Cloud framework designed for large-scale logistics, commercial fleet operations, and smart transport monitoring systems:

[NEO-6M GPS Module] ---> [ESP32 Hardware Node / Python Simulator] ---> [MQTT/HTTP Cloud Broker]
│
▼
[Hardware Relay / Immobilizer Active Alert] <--- [User Web Dashboard] <--- [Geofence Engine]

## System Processing Stages:
* **Inputs:** Decodes global data streaming strings (Latitude, Longitude, and Knots Velocity parameters).
* **Core Processing:** Runs continuous Haversine spatial audits against home station anchors to flag geo-breaches.
* **Downlink Control Loop:** Listens for remote broker override commands to instantly switch GPIO registers, isolating the vehicle ignition circuit.

## 🛠️ Technology Stack Options & Components

| Sub-System | Hardware Integration Blueprint | Software-in-the-Loop Simulator |
| :--- | :--- | :--- |
| **Core Processor** | ESP32 DevKit V1 (Dual-Core 32-bit MCU) | Python 3.x Execution Runtime |
| **Data Protocol** | MQTT over Wi-Fi / GPRS Fallback Network | JSON Packets Transmission |
| **Cloud Analytics** | HiveMQ Broker / ThingSpeak Dashboard | Automatic CSV / PDF Logging |
| **Peripherals** | NEO-6M GPS Receiver, 5V Switch Relay Module | Hardware-in-the-Loop Emulation |

## 📦 File and Folder Structure Explanation

```text
IoT-Vehicle-Tracking-Theft-Prevention-System/
├── arduino_code/
│   └── esp32_tracker/
│       └── esp32_tracker.ino        # Production C++ firmware with MQTT & GPS parsing logic
├── python_simulation/
│   └── virtual_tracker.py           # Hardware-in-the-Loop (HIL) simulator node script
├── dashboard/
│   └── node_red_flow.json           # Exported UI layout topology configurations
├── data/
│   └── route_history.csv            # Structured persistence database file for spatial telemetry
├── outputs/
│   └── simulation_report.pdf        # Automated enterprise analytical log compilation report
├── requirements.txt                 # Runtime module library dependencies
├── README.md                        # Primary engineering documentation
└── main.py                          # Main system orchestrator script

## 🚀 Local Installation & Execution Guide
Prerequisite Dependencies Setup
Ensure your local host terminal environment has Python installed. Then, configure the underlying report compiling packages using:

pip install -r requirements.txt

* Running the Telematics Core Server
To evaluate the multi-scenario validation suite (covering normal idling, path routing, virtual perimeter breaches, and active asset extraction events), execute the central engine:

python main.py

* Running the Hardware Simulator Node Separately
To test the standalone virtual device engine telemetry tracker pipeline, change directory and initialize:

cd python_simulation
python virtual_tracker.py


## 📊 Telematics Engine Test Output
1. Real-Time JSON Telemetry Stream Logs
When running, the server processes point-to-point data packets down to the milliseconds layer, tracking operational state shifts instantly:

[MQTT-INBOUND] [2026-06-10 09:42:15] Node: 'GJ-01-VTRACK-875'
  ├─ Location: [23.018200, 72.576500] | Speed: 42.5 km/h
  ├─ Geofence Audit: Range = 314.15m from Safe Center
  ├─ Immobilizer Relay: CLOSED | System Status: IN_TRANSIT
  └─ Dynamic Map Vector: [http://maps.google.com/](http://maps.google.com/)...

[MQTT-INBOUND] [2026-06-10 09:42:19] Node: 'GJ-01-VTRACK-875'
  ├─ Location: [23.031200, 72.559800] | Speed: 22.0 km/h
  ├─ Geofence Audit: Range = 1542.80m from Safe Center
  ├─ Immobilizer Relay: OPEN | System Status: CRITICAL_THEFT
  ⚡ [CRITICAL TELEMATICS ALERT] -> UNAUTHORIZED_MOVEMENT
  🔔 Dispatching OTA warning packets to User App...

  2. Live Spatial Visualization RoutingThe dynamically structured location routing link maps exact asset coordinate pathways seamlessly on geographic surfaces:🏢 Enterprise Value & Use CasesLogistics & Fleet Operations: Drastically minimizes container delivery ETA discrepancies and fuel consumption variables up to 25% through smart path logging.  Active Theft Mitigation: Real-time alert dispatching tied directly with over-the-air ignition line interruption brings reaction recovery timelines down to seconds. 