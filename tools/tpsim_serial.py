#!/usr/bin/env python3
"""Convert an ESP32 factory MAC into the TPSIM device serial number."""

import argparse
import re


def serial_from_mac(mac: str) -> str:
    digits = re.sub(r"[:-]", "", mac).upper()
    if not re.fullmatch(r"[0-9A-F]{12}", digits):
        raise ValueError("MAC must contain exactly 6 hexadecimal bytes")
    return f"TPSIM-{digits}"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("factory_mac", help="factory MAC, e.g. 24:6F:28:01:02:03")
    args = parser.parse_args()
    try:
        print(serial_from_mac(args.factory_mac))
    except ValueError as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
