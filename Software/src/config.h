#pragma once

#ifdef STUDIO_S2_MINI
// WEMOS S2 Mini v1.0.0, native USB CDC from the board definition.
#define PIN_CC1101_SCK 7
#define PIN_CC1101_MISO 9
#define PIN_CC1101_MOSI 11
#define PIN_CC1101_CS 12
#define PIN_BUTTON 0
#define PIN_LED 15
#else
// Studio B3.3 • CC1101 on J4 or J5, FIFO polling without GDO.
#define PIN_CC1101_SCK 5
#define PIN_CC1101_MISO 7
#define PIN_CC1101_MOSI 6
#define PIN_CC1101_CS 4
#define PIN_BUTTON 1
#define PIN_LED 3
#endif

#define TPMS_CHIP_US 120u
