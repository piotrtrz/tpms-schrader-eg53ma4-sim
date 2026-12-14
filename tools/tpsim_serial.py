#!/usr/bin/env python3
"""Convert an ESP32 factory MAC into the TPSIM device serial number."""

import argparse
import re


def mac_digits(mac: str) -> str:
    byte = r"[0-9A-Fa-f]{2}"
    if not any(re.fullmatch(sep.join([byte] * 6), mac) for sep in ("", ":", "-")):
        raise ValueError("MAC must contain exactly 6 hexadecimal bytes")
    digits = re.sub(r"[:-]", "", mac).upper()
    if digits == "0" * 12 or int(digits[:2], 16) & 1:
        raise ValueError("Expected a nonzero unicast MAC")
    return digits


def serial_from_mac(mac: str) -> str:
    return "TPSIM-" + mac_digits(mac)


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
