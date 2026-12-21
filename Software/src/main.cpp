#include <Arduino.h>
#include <Preferences.h>
#include <WiFi.h>
#include <WebServer.h>
#include <esp_random.h>
#include <esp_mac.h>
#ifdef STUDIO_PROD
#include "production.h"
#endif
#include <esp_sleep.h>
#include <driver/gpio.h>
#include "output.h"
#include "config.h"
#include "radio.h"
#include "page.h"

namespace {
constexpr int led = PIN_LED;
Controls keys{{PIN_BUTTON}};
settings_t profile;
Output output;
bool ready = false, radioAwake = false;
bool wifiActive = true, wakeConfigured = false;
WifiWindow wifiWindow;

bool transmit(const uint8_t *frame) {
  if (!ready) ready = radio_init(&profile);
  if (!ready) return false;
  ready = radio_send_frame(frame, TPMS_TX_BYTES);
  radioAwake = ready;
  return ready;
}
Preferences store;
WebServer server(80);
Studio studio;
Indicator indicator;
String ssid, password;
char serialNumber[19];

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
  char json[300];
  snprintf(json, sizeof(json),
           "{\"serial\":\"%s\",\"count\":%u,\"values\":[%u,%u,%u,%u],\"ids\":[\"%06lX\",\"%06lX\",\"%06lX\",\"%06lX\"],\"step\":%u,\"rev\":%lu,\"mode\":\"%s\",\"led\":%u,\"left\":%lu}",
           serialNumber,
           static_cast<unsigned>(WHEEL_COUNT), c.values[0], c.values[1], c.values[2], c.values[3],
           static_cast<unsigned long>(c.ids[0]), static_cast<unsigned long>(c.ids[1]),
           static_cast<unsigned long>(c.ids[2]), static_cast<unsigned long>(c.ids[3]),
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
    keys.armed = false;
    return sendState();
  }
  const uint32_t now = millis();
  studio.tick(now, output.remaining != 0);
  if (server.arg("rev") != String(studio.revision)) return sendState(409);
  if (action == "learn" || action == "sweep") {
    if (!studio.start(action == "learn" ? Mode::Learn : Mode::Sweep, now)) return sendState(409);
  } else if (action == "periodic") {
    if (studio.running()) return sendState(409);
    studio.periodic(now, true);
  } else if (action == "next") {
    if (!studio.next(now)) return sendState(409);
  } else if (action == "save") {
    if (studio.running()) return sendState(409);
    Config draft;
    for (int i = 0; i < WHEEL_COUNT; ++i) {
      draft.values[i] = number(String("p") + i);
      const String id = server.arg(String("id") + i);
      draft.ids[i] = parseId(id.c_str(), id.length());
    }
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

bool loadConfig(bool existingBoard) {
  auto &config = studio.config;
  const size_t size = store.getBytesLength("config");
  if (size == sizeof(config))
    return store.getBytes("config", &config, size) == size && config.valid();

  LegacyConfig legacy;
  if (size != 0 && (size != sizeof(legacy) ||
                    store.getBytes("config", &legacy, size) != size)) return false;
  // Older boards generated IDs from the MAC even before saving any pressures.
  const uint32_t seed = existingBoard || size ? static_cast<uint32_t>(ESP.getEfuseMac() >> 16)
                                             : esp_random();
  config.initialize(legacy, seed);
  return config.valid() && store.putBytes("config", &config, sizeof(config)) == sizeof(config);
}

bool start() {
  uint8_t mac[6];
  if (esp_efuse_mac_get_default(mac) != ESP_OK) return false;
  snprintf(serialNumber, sizeof(serialNumber), "TPSIM-%02X%02X%02X%02X%02X%02X",
           mac[0], mac[1], mac[2], mac[3], mac[4], mac[5]);
#ifdef STUDIO_PROD
  if (!productionReady(serialNumber)) return false;
#else
  Serial.println(serialNumber);
#endif
  if (!store.begin("studio", false)) {
    indicator.setting = Indicator::Startup;
    return false;
  }
  const uint8_t savedLed = store.getUChar("led", Indicator::Normal);
  if (savedLed <= Indicator::Off) indicator.setting = static_cast<Indicator::Setting>(savedLed);
  if (!WiFi.mode(WIFI_AP)) return false;
  ssid = "Studio-" + WiFi.softAPmacAddress().substring(9);
  ssid.replace(":", "");
  password = store.getString("wifi", "");
#ifdef STUDIO_PROD
  // The factory supplied the password before the first boot.
  if (password.length() != 16 || !loadConfig(false)) return false;
#else
  if (!loadConfig(password.length() == 16)) return false;
  if (password.length() != 16) {
    // With Wi-Fi enabled the hardware RNG has a live entropy source.
    constexpr char alphabet[] = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789";
    password = "";
    for (int i = 0; i < 16; ++i) password += alphabet[esp_random() & 31];
    if (store.putString("wifi", password) != 16) return false;
  }
#endif
  if (!WiFi.softAP(ssid.c_str(), password.c_str(), 1, false, 1)) return false;
  studio.revision = esp_random() & 0x7fffffffu;
  settings_defaults(&profile);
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
  wifiWindow.since = millis();
#ifdef STUDIO_S2_MINI
  ready = radio_init(&profile);
  if (!ready) studio.stop(Mode::Fault);
#else
  studio.periodic(wifiWindow.since, true);
#endif
  return true;
}

void serviceWifi() {
  if (!wifiActive) return;
  server.handleClient();
  static uint32_t checked = 0;
  const uint32_t now = millis();
  if (now - checked < 250) return;
  checked = now;
  if (!wifiWindow.expired(now, WiFi.softAPgetStationNum() != 0)) return;
  server.stop();
  if (WiFi.mode(WIFI_OFF)) {
    wifiActive = false;
#ifndef STUDIO_PROD
    Serial.println("Studio: Wi-Fi off");
#endif
  } else {
    wifiWindow.since = now;
    server.begin();
  }
}

void rest(uint32_t now) {
  const uint32_t ms = sleepBudget(studio, keys, indicator, wifiActive, output.remaining != 0,
                                  now, profile.normal_interval_s * 1000u);
  if (ms < 10 || !wakeConfigured) return;
  if (radioAwake) {
    radio_standby();
    radioAwake = false;
  }
  if (esp_sleep_enable_timer_wakeup(ms * 1000ULL) != ESP_OK) return;
  const auto pin = static_cast<gpio_num_t>(keys.next.pin);
  if (gpio_wakeup_enable(pin, GPIO_INTR_LOW_LEVEL) != ESP_OK) return;
  if (digitalRead(keys.next.pin)) esp_light_sleep_start();
  gpio_wakeup_disable(pin);
}
}  // namespace

void setup() {
  pinMode(PIN_CC1101_CS, OUTPUT);
  digitalWrite(PIN_CC1101_CS, HIGH);
  pinMode(keys.next.pin, INPUT_PULLUP);
  pinMode(led, OUTPUT);
  digitalWrite(led, LOW);
#ifndef STUDIO_PROD
  Serial.begin(115200);
#endif
#ifndef STUDIO_S2_MINI
  wakeConfigured = esp_sleep_enable_gpio_wakeup() == ESP_OK;
#endif  // Keep native USB CDC available on the S2 Mini.
  if (!start()) {
    WiFi.mode(WIFI_OFF);
    for (;;) {
#ifndef STUDIO_PROD
      Serial.println("Studio: startup failed");
#endif
      digitalWrite(led, indicator.enabled(millis()));
      delay(1000);
    }
  }
}

void loop() {
  serviceWifi();
#ifndef STUDIO_PROD
  if (Serial.available() && Serial.read() == '?' && !digitalRead(keys.next.pin))
    Serial.printf("%s  WPA: %s  http://192.168.4.1/\n", ssid.c_str(), password.c_str());
#endif
  const uint32_t now = millis();
  studio.tick(now, output.remaining != 0);
  if (keys.update(studio, !digitalRead(keys.next.pin), now)) {
    if (setIndicator(indicator.toggled()))
      indicator.confirm(millis());
#ifndef STUDIO_PROD
    else
      Serial.println("Studio: LED setting save failed");
#endif
  }
  output.service(studio, profile, now, transmit);
  const uint32_t after = millis();
  digitalWrite(led, indicator.level(studio, after));
  rest(after);
  delay(2);
}
