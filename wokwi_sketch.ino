#include <Wire.h>
#include <WiFi.h>
#include <HTTPClient.h>
#include <LiquidCrystal_I2C.h>
#include <OneWire.h>
#include <DallasTemperature.h>
#include <ESP32Servo.h>

LiquidCrystal_I2C lcd(0x27, 20, 4);

// ---- Wokwi Wi-Fi -> Streamlit Live Telemetry Relay ----
const char* WIFI_SSID = "Wokwi-GUEST";
const char* WIFI_PASS = "";
// Must match the Wokwi Stream Topic in your Streamlit dashboard (app.py)
const char* WOKWI_TELEMETRY_URL = "http://ntfy.sh/agroblend-ec-482443763290363905";

// ---- Analog Sensors (Strictly ADC1) ----
const int PIN_EC_RAIN    = 35;  // pot2: Source A (Rainwater / Fresh)
const int PIN_EC_BORE1   = 34;  // pot1: Source B (Borewell 1)
const int PIN_EC_BORE2   = 32;  // pot3: Source C (Borewell 2)
const int PIN_MIX_DRIFT  = 33;  // pot4: Post-mix chamber fault knob

// ---- Digital Sensors & Controls ----
const int PIN_TEMP_1WIRE = 4;   // DS18B20
const int PIN_US_TRIG    = 16;  // HC-SR04 TRIG
const int PIN_US_ECHO    = 17;  // HC-SR04 ECHO
const int PIN_BTN_CROP   = 14;  // Blue button: Cycle Crop
const int PIN_BTN_STAGE  = 5;   // Yellow button: Cycle Growth Stage
const int PIN_SW_ESTOP   = 36;  // VP slide switch: Emergency Stop (HIGH=LOCK)
const int PIN_SW_NET     = 39;  // VN slide switch: 0=WiFi JSON, 1=Offline LoRa

// ---- Actuators & Indicators ----
const int PIN_SERVO_LOW  = 18;  // Proportional Low-EC Valve (0-180 deg)
const int PIN_SERVO_HIGH = 19;  // Proportional High-EC Valve (0-180 deg)
const int PIN_PUMP_RELAY = 23;  // Main Irrigation Pump Relay
const int SALINE_VALVE   = 25;  // Green LED
const int FRESH_VALVE    = 26;  // Blue LED
const int ALERT_LED      = 27;  // Red LED
const int LORA_TX_LED    = 2;   // Yellow LED (LoRa RF packet TX)
const int BUZZER_PIN     = 13;  // Piezo Buzzer

OneWire oneWire(PIN_TEMP_1WIRE);
DallasTemperature tempSensor(&oneWire);
Servo srvLow, srvHigh;

const unsigned long CYCLE_MS = 10000;
unsigned long lastUpdate = 0;
unsigned long lastCloudPost = 0;
unsigned long lastAlarmBeep = 0;
unsigned long lastBtnTime = 0;
bool prevLocked = false;
uint16_t loraSeq = 0;

float prevSentEC[3] = { -1.0, -1.0, -1.0 };
int prevSentCrop = -1;
int prevSentStage = -1;

struct CropProfile {
  const char* name;
  float stageTargetEC[4];
  float maxPermittedEC;
};

CropProfile crops[] = {
  { "Rice",    { 1.5, 2.0, 1.8, 2.2 }, 2.6 },
  { "Coconut", { 1.0, 1.5, 1.8, 2.0 }, 2.6 },
  { "Banana",  { 0.7, 0.8, 0.8, 0.9 }, 1.0 },
  { "Tomato",  { 1.2, 1.7, 1.9, 2.1 }, 2.3 },
  { "Custom",  { 1.5, 1.5, 1.5, 1.5 }, 2.0 }
};
const char* stageNames[4] = { "Seed", "Veg", "Flow", "Mat" };

int selectedCrop  = 3;     // Tomato
int selectedStage = 1;     // Veg
float totalVolume = 10.0;
float toleranceEC = 0.15;

void printLcdLine(int row, const char* text) {
  char buf[21];
  snprintf(buf, sizeof(buf), "%-20.20s", text);
  lcd.setCursor(0, row);
  lcd.print(buf);
}

void handleButtonsAndSerial() {
  // Physical buttons (debounced)
  if (millis() - lastBtnTime > 250) {
    if (digitalRead(PIN_BTN_CROP) == LOW) {
      selectedCrop = (selectedCrop + 1) % 5;
      lastBtnTime = millis();
      tone(BUZZER_PIN, 1800, 40);
    } else if (digitalRead(PIN_BTN_STAGE) == LOW) {
      selectedStage = (selectedStage + 1) % 4;
      lastBtnTime = millis();
      tone(BUZZER_PIN, 2100, 40);
    }
  }

  // Serial commands (still supported for custom crop / dashboard triggers)
  if (!Serial.available()) return;
  String cmd = Serial.readStringUntil('\n');
  cmd.trim();
  if      (cmd == "1") selectedCrop = 0;
  else if (cmd == "2") selectedCrop = 1;
  else if (cmd == "3") selectedCrop = 2;
  else if (cmd == "4") selectedCrop = 3;
  else if (cmd == "5") selectedCrop = 4;
  else if (cmd.equalsIgnoreCase("S")) selectedStage = 0;
  else if (cmd.equalsIgnoreCase("V")) selectedStage = 1;
  else if (cmd.equalsIgnoreCase("L")) selectedStage = 2;
  else if (cmd.equalsIgnoreCase("M")) selectedStage = 3;
  else if (cmd.startsWith("C:") || cmd.startsWith("c:")) {
    int comma = cmd.indexOf(',');
    if (comma > 2) {
      float t = cmd.substring(2, comma).toFloat();
      float m = cmd.substring(comma + 1).toFloat();
      if (t > 0 && m >= t) {
        selectedCrop = 4;
        for (int i = 0; i < 4; i++) crops[4].stageTargetEC[i] = t;
        crops[4].maxPermittedEC = m;
      }
    }
  }
}

float readFreshTankLiters() {
  digitalWrite(PIN_US_TRIG, LOW);
  delayMicroseconds(2);
  digitalWrite(PIN_US_TRIG, HIGH);
  delayMicroseconds(10);
  digitalWrite(PIN_US_TRIG, LOW);
  long duration = pulseIn(PIN_US_ECHO, HIGH, 25000);
  if (duration == 0) return 0.0;
  float distCm = duration * 0.034 / 2.0;
  return (200.0 - constrain(distCm, 2.0, 200.0)) / 198.0 * 100.0;
}

float readCompensatedEC(int pin, float tempC) {
  float rawEC = (analogRead(pin) / 4095.0) * 10.0;
  float noise = random(-15, 16) / 1000.0;
  float factor = max(0.2f, 1.0f + 0.02f * (tempC - 25.0f));
  return constrain((rawEC / factor) + noise, 0.0, 10.0);
}

void postTelemetryToDashboard(const char* jsonPayload) {
  if (WiFi.status() != WL_CONNECTED) return;
  HTTPClient http;
  http.setTimeout(1500);
  http.begin(WOKWI_TELEMETRY_URL);
  http.addHeader("Content-Type", "application/json");
  int code = http.POST(jsonPayload);
  http.end();
  if (code <= 0) {
    Serial.printf("{\"warn\":\"cloud_post_failed\",\"code\":%d}\n", code);
  }
}

void setup() {
  Serial.begin(115200);
  pinMode(SALINE_VALVE, OUTPUT);
  pinMode(FRESH_VALVE, OUTPUT);
  pinMode(ALERT_LED, OUTPUT);
  pinMode(LORA_TX_LED, OUTPUT);
  pinMode(PIN_PUMP_RELAY, OUTPUT);
  pinMode(BUZZER_PIN, OUTPUT);
  pinMode(PIN_US_TRIG, OUTPUT);
  pinMode(PIN_US_ECHO, INPUT);
  pinMode(PIN_BTN_CROP, INPUT_PULLUP);
  pinMode(PIN_BTN_STAGE, INPUT_PULLUP);
  pinMode(PIN_SW_ESTOP, INPUT);
  pinMode(PIN_SW_NET, INPUT);

  // Reserve timers 0 & 1 for servos so tone() uses timers 2/3 cleanly
  ESP32PWM::allocateTimer(0);
  ESP32PWM::allocateTimer(1);
  srvLow.setPeriodHertz(50);
  srvHigh.setPeriodHertz(50);
  srvLow.attach(PIN_SERVO_LOW, 500, 2400);
  srvHigh.attach(PIN_SERVO_HIGH, 500, 2400);
  srvLow.write(0);
  srvHigh.write(0);

  Wire.begin(21, 22);
  lcd.init();
  lcd.backlight();
  tempSensor.begin();

  printLcdLine(0, "AgroBlend AI Ready");
  printLcdLine(1, "Connecting WiFi...");

  WiFi.begin(WIFI_SSID, WIFI_PASS, 6);
  unsigned long wifiStart = millis();
  while (WiFi.status() != WL_CONNECTED && millis() - wifiStart < 5000) {
    delay(200);
  }
  printLcdLine(1, (WiFi.status() == WL_CONNECTED) ? "WiFi Sync Online" : "Valves & Pump Armed");

  tone(BUZZER_PIN, 1500, 100);
  delay(300);
  randomSeed(analogRead(PIN_EC_BORE1));
}

void loop() {
  handleButtonsAndSerial();

  bool estopActive  = (digitalRead(PIN_SW_ESTOP) == HIGH);
  bool loraOffline  = (digitalRead(PIN_SW_NET) == HIGH);

  tempSensor.requestTemperatures();
  float waterTempC = tempSensor.getTempCByIndex(0);
  if (waterTempC == DEVICE_DISCONNECTED_C || waterTempC < -10.0) waterTempC = 25.0;
  float tankRainLiters = readFreshTankLiters();

  const char* srcNames[3] = { "Rain", "Bore1", "Bore2" };
  float srcEC[3] = {
    readCompensatedEC(PIN_EC_RAIN, waterTempC),
    readCompensatedEC(PIN_EC_BORE1, waterTempC),
    readCompensatedEC(PIN_EC_BORE2, waterTempC)
  };
  float srcAvail[3] = { tankRainLiters, 100.0, 100.0 };

  CropProfile crop = crops[selectedCrop];
  float targetEC = crop.stageTargetEC[selectedStage];

  bool found = false;
  int bestLow = 0, bestHigh = 1;
  float bestFracHigh = 0.0, minRainUsed = 9999.0, bestSecSalt = 9999.0;

  if (!estopActive) {
    for (int i = 0; i < 3; i++) {
      if (srcEC[i] <= targetEC && srcEC[i] <= crop.maxPermittedEC && srcAvail[i] >= totalVolume) {
        float rainUsed = (i == 0) ? totalVolume : 0.0;
        if (!found || rainUsed < minRainUsed) {
          found = true; bestLow = i; bestHigh = i; bestFracHigh = 0.0;
          minRainUsed = rainUsed; bestSecSalt = srcEC[i];
        }
      }
    }
    for (int i = 0; i < 3; i++) {
      for (int j = 0; j < 3; j++) {
        if (i == j) continue;
        if (srcEC[i] <= targetEC && srcEC[j] > targetEC && (srcEC[j] - srcEC[i]) >= 0.10 && srcEC[j] <= 8.5) {
          float xH = constrain((targetEC - srcEC[i]) / (srcEC[j] - srcEC[i]), 0.0, 1.0);
          float vH = xH * totalVolume, vL = (1.0 - xH) * totalVolume;
          if (srcAvail[i] < vL || srcAvail[j] < vH) continue;
          float rainUsed = (i == 0) ? vL : ((j == 0) ? vH : 0.0);
          if (!found || rainUsed < minRainUsed - 0.01 ||
              (fabs(rainUsed - minRainUsed) <= 0.01 && srcEC[j] < bestSecSalt)) {
            found = true; bestLow = i; bestHigh = j; bestFracHigh = xH;
            minRainUsed = rainUsed; bestSecSalt = srcEC[j];
          }
        }
      }
    }
  }

  bool locked = false;
  const char* shortStatus = "OK";
  String lockReason = "NONE";
  float vLow = 0.0, vHigh = 0.0, measuredFinalEC = 0.0, freshSavedPct = 0.0;

  if (estopActive) {
    locked = true;
    shortStatus = "LOCK: E-STOP ACTIVE";
    lockReason = "MANUAL_ESTOP";
  } else if (!found) {
    locked = true;
    if (tankRainLiters < 1.0 && srcEC[1] > targetEC && srcEC[2] > targetEC) {
      shortStatus = "LOCK: RAIN TANK LOW";
      lockReason = "INSUFFICIENT_FRESHWATER";
    } else if (srcEC[0] > crop.maxPermittedEC && srcEC[1] > crop.maxPermittedEC && srcEC[2] > crop.maxPermittedEC) {
      shortStatus = "LOCK: ALL > MAX EC";
      lockReason = "ALL_SOURCES_EXCEED_MAX";
    } else {
      shortStatus = "LOCK: NO SAFE BLEND";
      lockReason = "UNSAFE_OR_EXTREME_EC";
    }
  } else {
    vHigh = bestFracHigh * totalVolume;
    vLow  = (1.0 - bestFracHigh) * totalVolume;
    freshSavedPct = (1.0 - (minRainUsed / totalVolume)) * 100.0;

    float expectedEC = (srcEC[bestLow] * vLow + srcEC[bestHigh] * vHigh) / totalVolume;
    float potFault = (analogRead(PIN_MIX_DRIFT) / 4095.0) * 0.80;
    if (potFault < 0.04) potFault = 0.0;
    measuredFinalEC = expectedEC + potFault + (random(-20, 21) / 1000.0);

    if (fabs(measuredFinalEC - targetEC) <= toleranceEC && measuredFinalEC <= crop.maxPermittedEC) {
      shortStatus = (bestLow == bestHigh) ? "OK: DIRECT PUMP ON" : "OK: BLEND PUMP ON";
    } else {
      locked = true;
      shortStatus = "LOCK: MIX VERIFY ERR";
      lockReason = "POST_MIX_OUT_OF_TOLERANCE";
    }
  }

  // ---- Actuators: Proportional Servos + Pump Relay + LEDs + Buzzer ----
  int degLow = 0, degHigh = 0;
  if (locked) {
    srvLow.write(0);
    srvHigh.write(0);
    digitalWrite(PIN_PUMP_RELAY, LOW);
    digitalWrite(SALINE_VALVE, LOW);
    digitalWrite(FRESH_VALVE, LOW);
    digitalWrite(ALERT_LED, HIGH);
    if (!prevLocked || millis() - lastAlarmBeep > 5000) {
      tone(BUZZER_PIN, 1100, 180);
      lastAlarmBeep = millis();
    }
  } else {
    degLow  = (bestLow == bestHigh) ? 180 : (int)round((1.0 - bestFracHigh) * 180.0);
    degHigh = (bestLow == bestHigh) ? 0   : (int)round(bestFracHigh * 180.0);
    srvLow.write(degLow);
    srvHigh.write(degHigh);
    digitalWrite(PIN_PUMP_RELAY, HIGH);

    unsigned long phase = millis() % CYCLE_MS;
    bool highOn = (bestLow != bestHigh) && (phase < (unsigned long)(bestFracHigh * CYCLE_MS));
    digitalWrite(SALINE_VALVE, highOn ? HIGH : LOW);
    digitalWrite(FRESH_VALVE, highOn ? LOW : HIGH);
    digitalWrite(ALERT_LED, LOW);
  }
  prevLocked = locked;

  // ---- LCD + Telemetry (Wi-Fi JSON + Live Dashboard Push vs Offline LoRa Packet) ----
  if (millis() - lastUpdate > 1000) {
    lastUpdate = millis();

    char line[25];
    snprintf(line, sizeof(line), "%s[%s] %s", crop.name, stageNames[selectedStage], loraOffline ? "LoRa" : "WiFi");
    printLcdLine(0, line);

    if (found) {
      snprintf(line, sizeof(line), "%s+%s T:%.1f F:%.2f", srcNames[bestLow], srcNames[bestHigh], targetEC, measuredFinalEC);
    } else {
      snprintf(line, sizeof(line), "R:%.1f B1:%.1f B2:%.1f", srcEC[0], srcEC[1], srcEC[2]);
    }
    printLcdLine(1, line);

    snprintf(line, sizeof(line), "V:%d/%d Sv:%d%% %.0fL", degLow, degHigh, (int)round(freshSavedPct), tankRainLiters);
    printLcdLine(2, line);
    printLcdLine(3, shortStatus);

    if (loraOffline) {
      digitalWrite(LORA_TX_LED, HIGH);
      loraSeq++;
      Serial.printf("LORA_TX|SEQ:%u|SF7|RSSI:-84|CROP:%s|STG:%s|TGT:%.2f|FIN:%.2f|SAVE:%.0f%%|PUMP:%d|LOCK:%s\n",
                    loraSeq, crop.name, stageNames[selectedStage], targetEC, measuredFinalEC,
                    freshSavedPct, locked ? 0 : 1, lockReason.c_str());
      delay(80);
      digitalWrite(LORA_TX_LED, LOW);
    } else {
      char jsonBuf[384];
      snprintf(
        jsonBuf, sizeof(jsonBuf),
        "{\"mode\":\"WIFI\",\"crop\":\"%s\",\"stage\":\"%s\",\"targetEC\":%.2f,\"maxEC\":%.2f,"
        "\"tempC\":%.1f,\"rainL\":%.1f,\"ec\":[%.2f,%.2f,%.2f],\"srcL\":\"%s\",\"srcH\":\"%s\","
        "\"vLow\":%.2f,\"vHigh\":%.2f,\"degLow\":%d,\"degHigh\":%d,\"finalEC\":%.2f,"
        "\"freshSaved\":%.1f,\"pump\":%s,\"locked\":%s,\"reason\":\"%s\"}",
        crop.name, stageNames[selectedStage], targetEC, crop.maxPermittedEC,
        waterTempC, tankRainLiters, srcEC[0], srcEC[1], srcEC[2],
        srcNames[bestLow], srcNames[bestHigh], vLow, vHigh, degLow, degHigh,
        measuredFinalEC, freshSavedPct, locked ? "false" : "true",
        locked ? "true" : "false", lockReason.c_str()
      );
      Serial.println(jsonBuf);

      bool changed =
        fabs(srcEC[0] - prevSentEC[0]) >= 0.05 ||
        fabs(srcEC[1] - prevSentEC[1]) >= 0.05 ||
        fabs(srcEC[2] - prevSentEC[2]) >= 0.05 ||
        selectedCrop != prevSentCrop ||
        selectedStage != prevSentStage;

      if ((changed && millis() - lastCloudPost > 1200) || (millis() - lastCloudPost > 4000)) {
        postTelemetryToDashboard(jsonBuf);
        lastCloudPost = millis();
        prevSentEC[0] = srcEC[0];
        prevSentEC[1] = srcEC[1];
        prevSentEC[2] = srcEC[2];
        prevSentCrop = selectedCrop;
        prevSentStage = selectedStage;
      }
    }
  }
  delay(40);
}
