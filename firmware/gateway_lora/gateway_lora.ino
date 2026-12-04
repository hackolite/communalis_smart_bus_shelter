/*
 * gateway_lora.ino - Passerelle LoRa -> HTTPS (ESP32 + SX1276)
 * Meme cablage SPI que le noeud (4.1.2). Memes parametres radio.
 */
#include <Arduino.h>
#include <SPI.h>
#include <WiFi.h>
#include <WiFiClientSecure.h>
#include <HTTPClient.h>
#include <LoRa.h>
#include <ArduinoJson.h>

const char* WIFI_SSID = "VOTRE_WIFI";
const char* WIFI_PASS = "VOTRE_MOT_DE_PASSE";
const char* API_URL   = "https://VOTRE-SERVEUR/api/v1/telemetry";
const char* API_KEY   = "CHANGEZ-MOI";          // meme valeur que API_KEY du backend

#define LORA_SCK  18
#define LORA_MISO 19
#define LORA_MOSI 23
#define LORA_SS   5
#define LORA_RST  14
#define LORA_DIO0 26

WiFiClientSecure secureClient;
WiFiClient       plainClient;

void wifiConnect() {
  WiFi.mode(WIFI_STA);
  WiFi.begin(WIFI_SSID, WIFI_PASS);
  uint32_t t0 = millis();
  while (WiFi.status() != WL_CONNECTED && millis() - t0 < 20000) delay(250);
  Serial.println(WiFi.status() == WL_CONNECTED ? WiFi.localIP().toString() : "WiFi KO");
}

void forward(const String &body) {
  bool https = strncmp(API_URL, "https", 5) == 0;
  secureClient.setInsecure();   // DEMO : en production, epingler le certificat (setCACert)
  WiFiClient &client = https ? (WiFiClient&)secureClient : plainClient;

  HTTPClient http;
  http.setTimeout(3000);
  if (!http.begin(client, API_URL)) return;
  http.addHeader("Content-Type", "application/json");
  http.addHeader("X-API-Key", API_KEY);
  int code = http.POST(body);
  Serial.printf("[HTTP] %d\n", code);

  if (code == 200) {
    JsonDocument resp;
    if (!deserializeJson(resp, http.getString()) && !resp["downlink"].isNull()) {
      LoRa.beginPacket();
      serializeJson(resp["downlink"], LoRa);   // ex. {"id":"ABRI-01","rain":1}
      LoRa.endPacket();
      Serial.println("[LoRa] downlink envoye");
    }
  }
  http.end();
  LoRa.receive();                              // retour en ecoute continue
}

void setup() {
  Serial.begin(115200);
  wifiConnect();
  SPI.begin(LORA_SCK, LORA_MISO, LORA_MOSI, LORA_SS);
  LoRa.setPins(LORA_SS, LORA_RST, LORA_DIO0);
  if (!LoRa.begin(868E6)) { Serial.println("LoRa KO"); while (true) delay(1000); }
  LoRa.setSpreadingFactor(9);
  LoRa.setSignalBandwidth(125E3);
  LoRa.setCodingRate4(5);
  LoRa.setSyncWord(0x12);
  LoRa.enableCrc();
  LoRa.receive();
  Serial.println("Passerelle prete");
}

void loop() {
  if (WiFi.status() != WL_CONNECTED) wifiConnect();

  int sz = LoRa.parsePacket();
  if (!sz) return;

  String s;
  while (LoRa.available()) s += (char)LoRa.read();

  JsonDocument doc;
  if (deserializeJson(doc, s)) { Serial.println("Trame invalide"); return; }
  doc["rssi"] = LoRa.packetRssi();
  doc["snr"]  = LoRa.packetSnr();

  String body;
  serializeJson(doc, body);
  Serial.println(body);
  forward(body);
}
