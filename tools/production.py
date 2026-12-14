#!/usr/bin/env python3
"""Offline ESP32-C3 release preparation. No serial port or eFuse writes."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import secrets
import shutil
import subprocess
import sys
import tempfile

from tpsim_serial import mac_digits

ROOT = Path(__file__).resolve().parents[1]
PRODUCTS = {"tpsim": "TPSIM", "dpf_a5": "DPFM"}


def espsecure(*args):
    subprocess.run([sys.executable, "-m", "espsecure", *args], check=True)


def sign(source, dest, key, limit):
    espsecure("sign_data", "--version", "2", "--keyfile", key, "--output", dest, source)
    espsecure("verify_signature", "--version", "2", "--keyfile", key, dest)
    if dest.stat().st_size > limit:
        raise ValueError(f"{dest.name} exceeds its partition")


def check_build(build, product):
    info = json.loads((build / "project_description.json").read_text())
    flash = json.loads((build / "flasher_args.json").read_text())
    if (info["target"] != "esp32c3" or info["project_name"] != product or
            flash["app"]["file"] != f"{product}.bin" or
            flash["app"]["offset"] != "0x20000" or
            flash["partition-table"]["offset"] != "0x10000"):
        raise ValueError("Wrong target, product or flash layout")
    # ESP-IDF places esp_app_desc_t at 0x20 in the first image segment.
    # Check the actual binary, even if a different image replaced the build output.
    with (build / flash["app"]["file"]).open("rb") as image:
        header = image.read(112)
    if (header[32:36] != bytes.fromhex("3254cdab") or
            header[80:112].split(b"\0", 1)[0] != product.encode("ascii")):
        raise ValueError("Application does not match the selected product")
    config = set((build / "sdkconfig").read_text().splitlines())
    required = ("SECURE_BOOT", "SECURE_BOOT_V2_RSA_ENABLED",
                "SECURE_FLASH_ENCRYPTION_MODE_RELEASE", "SECURE_ENABLE_SECURE_ROM_DL_MODE",
                "NVS_ENCRYPTION", "NVS_SEC_KEY_PROTECT_USING_FLASH_ENC", "ESP_CONSOLE_NONE")
    if any(f"CONFIG_{option}=y" not in config for option in required):
        raise ValueError("Missing security settings")
    forbidden = ("SECURE_BOOT_BUILD_SIGNED_BINARIES", "EFUSE_VIRTUAL",
                 "SECURE_BOOT_ALLOW_JTAG", "SECURE_BOOT_INSECURE")
    if any(f"CONFIG_{option}=y" in config for option in forbidden):
        raise ValueError("Unsafe bootloader configuration or image already signed")


def factory_data(folder, serial, studio):
    rows = ["key,type,encoding,value", "factory,namespace,,", f"serial,data,string,{serial}"]
    label = serial + "\n"
    if studio:
        password = "".join(secrets.choice("ABCDEFGHJKLMNPQRSTUVWXYZ23456789") for _ in range(16))
        rows += ["studio,namespace,,", f"wifi,data,string,{password}"]
        label += f"Wi-Fi: {password}\n"
    (folder / "label.txt").write_text(label)
    csv = folder / "factory.csv"
    csv.write_text("\n".join(rows) + "\n")
    subprocess.run([sys.executable, "-m", "esp_idf_nvs_partition_gen", "encrypt",
                    csv, "nvs.bin", "0xd000", "--keygen", "--keyfile", "nvs_keys.bin",
                    "--outdir", folder], check=True)
    csv.unlink()
    if ((folder / "nvs.bin").stat().st_size != 0xd000 or
            (folder / "keys/nvs_keys.bin").stat().st_size != 4096):
        raise ValueError("Bad NVS image size")


def prepare(args):
    vault = args.vault.resolve()
    if any((p / ".git").is_file() or (p / ".git/HEAD").exists()
           for p in (vault, *vault.parents)):
        raise ValueError("Choose a private directory outside Git")
    vault.mkdir(parents=True, mode=0o700, exist_ok=True)
    if vault.stat().st_mode & 0o077:
        raise ValueError("Vault must be private (0700)")
    series = vault / args.product
    key = series / "signing.pem"
    if args.action == "init":
        series.mkdir()
        espsecure("generate_signing_key", "--version", "2", "--scheme", "rsa3072", key)
        return
    if not args.mac or not key.is_file():
        raise ValueError("Provide the factory MAC and initialize the product key first")
    serial = PRODUCTS[args.product] + "-" + mac_digits(args.mac)
    build = ROOT / "artifacts" / args.product
    check_build(build, args.product)
    unit = series / serial
    if args.action == "new" and unit.exists():
        raise ValueError(f"{serial} already exists. Use update")
    app = build / f"{args.product}.bin"
    with tempfile.TemporaryDirectory(dir=series) as tmp:
        work = Path(tmp)
        signed = work / "app.bin"
        sign(app, signed, key, 0x3e0000)
        if args.action == "new":
            sign(build / "bootloader/bootloader.bin", work / "bootloader.bin", key, 0x10000)
            shutil.copyfile(build / "partition_table/partition-table.bin", work / "partitions.bin")
            (work / "flash.xts").write_bytes(secrets.token_bytes(32))
            factory_data(work, serial, args.product == "tpsim")
            work.rename(unit)
            print(f"Private factory files: {unit}")
        else:
            xts = unit / "flash.xts"
            if xts.stat().st_size != 32:
                raise ValueError("Bad unit key size")
            # Verify that this series key also signed the original bootloader.
            espsecure("verify_signature", "--version", "2", "--keyfile", key, unit / "bootloader.bin")
            encrypted = work / "update.bin"
            espsecure("encrypt_flash_data", "--aes_xts", "--address", "0x20000",
                      "--keyfile", xts, "--output", encrypted, signed)
            version = hashlib.sha256(app.read_bytes()).hexdigest()[:16]
            output = series / "updates"
            output.mkdir(exist_ok=True)
            dest = output / f"{serial}-{version}.xts.bin"
            os.link(encrypted, dest)
            print(f"Encrypted update: {dest}")


if __name__ == "__main__":
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["init", "new", "update"])
    parser.add_argument("product", choices=PRODUCTS)
    parser.add_argument("mac", nargs="?")
    parser.add_argument("--vault", type=Path, required=True)
    try:
        prepare(parser.parse_args())
    except (ValueError, KeyError, OSError, subprocess.CalledProcessError) as error:
        parser.error(str(error))
