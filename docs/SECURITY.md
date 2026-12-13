# DEV and PROD firmware security

## Device serial

The serial number is `TPSIM-` followed by the 12 uppercase hexadecimal digits
of the ESP32-S2 factory MAC, without separators. For example,
`24:6F:28:01:02:03` becomes `TPSIM-246F28010203`. Read the MAC before enabling
security eFuses and put the serial on the device label and its production
record:

```sh
python3 tools/tpsim_serial.py 24:6F:28:01:02:03
```

The serial identifies a unit; it is not a cryptographic secret or an
authorization token.

## DEV

The existing PlatformIO Arduino build is the development firmware. It keeps
the USB serial console and diagnostics enabled and is intended for boards
whose security eFuses have not been programmed:

```sh
bash tools/check_all
bash tools/package_release.sh
```

`artifacts/release/firmware-full.bin` is a plaintext development image. Do not
flash it to a production-secured board. PlatformIO environment `esp32s2mini`
does not enable Secure Boot or Flash Encryption.

## PROD target

PROD requires a separate ESP-IDF build with this firmware integrated as an
Arduino component. The current PlatformIO Arduino environment does not produce
a protected image. Do not treat a renamed DEV binary, compiler optimization,
or the serial number as reverse-engineering protection.

The production build must use the ESP32-S2 Secure Boot V2 RSA-PSS / RSA-3072
flow and Flash Encryption in Release mode. Keep the existing 4 MiB flash
layout only after verifying the larger secure bootloader still fits before
the partition table. Keep the USB command console and verbose diagnostics out
of the production application. Retain the CC1101 and TPMS behaviour; only
remove development access and logging.

Suggested production preparation sequence:

1. Pin an ESP-IDF release compatible with the project's Arduino-ESP32
   component version. Integrate `src/` and the pinned SmartRC CC1101 driver as
   components, then port the existing PlatformIO build flags, board pins, and
   partition layout. Keep DEV and PROD in separate build directories.
2. In the PROD `sdkconfig.defaults`, enable hardware Secure Boot V2 with
   RSA-3072, signed bootloader and app images, Flash Encryption on boot in
   Release mode, Secure UART Download mode, and JTAG disable. Disable the app
   and bootloader consoles/log output. Review generated `sdkconfig` and the
   partition addresses from the actual build; do not copy offsets without
   checking the larger bootloader.
3. Before any first boot, inspect and record the chip's eFuse summary and
   factory MAC, confirm the label is `TPSIM-<12 hex MAC>`, and verify the
   signed bootloader and app images. Use a sacrificial board to validate
   first boot, reset, and the intended update/recovery process.
4. Generate the RSA-3072 signing key once for the product series and keep its
   private half offline with a tested backup. Generate a separate flash
   encryption key for every serial number. Never store either key in Git or
   reuse a unit's flash key on another device.
5. On the production fixture, provision and verify the signing-key digest and
   per-unit flash key, program the signed images, and only then allow the
   first boot that burns security eFuses. Keep a per-serial record of image
   hashes and provisioning results. Stop on any mismatch.
6. Release updates must be signed with the product key and encrypted for the
   target unit and exact flash address, or use a designed and tested OTA
   updater. The DEV full image and plaintext flashing procedure must never be
   used for updates to PROD units.

## Production gate

This repository currently contains the DEV PlatformIO firmware and the PROD
security plan above. The PROD ESP-IDF project, signed/encrypted images,
per-device provisioning fixture, and hardware validation have not been
created. Do not provision production devices until those items and recovery
have been tested on dedicated hardware. eFuse provisioning is one-way.

The security design follows Espressif's [ESP32-S2 Secure Boot V2
guide](https://docs.espressif.com/projects/esp-idf/en/v5.5.5/esp32s2/security/secure-boot-v2.html)
and [Flash Encryption guide](https://docs.espressif.com/projects/esp-idf/en/v5.5.5/esp32s2/security/flash-encryption.html).
