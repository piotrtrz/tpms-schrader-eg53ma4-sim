"""Cross-check Studio CPL against KiCad's metric Gerber X2 flashes and USB holes."""
import csv
from math import cos, dist, radians, sin
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET
from zipfile import ZipFile

revision = sys.argv[1] if len(sys.argv) > 1 else "B1"
assert revision in ("B1", "B2", "B3")
root = Path(__file__).parent
if revision != "B1":
    root /= revision
folder = root / "JLCPCB"
with (folder / f"CPL_{revision}.csv").open(encoding="utf-8-sig") as f:
    cpl = {r["Designator"]: r for r in csv.DictReader(f)}
with ZipFile(folder / f"FAB_{revision}_DFM.zip") as fab:
    copper = fab.read("Studio-F_Cu.gtl").decode()
    drill = fab.read("Studio-NPTH.drl").decode()

assert "%FSLAX46Y46*%" in copper and "%MOMM*%" in copper and "METRIC" in drill
pads = {}
switch_pads = set()
pin = None
for line in copper.splitlines():
    if line.startswith("%TO.P,"):
        pin = tuple(line[6:].split("*")[0].split(",")[:2])
    elif line.startswith("%TD*"):
        pin = None
    elif pin and (flash := re.fullmatch(r"X(-?\d+)Y(-?\d+)D03\*", line)):
        pads[pin] = tuple(int(v) / 1e6 for v in flash.groups())
        if pin[0] == "SW1":
            switch_pads.add(pads[pin])
holes = [tuple(map(float, xy)) for xy in re.findall(r"X([\d.]+)Y([-\d.]+)", drill)]


def position(ref, dx, dy):
    # EasyEDA local coordinates, in mm with Y down. CPL uses Y up.
    row = cpl[ref]
    x, y = (float(row[k].removesuffix("mm")) for k in ("Mid X", "Mid Y"))
    a = radians(float(row["Rotation"]))
    return x + dx*cos(a) + dy*sin(a), y + dx*sin(a) - dy*cos(a)


def check(ref, pin, x, y, tolerance=0.001):
    actual = position(ref, x, y)
    expected = pads[ref, str(pin)]
    assert dist(actual, expected) <= tolerance, (ref, pin, actual, expected)


# Offsets measured from the assembly library origins, independent of KiCad POS.
for i in range(9):  # C2934560
    check("U1", i+1, -8.75, -6+i*1.5)
    check("U1", 18-i, 8.75, -6+i*1.5)
check("U1", 19, .96, .2)  # centre of the exposed ground pad
if revision != "B3":
    for i in range(11):  # C2965513
        y = 8.5-i*1.27 if i < 3 else .39-(i-3)*1.27
        check("U3", i+1, 7, y)
        check("U3", 22-i, -7, y)
# C51118 land patterns have different toe lengths. Check the lead rows and pitch.
for pin, x, y in [(1,-.95,1.3), (2,0,1.3), (3,.95,1.3), (4,.95,-1.3), (5,-.95,-1.3)]:
    check("U2", pin, x, y, .17)
for pin, x in [("A4",-2.4), ("A5",-1.25), ("B5",1.75), ("B4",2.4)]:  # C2988369
    check("J1", pin, x, -2.4)
for x in (-2.89, 2.89):
    assert min(dist(position("J1", x, -1.28), h) for h in holes) < .02
# C2296 pin 2 is the cathode, corresponding to KiCad pad 1.
check("D1", 1, -1.05, 0, .08)
for x in (-3, 3):
    for y in (-1.85, 1.85):
        assert min(dist(position("SW1", x, y), pad) for pad in switch_pads) < .03
if revision != "B1":
    for pin, x, y in [(1,1,.95), (2,1,-.95), (3,-1,0)]:  # C5218924
        check("U4", pin, x, y, .11)
    for ref in ("D2", "D3", "D4"):  # TI DPY lands have shorter toes than EasyEDA
        check(ref, 1, -.35, 0)
        check(ref, 2, .35, 0)
    for ref, row in cpl.items():
        if ref.startswith(("R", "C")):
            # Check centres and axes of all non-polar two-terminal chips.
            half_pitch = {"C2": .95, "C5": .95, "C7": .95}.get(
                ref, .825 if ref.startswith("R") else .775)
            check(ref, 1, -half_pitch, 0)
            check(ref, 2, half_pitch, 0)
    net = ET.parse(root / "checks/net.xml")
    nodes = {(p.get("ref"), p.get("pin")): n.get("name")
             for n in net.findall("nets/net") for p in n.findall("node")}
    for ref, expected in {
        "U4": "GND RESET_N V3V3", "R9": "RESET_N EN", "C8": "V3V3 GND",
        "D2": "VBUS GND", "D3": "CC1 GND", "D4": "CC2 GND",
        "C4": "VBUS GND", "R7": "GND CC1", "R8": "CC2 GND",
    }.items():
        for pin, name in enumerate(expected.split(), 1):
            assert nodes[ref, str(pin)] == name, (ref, pin)
    with (folder / f"BOM_{revision}.csv").open(encoding="utf-8-sig") as f:
        codes = {ref: row["LCSC Part #"] for row in csv.DictReader(f)
                 for ref in row["Designator"].split(",")}
    assert codes.keys() == cpl.keys()
    assert codes["C4"] == "C19666" and codes["U4"] == "C5218924"
    assert all(codes[ref] == "C48260" for ref in ("D2", "D3", "D4"))
if revision == "B3":
    headers = {
        "J4": "V3V3 GDO0 CSN SCK MOSI MISO GDO2 GND",
        "J5": "GND V3V3 GDO0 CSN SCK MOSI MISO GDO2",
    }
    with ZipFile(folder / "FAB_B3_DFM.zip") as fab:
        profile = fab.read("Studio-Edge_Cuts.gm1").decode()
        corners = set(re.findall(r"^X(\d+)Y(-\d+)D0[12]\*", profile, re.M))
        assert corners == {(x,y) for x in ("100000000","144500000")
                           for y in ("-80000000","-110000000")}
        npth = fab.read("Studio-NPTH.drl").decode()
        drill = fab.read("Studio-PTH.drl").decode()

    def slots(data):
        tools = {k: float(v) for k, v in re.findall(r"^(T[0-9]+)C([0-9.]+)", data, re.M)}
        result = set()
        for line in data.splitlines():
            if line in tools:
                tool = tools[line]
            elif "G85" in line:
                x, y, x2, y2 = map(float, re.findall(r"-?[0-9.]+", line.replace("G85", " ")))
                assert x == x2
                result.add((x, min(y,y2), max(y,y2), tool))
        return result

    assert not slots(npth)
    assert all(x > 117 for x, *_ in slots(drill))  # Only USB shield slots remain.
    assert {pin for ref,pin in pads if ref == "J4"} == set("12345678")
    # Keep the bonding area plus a margin clear of holes and exposed pads.
    for x, y in holes + list(pads.values()):
        assert not (102.5 <= x <= 112.5 and -96.5 <= y <= -89.5), (x,y)

    tool_sizes = {k: float(v) for k, v in re.findall(r"^(T[0-9]+)C([0-9.]+)", drill, re.M)}
    holes = {}
    for line in drill.splitlines():
        if line in tool_sizes:
            diameter = tool_sizes[line]
        elif hit := re.fullmatch(r"X([0-9.]+)Y([-0-9.]+)", line):
            holes[tuple(map(float, hit.groups()))] = diameter
    assert all(not (102.5 <= x <= 112.5 and -96.5 <= y <= -89.5) for x,y in holes)
    for ref, order in headers.items():
        assert ref not in cpl
        for i, signal in enumerate(order.split()):
            pin = (ref, str(i+1))
            if signal.startswith("GDO"):
                assert nodes[pin].startswith(f"unconnected-({ref}-{signal}-")
            else:
                assert nodes[pin] == signal
            if ref == "J4":
                xy, size = (round(102.55+i*1.27, 2), -103.8), .75
            else:
                xy, size = (round(105+i//2*2.54, 2), -101.95 if i%2 == 0 else -99.41), 1.05
            assert pads[pin] == xy and holes[xy] == size, (pin, xy)
    assert [nodes["U1", str(i)] for i in range(3, 7)] == ["CSN", "SCK", "MOSI", "MISO"]
    assert not ({"U3", "ANT1", "J4", "J5"} & codes.keys())
print(revision, "placement landmarks match copper and drill files")
