"""Generate the B3.3 purchasing variant. PCB copper and base CAD remain unchanged."""
import csv
from pathlib import Path
from shutil import copyfile
from zipfile import ZipFile
from xml.etree import ElementTree

root = Path(__file__).resolve().parents[1]
src = root / "JLCPCB"
dest = root / "Zamowienie_5"
dest.mkdir(exist_ok=True)

def read(name):
    with (src / name).open(encoding="utf-8-sig") as file:
        return list(csv.DictReader(file))

def write(name, rows):
    with (dest / name).open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)

bom = []
for row in read("BOM_B3.csv"):
    if row["Designator"] == "U2":
        assert row["LCSC Part #"] == "C51118" and row["Footprint"] == "SOT-23-5"
        row.update(Comment="DS8572-33S5", MPN="DS8572-33S5")
        row["LCSC Part #"] = "C48533032"
    elif row["Designator"] == "C2,C5,C7":
        assert row["LCSC Part #"] == "C15850"
        bom.append(dict(row, Designator="C2", Quantity=1))
        row.update(Comment="2u2", MPN="CL21A225KBQNNNE", Designator="C5,C7", Quantity=2)
        row["LCSC Part #"] = "C377773"
    bom.append(row)
cpl = read("CPL_B3.csv")
for row in cpl:
    if row["Designator"] == "U2":
        assert float(row["Rotation"]) == 270
        row["Rotation"] = 180.0  # C48533032 pin 1 lower right at zero
refs = [r for b in bom for r in b["Designator"].split(",")]
assert len(bom) == 15 and len(set(refs)) == len(refs) == len(cpl) == 26
assert all(int(b["Quantity"]) == len(b["Designator"].split(",")) for b in bom)
assert set(refs) == {r["Designator"] for r in cpl if r["Layer"] == "Top"}
net = ElementTree.parse(root / "KiCad/checks/net.xml")
nodes = {(p.get("ref"), p.get("pin")): n.get("name")
         for n in net.findall("nets/net") for p in n.findall("node")}
assert [nodes["U2", str(i)] for i in range(1,6)] == [
    "VBUS", "GND", "VBUS", "unconnected-(U2-NC-Pad4)", "V3V3"]
for ref in ("C2", "C5", "C7"):
    assert [nodes[ref, i] for i in ("1","2")] == ["V3V3","GND"]
write("BOM_5.csv", bom)
write("CPL_5.csv", cpl)
copyfile(src / "FAB_B3_DFM.zip", dest / "FAB_B3_DFM.zip")
with ZipFile(dest / "FAB_B3_DFM.zip") as fab:
    assert fab.testzip() is None
