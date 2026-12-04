/*
 * node_abri.ino - Nœud Abri Bus Intelligent (ESP32)
 * Capteurs : SDS011 (UART2), BME280 (I2C)
 * Actionneur : bandeau WS2812B ; Radio : LoRa SX1276 868 MHz
 *
 * Parametres radio a garder IDENTIQUES sur la passerelle :
 *   868 MHz, SF9, BW 125 kHz, CR 4/5, syncword 0x12, CRC actif.
 */
#include <Arduino.h>
#include <SPI.h>
#include <Wire.h>
#include <LoRa.h>
#include <Adafruit_BME280.h>
#include <Adafruit_NeoPixel.h>
#include <ArduinoJson.h>

// ---------- Identite du noeud ----------
static const char* NODE_ID = "ABRI-01";

// ---------- Broches (voir schema de cablage 4.1.2) ----------
#define PIN_LED_DATA 4
#define PIN_SDS_RX   16   // <- TX du SDS011
#define PIN_SDS_TX   17   // -> RX du SDS011
#define LORA_SCK     18
#define LORA_MISO    19
#define LORA_MOSI    23
#define LORA_SS      5
#define LORA_RST     14
#define LORA_DIO0    26

// ---------- Parametres ----------
#define LED_COUNT        30
#define LED_BRIGHTNESS   120          // 0-255 : plafonne pour limiter la conso
#define CYCLE_MS         60000UL      // une mesure par minute
#define SDS_WARMUP_MS    30000UL      // ventilateur allume 30 s avant lecture
#define DOWNLINK_WIN_MS  4000UL       // fenetre d'ecoute apres emission
#define RAIN_HOLD_MS     (20UL * 60UL * 1000UL)
#define LORA_FREQ        868E6
#define LORA_SF          9

// ---------- Seuils sanitaires (a calibrer, voir section 3) ----------
struct RGB { uint8_t r, g, b; };
static const RGB LEVEL_RGB[5] = {
  {  0, 200,   0},   // 0 VERT   : PM2.5 <= 15
  {255, 200,   0},   // 1 JAUNE  : <= 35
  {255, 100,   0},   // 2 ORANGE : <= 55
  {255,   0,   0},   // 3 ROUGE  : <= 150
  {160,   0, 220}    // 4 VIOLET : > 150
};
static const char* LEVEL_NAME[5] = {"VERT", "JAUNE", "ORANGE", "ROUGE", "VIOLET"};

// ---------- Objets et etat ----------
Adafruit_BME280 bme;
Adafruit_NeoPixel strip(LED_COUNT, PIN_LED_DATA, NEO_GRB + NEO_KHZ800);
HardwareSerial sds(2);

enum State { SLEEPING, WARMING };
State    state = SLEEPING;
uint32_t tLastCycleEnd = 0, tWake = 0, seqNo = 0, rainUntil = 0;
float    lastPm25 = 0, lastPm10 = 0, lastAT = NAN;
uint8_t  pmLevel = 0;

// =====================================================================
// Utilitaires de calcul
// =====================================================================
uint8_t pmLevelOf(float pm25) {
  if (pm25 <= 15.0f)  return 0;
  if (pm25 <= 35.0f)  return 1;
  if (pm25 <= 55.0f)  return 2;
  if (pm25 <= 150.0f) return 3;
  return 4;
}

// Temperature ressentie (Steadman simplifiee, sans vent), en degres C
float apparentTemp(float t, float rh) {
  float e = rh / 100.0f * 6.105f * expf(17.27f * t / (237.7f + t));
  return t + 0.33f * e - 4.0f;
}

// =====================================================================
// Animation LED : couleur = air ; pulsation = chaleur ; point bleu = pluie
// =====================================================================
void animate() {
  static uint32_t last = 0;
  uint32_t now = millis();
  if (now - last < 30) return;           // ~33 images/s
  last = now;

  const RGB c = LEVEL_RGB[pmLevel];
  float k = 1.0f;                        // facteur d'intensite
  if (!isnan(lastAT) && lastAT >= 32.0f) {
    float hz = (lastAT >= 38.0f) ? 2.5f : 1.0f;   // danger = pulsation rapide
    k = 0.55f + 0.45f * (0.5f + 0.5f * sinf(2.0f * PI * hz * now / 1000.0f));
  }
  bool rain = (int32_t)(rainUntil - now) > 0;
  int head = (now / 60) % LED_COUNT;

  for (int i = 0; i < LED_COUNT; i++) {
    uint8_t r = c.r * k, g = c.g * k, b = c.b * k;
    if (rain) {
      int d = (i - head + LED_COUNT) % LED_COUNT;   // queue de 4 LED bleues
      if (d < 4) { r = 0; g = 80; b = 255; }
    }
    strip.setPixelColor(i, strip.Color(r, g, b));
  }
  strip.show();
}

void fatal(const char* msg) {            // erreur materielle : magenta clignotant
  Serial.println(msg);
  while (true) {
    strip.fill(strip.Color(200, 0, 120)); strip.show(); delay(400);
    strip.clear(); strip.show(); delay(400);
  }
}

// =====================================================================
// SDS011 : commandes et lecture
// =====================================================================
void sdsSetWork(bool work) {
  // Trame 19 octets : AA B4 06 01 <etat> 10x00 FF FF <chk> AB
  uint8_t cmd[19] = {0xAA, 0xB4, 0x06, 0x01, (uint8_t)(work ? 1 : 0),
                     0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
                     0xFF, 0xFF, 0x00, 0xAB};
  uint16_t sum = 0;
  for (int i = 2; i <= 16; i++) sum += cmd[i];
  cmd[17] = sum & 0xFF;
  sds.write(cmd, 19);
  sds.flush();
}

// Trame de mesure 10 octets : AA C0 pm25L pm25H pm10L pm10H id1 id2 chk AB
// pm = (H*256 + L) / 10 ; chk = somme des octets 2..7 modulo 256
// Moyenne de 5 trames valides (ou moins si le delai expire).
bool readSds(float &pm25, float &pm10, uint32_t timeoutMs) {
  uint32_t t0 = millis();
  float s25 = 0, s10 = 0; int n = 0;
  uint8_t buf[10]; int idx = 0;

  while (millis() - t0 < timeoutMs && n < 5) {
    animate();
    while (sds.available()) {
      uint8_t b = sds.read();
      if (idx == 0 && b != 0xAA) continue;
      if (idx == 1 && b != 0xC0) { idx = (b == 0xAA) ? 1 : 0; buf[0] = 0xAA; continue; }
      buf[idx++] = b;
      if (idx == 10) {
        idx = 0;
        uint8_t chk = 0;
        for (int i = 2; i <= 7; i++) chk += buf[i];
        if (chk == buf[8] && buf[9] == 0xAB) {
          s25 += (buf[2] | (buf[3] << 8)) / 10.0f;
          s10 += (buf[4] | (buf[5] << 8)) / 10.0f;
          n++;
        }
      }
    }
    delay(5);
  }
  if (n == 0) return false;
  pm25 = s25 / n; pm10 = s10 / n;
  return true;
}

// =====================================================================
// LoRa : voie montante (JSON) et voie descendante (alerte pluie)
// =====================================================================
void handleDownlink(const String &s) {
  JsonDocument doc;
  if (deserializeJson(doc, s)) return;                 // JSON invalide : on ignore
  const char* id = doc["id"] | "";
  if (strcmp(id, NODE_ID) != 0) return;                // pas pour nous
  int rain = doc["rain"] | 0;
  rainUntil = rain ? millis() + RAIN_HOLD_MS : 0;
  Serial.printf("[DL] pluie=%d\n", rain);
}
void listenDownlink(uint32_t ms) {
  LoRa.receive();
  uint32_t t0 = millis();
  while (millis() - t0 < ms) {
    animate();
    int sz = LoRa.parsePacket();
    if (sz) {
      String s;
      while (LoRa.available()) s += (char)LoRa.read();
      handleDownlink(s);
    }
  }
  LoRa.idle();
}

void measureAndSend() {
  float p25 = 0, p10 = 0;
  bool okPm = readSds(p25, p10, 8000);
  sdsSetWork(false);                                   // on coupe le ventilateur

  float t = bme.readTemperature();
  float h = bme.readHumidity();
  float p = bme.readPressure() / 100.0f;

  if (okPm) { lastPm25 = p25; lastPm10 = p10; pmLevel = pmLevelOf(p25); }
  lastAT = apparentTemp(t, h);

  JsonDocument doc;
  doc["id"]   = NODE_ID;
  doc["seq"]  = seqNo++;
  doc["pm25"] = roundf(lastPm25 * 10) / 10;
  doc["pm10"] = roundf(lastPm10 * 10) / 10;
  doc["pm_ok"] = okPm;
  doc["t"]    = roundf(t * 10) / 10;
  doc["h"]    = roundf(h * 10) / 10;
  doc["p"]    = roundf(p * 10) / 10;
  doc["at"]   = roundf(lastAT * 10) / 10;
  doc["led"]  = LEVEL_NAME[pmLevel];

  LoRa.beginPacket();
  serializeJson(doc, LoRa);
  LoRa.endPacket();                                    // bloquant jusqu'a fin d'emission

  serializeJson(doc, Serial); Serial.println();
  listenDownlink(DOWNLINK_WIN_MS);
}

// =====================================================================
void setup() {
  Serial.begin(115200);
  strip.begin(); strip.setBrightness(LED_BRIGHTNESS); strip.show();

  Wire.begin(21, 22);
  if (!bme.begin(0x76) && !bme.begin(0x77)) fatal("BME280 introuvable");

  sds.begin(9600, SERIAL_8N1, PIN_SDS_RX, PIN_SDS_TX);
  sdsSetWork(false);

  SPI.begin(LORA_SCK, LORA_MISO, LORA_MOSI, LORA_SS);
  LoRa.setPins(LORA_SS, LORA_RST, LORA_DIO0);
  if (!LoRa.begin(LORA_FREQ)) fatal("LoRa SX1276 introuvable");
  LoRa.setSpreadingFactor(LORA_SF);
  LoRa.setSignalBandwidth(125E3);
  LoRa.setCodingRate4(5);
  LoRa.setSyncWord(0x12);
  LoRa.setTxPower(14);                                 // dBm : a verifier selon reglementation
  LoRa.enableCrc();

  tLastCycleEnd = millis() - (CYCLE_MS - SDS_WARMUP_MS);   // premier cycle immediat
  Serial.println("Noeud pret");
}

void loop() {
  animate();
  uint32_t now = millis();
  if (state == SLEEPING && now - tLastCycleEnd >= CYCLE_MS - SDS_WARMUP_MS) {
    sdsSetWork(true);
    tWake = now;
    state = WARMING;
  } else if (state == WARMING && now - tWake >= SDS_WARMUP_MS) {
    measureAndSend();
    state = SLEEPING;
    tLastCycleEnd = millis();
  }
}
