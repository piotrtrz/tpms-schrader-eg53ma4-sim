#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
tmp=$(mktemp -d)
trap 'rm -f "$tmp/model"; rmdir "$tmp"' EXIT
c++ -std=c++17 -Wall -Wextra -Werror tests/model.cpp ../src/settings.cpp ../src/tpms_frame.cpp -o "$tmp/model"
"$tmp/model"
echo 'Model OK'
