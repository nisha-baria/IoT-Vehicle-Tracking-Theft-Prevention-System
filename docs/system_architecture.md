# High-Level System Architecture Specification

## Data Flow Pipeline
1. Edge Node (ESP32/Simulator) transmits parsed NMEA data packets via MQTT.
2. Cloud Broker (HiveMQ) routes payload strings downstream.
3. Telematics Engine executes Haversine verification algorithms for Geofencing.
4. Downlink array transmits OTA logic to trigger isolation relays.