```cpp
#include <WiFi.h>
#include <PubSubClient.h>
#include <TinyGPSPlus.h>

const char* ssid = "YOUR_WIFI_SSID";
const char* pass = "YOUR_WIFI_PASSWORD";
const char* mqtt_server = "broker.hivemq.com";

WiFiClient espClient;
PubSubClient client(espClient);
TinyGPSPlus gps;

#define RX2 16
#define TX2 17
#define RELAY_PIN 25

HardwareSerial gpsSerial(2);

void setup() {
  Serial.begin(115200);
  gpsSerial.begin(9600, SERIAL_8N1, RX2, TX2);
  pinMode(RELAY_PIN, OUTPUT);
  digitalWrite(RELAY_PIN, HIGH); // Engine Unlocked initially
  
  WiFi.begin(ssid, pass);
  while(WiFi.status() != WL_CONNECTED) delay(500);
  
  client.setServer(mqtt_server, 1883);
  client.setCallback(callback);
}

void callback(char* topic, byte* payload, unsigned int length) {
  String msg = "";
  for(int i = 0; i < length; i++) msg += (char)payload[i];
  
  if(msg == "LOCK") { 
    digitalWrite(RELAY_PIN, LOW); // Cut off engine circuit
    client.publish("vehicle/status", "Engine Immobilized"); 
  }
  if(msg == "UNLOCK") { 
    digitalWrite(RELAY_PIN, HIGH); // Restore ignition
    client.publish("vehicle/status", "Engine Active"); 
  }
}

void reconnect() {
  while (!client.connected()) {
    if (client.connect("esp32VehicleNode")) {
      client.subscribe("vehicle/control");
    } else {
      delay(2000);
    }
  }
}

void loop() {
  if (!client.connected()) reconnect();
  client.loop();
  
  while (gpsSerial.available()) {
    gps.encode(gpsSerial.read());
    if (gps.location.isUpdated()) {
      char data_buffer[200];
      snprintf(data_buffer, sizeof(data_buffer), 
               "{\"lat\":%.6f,\"lon\":%.6f,\"speed\":%.2f}", 
               gps.location.lat(), gps.location.lng(), gps.speed.kmph());
      client.publish("vehicle/telemetry", data_buffer);
    }
  }
}