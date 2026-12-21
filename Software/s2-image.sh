#!/bin/sh
set -eu
cd "$(dirname "$0")"
pio run -e s2mini
packages="${PLATFORMIO_PACKAGES_DIR:-${PLATFORMIO_CORE_DIR:-$HOME/.platformio}/packages}"
build="$PWD/.pio/build/s2mini"
mkdir -p ../artifacts/s2mini
cd ../artifacts/s2mini
"$packages/tool-esptool/esptool" --chip esp32s2 merge-bin -o Studio_S2.factory.bin \
  0x1000 "$build/bootloader.bin" 0x8000 "$build/partitions.bin" \
  0xe000 "$packages/framework-arduinoespressif32/tools/partitions/boot_app0.bin" \
  0x10000 "$build/firmware.bin"
sha256sum Studio_S2.factory.bin > Studio_S2.sha256
