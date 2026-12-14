#!/bin/sh
# Build the factory image. Does not connect to a serial port.
set -eu
cd "$(dirname "$0")"
pio run -e bench
packages="${PLATFORMIO_PACKAGES_DIR:-${PLATFORMIO_CORE_DIR:-$HOME/.platformio}/packages}"
build="$PWD/.pio/build/bench"
mkdir -p ../artifacts/studio-dev
cd ../artifacts/studio-dev
"$packages/tool-esptool/esptool" --chip esp32c3 merge-bin -o Studio_B3.factory.bin \
  0x0 "$build/bootloader.bin" 0x8000 "$build/partitions.bin" \
  0xe000 "$packages/framework-arduinoespressif32/tools/partitions/boot_app0.bin" \
  0x10000 "$build/firmware.bin"
cp "$build/firmware.bin" Studio_B3.app.bin
sha256sum Studio_B3.factory.bin Studio_B3.app.bin > Studio_B3.sha256
