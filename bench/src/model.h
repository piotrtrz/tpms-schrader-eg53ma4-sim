#pragma once
#include <stdint.h>
#include "../../src/settings.h"

struct LegacyConfig {
  uint16_t reserved = WHEEL_COUNT;
  uint16_t values[WHEEL_COUNT] = {260, 260, 260, 260};
};

struct Config {
  uint32_t ids[WHEEL_COUNT]{};
  uint16_t values[WHEEL_COUNT] = {260, 260, 260, 260};

  void initialize(const LegacyConfig &saved, uint32_t seed) {
    settings_t generated{};
    settings_generate_ids(&generated, seed);
    for (unsigned i = 0; i < WHEEL_COUNT; ++i) {
      ids[i] = generated.wheels[i].id;
      values[i] = saved.values[i];
    }
  }
  bool valid() const {
    for (unsigned i = 0; i < WHEEL_COUNT; ++i) {
      if (values[i] > 500 || !settings_valid_id(ids[i])) return false;
      for (unsigned j = 0; j < i; ++j)
        if (ids[i] == ids[j]) return false;
    }
    return true;
  }
};

inline uint32_t parseId(const char *text, size_t length) {
  if (length != 6) return 0;
  uint32_t id = 0;
  for (size_t i = 0; i < length; ++i) {
    const char c = text[i];
    id <<= 4;
    if (c >= '0' && c <= '9') id |= c - '0';
    else if (c >= 'A' && c <= 'F') id |= c - 'A' + 10;
    else if (c >= 'a' && c <= 'f') id |= c - 'a' + 10;
    else return 0;
  }
  return id;
}

enum class Mode { Idle, Learn, Sweep, Done, Timeout, Fault, Periodic };
struct Studio {
  static constexpr uint32_t learnMs = 60000;
  static constexpr uint32_t sweepStepMs = 6000;
  Config config;
  uint32_t revision = 1, started = 0, last = 0;
  unsigned step = 0;
  Mode mode = Mode::Idle;
  bool firstSetDue = false;

  bool running() const { return mode == Mode::Learn || mode == Mode::Sweep || mode == Mode::Periodic; }
  void stop(Mode reason = Mode::Idle) {
    step = 0;
    mode = reason;
    ++revision;
  }
  void advance(uint32_t now) {
    if (step == WHEEL_COUNT) return stop(Mode::Done);
    ++step;
    last = now;
    ++revision;
  }
  void periodic(uint32_t now, bool immediate) {
    mode = Mode::Periodic;
    step = 0;
    last = now;
    firstSetDue = immediate;
    ++revision;
  }
  bool start(Mode requested, uint32_t now, bool restart = false) {
    if (running() && !restart) return false;
    if (requested != Mode::Learn && requested != Mode::Sweep) return false;
    mode = requested;
    step = 0;
    started = now;
    advance(now);
    return true;
  }
  bool next(uint32_t now) {
    if (mode != Mode::Learn) return false;
    if (now - started >= learnMs) {
      stop(Mode::Timeout);
      return false;
    }
    if (step < WHEEL_COUNT) {
      advance(now);
    } else {
      periodic(now, false);
    }
    return true;
  }
  void tick(uint32_t now, bool sending = false) {
    if (mode == Mode::Learn && now - started >= learnMs) stop(Mode::Timeout);
    if (mode == Mode::Sweep && !sending && now - last >= sweepStepMs) advance(now);
  }
  uint32_t secondsLeft(uint32_t now, uint32_t periodMs) const {
    const uint32_t duration = mode == Mode::Learn ? learnMs :
                              mode == Mode::Periodic ? periodMs : 0;
    const uint32_t elapsed = now - (mode == Mode::Learn ? started : last);
    return elapsed >= duration ? 0 : (duration - elapsed + 999) / 1000;
  }
};

// Independent of the radio step revision. Changing LED preferences must
// never replay a burst, even during an automatic sweep.
struct Indicator {
  static constexpr uint32_t blinkPeriod = 2400, pulse = 60;
  enum Setting : uint8_t { Normal, Startup, Off };
  Setting setting = Normal;
  bool startupOver = false;
  unsigned flashes = 0;
  uint32_t confirmedAt = 0;

  Setting toggled() const { return setting == Normal ? Startup : Normal; }
  void confirm(uint32_t now) {
    confirmedAt = now;
    flashes = setting == Startup ? 2 : 3;
  }

  bool enabled(uint32_t now) {
    // Latch the end of startup, including while another setting is selected.
    if (now >= 30000) startupOver = true;
    return setting == Normal || (setting == Startup && !startupOver);
  }
  bool level(const Studio &s, uint32_t now) {
    const bool show = enabled(now);
    if (flashes) {
      const uint32_t elapsed = now - confirmedAt;
      if (elapsed < flashes * 300 + 500)
        return elapsed >= 150 && elapsed < flashes * 300 && elapsed % 300 >= 150;
      flashes = 0;
    }
    if (!show) return false;
    const unsigned t = (now - s.last) % blinkPeriod;
    return s.mode == Mode::Fault ||
           (s.step ? t < s.step * 350 && t % 350 < 140 : t < pulse);
  }
};

struct Button {
  uint8_t pin;
  bool raw = false, stable = false;
  uint32_t since = 0;
  bool changed(bool down, uint32_t now) {
    if (down != raw) {
      raw = down;
      since = now;
    }
    if (raw == stable || now - since < 35) return false;
    stable = down;
    return true;
  }
};

struct Controls {
  Button next;
  uint32_t keyStart = 0, keyRev = 0, firstClick = 0, clickRev = 0;
  unsigned clicks = 0;
  bool released = false, armed = false;

  // Return true only on the fifth short click. The caller persists the LED
  // setting before acknowledging it. Never reuse the release of a long hold.
  bool update(Studio &s, bool down, uint32_t now) {
    if (!down) released = true;
    const bool changed = next.changed(down, now);
    if (changed && next.stable) {
      keyStart = next.since;
      keyRev = s.revision;
      armed = released;
    }
    if (!armed) return false;
    // The debounce delay on release must not turn a 4.99 s press into 5 s.
    const uint32_t held = (down ? now : next.since) - keyStart;
    if (held >= 5000) {
      armed = false;
      clicks = 0;
      s.start(Mode::Learn, now, true);
    } else if (changed && !next.stable) {
      armed = false;
      if (keyRev != s.revision || held >= 1500) {
        clicks = 0;
      } else if (s.mode == Mode::Learn) {
        clicks = 0;
        s.next(now);
      } else if (s.mode != Mode::Sweep) {
        if (!clicks || clickRev != s.revision || next.since - firstClick > 5000) {
          firstClick = keyStart;
          clickRev = s.revision;
          clicks = 0;
        }
        if (++clicks == 5) {
          clicks = 0;
          return true;
        }
      }
    }
    return false;
  }
};

struct WifiWindow {
  static constexpr uint32_t timeout = 120000;
  uint32_t since = 0;
  bool connected = false;

  bool expired(uint32_t now, bool client) {
    if (connected && !client) since = now;
    connected = client;
    return !client && now - since >= timeout;
  }
};

// Stay awake for interactive steps, debounce, LED pulses and complete bursts.
// Only the timer and the active-low NEXT input are needed between events.
inline uint32_t sleepBudget(const Studio &s, const Controls &keys, const Indicator &led,
                            bool wifi, bool sending, uint32_t now, uint32_t period) {
  if (wifi || sending || keys.next.raw || keys.next.stable || led.flashes ||
      s.mode == Mode::Learn || s.mode == Mode::Sweep || s.mode == Mode::Fault) return 0;
  uint32_t budget = period;
  const uint32_t elapsed = now - s.last;
  if (s.mode == Mode::Periodic) {
    if (s.firstSetDue || elapsed >= period) return 0;
    budget -= elapsed;
  }
  if (led.setting == Indicator::Normal || (led.setting == Indicator::Startup && !led.startupOver)) {
    const uint32_t phase = elapsed % Indicator::blinkPeriod;
    if (phase < Indicator::pulse) return 0;
    const uint32_t untilBlink = Indicator::blinkPeriod - phase;
    if (untilBlink < budget) budget = untilBlink;
  }
  return budget;
}
