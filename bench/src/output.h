#pragma once
#include "model.h"
#include "../../src/tpms_frame.h"
#include "../../src/settings.h"

struct Output {
  uint32_t revision = 0, sentAt = 0, burstAt = 0;
  unsigned remaining = 0, wheel = 0;
  uint8_t frame[TPMS_TX_BYTES]{};

  template<class Sender>
  void service(Studio &s, const settings_t &profile, uint32_t now, Sender send) {
    if (!s.running()) {
      remaining = 0;
      return;
    }
    if (!profile.burst_frames) return s.stop(Mode::Fault);
    const bool periodic = s.mode == Mode::Periodic;
    if (revision != s.revision) {
      revision = s.revision;
      remaining = 0;
      if (periodic && !s.firstSetDue) return;
      if (periodic) {
        s.firstSetDue = false;
        s.last = now;
      }
    } else if (remaining) {
      if (now - sentAt < profile.frame_gap_ms) return;
    } else if (periodic) {
      if (now - s.last < profile.normal_interval_s * 1000u) return;
      s.last = now;
    } else if (s.mode != Mode::Learn || now - burstAt < 2000) {
      return;
    }

    // Each wheel gets its own burst. Return between frames so the button,
    // LED and HTTP server remain responsive throughout a full set.
    const bool newBurst = remaining % profile.burst_frames == 0;
    if (!remaining) {
      burstAt = now;
      wheel = periodic ? 0 : s.step - 1;
      remaining = profile.burst_frames * (periodic ? WHEEL_COUNT : 1);
    } else if (newBurst) {
      ++wheel;
    }
    if (newBurst &&
        !tpms_build_frame(frame, s.config.ids[wheel], s.config.values[wheel] * 10u,
                          profile.wheels[wheel].temp_c, profile.flags))
      return s.stop(Mode::Fault);
    if (!send(frame)) return s.stop(Mode::Fault);
    sentAt = now;
    --remaining;
  }
};
