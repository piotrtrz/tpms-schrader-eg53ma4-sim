# Safety and limitations

## Synthetic data can hide a fault

This device generates data it does not measure in the tyres. The default
260 kPa is a test value, not confirmation of pressure. The simulator may cause
the warning light not to alert about a real puncture, pressure loss or tyre
damage.

- Operate Studio on an isolated test bench only. B3 starts transmission on power-up. The s2mini profile starts with CC1101 transmission idle.
- Do not use while driving. Studio cannot replace working TPMS sensors.
- Check tyre pressure independently with a gauge.

## Radio and vehicle compatibility

The EG53MA4/OOK 433.92 MHz profile is a working hypothesis for the vehicle
indicated, to be confirmed. OE 13506028, a related part number, or a
replacement offer is not enough. Use the VIN, factory sensor markings,
diagnostics, or a controlled test. Do not transmit at maximum power "to be
sure". Start at −10 dBm, limit transmission time, and follow local 433 MHz
regulations and rules about interfering with vehicle electronics. The device
may be received by other receivers nearby.

## Bench supply

Use 5 V USB-C for the carrier board. Do not apply 12 V to the board or 5 V to the CC1101. Verify the module pinout and use one radio with its antenna attached.

## Diagnostics without false confidence

Correct decoding by rtl_433 does not prove reception by the car. Green CI does
not replace a CC1101 measurement, an HIL test, or a tyre check. The warning
light going out also does not prove the tyres are sound. Record measurements
and do not change several parameters at once. There is no confirmed low
battery bit of the sensor; low emulator supply is not encoded as a fault of
the simulated sensor.
