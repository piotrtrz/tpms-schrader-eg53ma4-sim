#!/usr/bin/env bash
# Build only. No signing key or device required.
set -euo pipefail
umask 077
cd "$(dirname "$0")/.."
: "${IDF_PATH:?Activate ESP-IDF 5.5.5 first}"
export ARDUINO_CORE="${ARDUINO_CORE:-${PLATFORMIO_CORE_DIR:-$HOME/.platformio}/packages/framework-arduinoespressif32}"
case "${1:-}" in
  tpsim)
    export CC1101_DIR="${CC1101_DIR:-$PWD/bench/.pio/libdeps/bench/SmartRC-CC1101-Driver-Lib}"
    if [[ ! -f "$CC1101_DIR/SmartRC_CC1101.cpp" ]]; then
      echo "Run pio run -d bench -e bench or set CC1101_DIR." >&2
      exit 1
    fi ;;
  dpf_a5)
    export DPF_ROOT="${DPF_ROOT:-$PWD/../dpfmonitor}"
    if [[ ! -f "$DPF_ROOT/Software/DPF_Proace/DPF_Proace.ino" ]]; then
      echo "Set DPF_ROOT to the DPF Monitor repository." >&2
      exit 1
    fi ;;
  *) echo "Usage: bash production/build.sh tpsim|dpf_a5" >&2; exit 2 ;;
esac
python "$IDF_PATH/tools/idf.py" -C production -B "$PWD/artifacts/$1" -DPRODUCT="$1" build
echo "Unsigned files in artifacts/$1. Sign with tools/production.py before installation."
