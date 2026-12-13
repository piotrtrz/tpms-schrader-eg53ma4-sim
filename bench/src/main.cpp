#include <Arduino.h>
#include <Preferences.h>
#include <WiFi.h>
#include <WebServer.h>
#include <esp_random.h>
#include "output.h"
#include "../../src/config.h"
#include "../../src/radio.h"
#include "page.h"

namespace {
constexpr int led = PIN_LED;
Controls keys{{PIN_BUTTON}};
settings_t profile;
Output output;
bool ready = false;

bool transmit(const uint8_t *frame) {
  if (!ready) ready = radio_init(&profile);
  if (!ready) return false;
  ready = radio_send_frame(frame, TPMS_TX_BYTES);
  return ready;
}
Preferences store;
WebServer server(80);
Studio studio;
Indicator indicator;
String ssid, password;

bool setIndicator(Indicator::Setting setting) {
  if (setting == indicator.setting) return true;
  if (store.putUChar("led", setting) != 1) return false;
  indicator.setting = setting;
  indicator.flashes = 0;
  digitalWrite(led, indicator.level(studio, millis()));
  return true;
}

void sendState(int status = 200) {
  const auto &c = studio.config;
  static const char *names[] = {"idle", "learn", "sweep", "done", "timeout", "fault", "periodic"};
  const auto left = studio.secondsLeft(millis(), profile.normal_interval_s * 1000u);
  char json[192];
  snprintf(json, sizeof(json),
           "{\"count\":%u,\"values\":[%u,%u,%u,%u],\"step\":%u,\"rev\":%lu,\"mode\":\"%s\",\"led\":%u,\"left\":%lu}",
           static_cast<unsigned>(WHEEL_COUNT), c.values[0], c.values[1], c.values[2], c.values[3],
           studio.step, static_cast<unsigned long>(studio.revision),
           names[static_cast<unsigned>(studio.mode)], static_cast<unsigned>(indicator.setting),
           static_cast<unsigned long>(left));
  server.sendHeader("Cache-Control", "no-store");
  server.send(status, "application/json", json);
}

uint16_t number(const String &name) {
  String value = server.arg(name);
  if (!value.length() || value.length() > 3) return UINT16_MAX;
  for (char c : value)
    if (c < '0' || c > '9') return UINT16_MAX;
  return value.toInt();
}

void change() {
  // Reject cross-origin forms and stale writes from other screens.
  if (server.header("X-Studio") != "1" || server.hostHeader() != "192.168.4.1")
    return server.send(403);
  const String action = server.arg("action");
  if (action == "led") {
    const uint16_t value = number("led");
    if (value > Indicator::Off) return sendState(400);
    if (!setIndicator(static_cast<Indicator::Setting>(value))) return sendState(500);
    return sendState();
  }
  if (action == "stop") {
    studio.stop();
    return sendState();
  }
  const uint32_t now = millis();
  studio.tick(now, output.remaining != 0);
  if (server.arg("rev") != String(studio.revision)) return sendState(409);
  if (action == "learn" || action == "sweep") {
    if (!studio.start(action == "learn" ? Mode::Learn : Mode::Sweep, now)) return sendState(409);
  } else if (action == "next") {
    if (!studio.next(now)) return sendState(409);
  } else if (action == "save") {
    if (studio.running()) return sendState(409);
    Config draft;
    for (int i = 0; i < WHEEL_COUNT; ++i) draft.values[i] = number(String("p") + i);
    if (!draft.valid()) return server.send(400);
    if (store.putBytes("config", &draft, sizeof(draft)) != sizeof(draft))
      return server.send(500);
    studio.config = draft;
    studio.stop();
  } else {
    return server.send(400);
  }
  sendState();
}

bool start() {
  if (!store.begin("studio", false)) {
    indicator.setting = Indicator::Startup;
    return false;
  }
  const uint8_t savedLed = store.getUChar("led", Indicator::Normal);
  if (savedLed <= Indicator::Off) indicator.setting = static_cast<Indicator::Setting>(savedLed);
  Config saved;
  if (store.getBytesLength("config") == sizeof(saved) &&
      store.getBytes("config", &saved, sizeof(saved)) == sizeof(saved) && saved.valid())
    studio.config = saved;
  if (!WiFi.mode(WIFI_AP)) return false;
  ssid = "Studio-" + WiFi.softAPmacAddress().substring(9);
  ssid.replace(":", "");
  password = store.getString("wifi", "");
  if (password.length() != 16) {
    // With Wi-Fi enabled the hardware RNG has a live entropy source.
    constexpr char alphabet[] = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789";
    password = "";
    for (int i = 0; i < 16; ++i) password += alphabet[esp_random() & 31];
    if (store.putString("wifi", password) != 16) return false;
  }
  if (!WiFi.softAP(ssid.c_str(), password.c_str(), 1, false, 1)) return false;
  studio.revision = esp_random() & 0x7fffffffu;
  settings_defaults(&profile);
  // Stable synthetic bench IDs, independent of the original prototype's IDs.
  settings_generate_ids(&profile, static_cast<uint32_t>(ESP.getEfuseMac() >> 16));
  const char *headers[] = {"X-Studio"};
  server.collectHeaders(headers, 1);
  server.on("/", HTTP_GET, [] {
    server.sendHeader("Cache-Control", "no-store");
    server.sendHeader("X-Frame-Options", "DENY");
    server.send_P(200, "text/html; charset=utf-8", page);
  });
  server.on("/api/state", HTTP_GET, [] { sendState(); });
  server.on("/api/state", HTTP_POST, change);
  server.begin();
  return true;
}
}  // namespace

void setup() {
  pinMode(PIN_CC1101_CS, OUTPUT);
  digitalWrite(PIN_CC1101_CS, HIGH);
  pinMode(keys.next.pin, INPUT_PULLUP);
  pinMode(led, OUTPUT);
  digitalWrite(led, LOW);
  Serial.begin(115200);
  if (!start()) {
    WiFi.mode(WIFI_OFF);
    for (;;) {
      Serial.println("Studio: startup failed");
      digitalWrite(led, indicator.enabled(millis()));
      delay(1000);
    }
  }
}

void loop() {
  server.handleClient();
  if (Serial.available() && Serial.read() == '?')
    Serial.printf("%s  WPA: %s  http://192.168.4.1/\n", ssid.c_str(), password.c_str());
  const uint32_t now = millis();
  studio.tick(now, output.remaining != 0);
  if (keys.update(studio, !digitalRead(keys.next.pin), now)) {
    if (setIndicator(indicator.toggled()))
      indicator.confirm(millis());
    else
      Serial.println("Studio: LED setting save failed");
  }
  output.service(studio, profile, now, transmit);
  digitalWrite(led, indicator.level(studio, millis()));
  delay(2);
}
