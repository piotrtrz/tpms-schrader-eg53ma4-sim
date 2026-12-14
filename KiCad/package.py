"""Generate JLC manufacturing inputs after ERC, DRC and parity checks."""
import csv
import json
from pathlib import Path
import sys
import xml.etree.ElementTree as ET
import zipfile

root = Path(__file__).resolve().parent
dest = root.parent / "JLCPCB"
costs = root.parent / "Dokumentacja/Zakupy"
dest.mkdir(exist_ok=True)
costs.mkdir(parents=True, exist_ok=True)
parts = {p["code"]: p for p in json.loads((root / "prices.json").read_text())}
groups = {}
refs = set()
net = ET.parse(root / "checks/net.xml")
revision = net.findtext("design/sheet/title_block/rev")
assert revision == "B3.3", revision
for part in net.findall("components/comp"):
    ref = part.attrib["ref"]
    if ref in ("J3", "J4", "J5"):
        continue
    code = part.findtext("fields/field[@name='LCSC']")
    assert parts[code]["mpn"] == part.findtext("fields/field[@name='MPN']")
    footprint = part.findtext("footprint").split(":")[1]
    value = "TS-1187A-B-A-B" if ref.startswith("SW") else part.findtext("value")
    groups.setdefault((value, footprint, code), []).append(ref)
    refs.add(ref)

def write(path, header, rows):
    with open(path, "w", encoding="utf-8-sig", newline="") as out:
        writer = csv.writer(out, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)

bom = []
cost = []
for (value, footprint, code), designators in groups.items():
    p = parts[code]
    bom.append([value, ",".join(designators), footprint, code, p["mpn"], len(designators)])
    n = max(5 * len(designators) + p["loss"], p["minimum"])
    price = max((i, v) for i, v in p["tiers_usd"] if i <= n)[1]
    assert p["stock"] >= n
    cost.append([code, p["mpn"], p["library"], p["stock"], n, price, round(price*n, 4), p["url"]])

# Board Y correction (mm, positive upwards) and counterclockwise rotation
# for the Studio placements. Check against the Gerbers after any layout change.
# Key by library code, since another package can use a different origin.
# C2934560 already uses the midpoint of the two pin rows, not the body.
placement = {
    "C2988369": (3.725 - 2.400, 0),  # J1 contact row, also aligns both pegs
    "C5218924": (0, -90),            # U4 DBZ pin 1 lower left
    "C51118": (0, -90),              # U2 three leads on the left
}
codes = {ref: code for (_, _, code), group in groups.items() for ref in group}
cpl = []
with (root / "checks/pos.csv").open() as f:
    for row in csv.DictReader(f):
        ref = row["Ref"]
        if ref not in refs or row["Side"] != "top":
            raise ValueError(row)
        dy, angle = placement.get(codes[ref], (0, 0))
        y = float(row["PosY"]) + dy
        cpl.append([ref, f'{float(row["PosX"]):.4f}mm', f'{y:.4f}mm', "Top", (float(row["Rot"])+angle) % 360])
assert len(cpl) == len(refs) == 26
assert {r[0] for r in cpl} == refs
write(dest / "BOM_B3.csv", ["Comment","Designator","Footprint","LCSC Part #","MPN","Quantity"], bom)
write(dest / "CPL_B3.csv", ["Designator","Mid X","Mid Y","Layer","Rotation"], cpl)
write(costs / "Cost_5.csv", ["LCSC","MPN","Library","Stock","Qty","USD/pc","USD","Source"], cost)
print("5 boards, components USD", round(sum(c[6] for c in cost), 4))

# Indicative Economic rates checked 2026-12-13. The cart determines actual
# joint counts, feeder exemptions, shield assembly and inspection charges.
rates = "https://jlcpcb.com/help/article/pcb-assembly-price"
joints = 89
estimate = [
    ["Części do montażu", 1, round(sum(c[6] for c in cost), 4), "Cost_5.csv"],
    ["PCB dwuwarstwowe, cena od", 1, 2, "https://jlcpcb.com/blog/flexible-pcb-cost"],
    ["Przygotowanie montażu", 1, 8.18, rates],
    ["Szablon", 1, 1.53, rates],
    ["Podajniki, bez zwolnień", sum(c[2] == "expand" for c in cost), 3.07, rates],
    [f"Montaż SMT, założono ok. {joints} lutów na płytkę", 5 * joints, 0.0016, rates],
]
rows = [[name, qty, price, round(qty*price, 4), source] for name, qty, price, source in estimate]
total = sum(r[3] for r in rows)
summary = "Szacunek bez dostaw, podatków i dopłat oraz bez ręcznie montowanego radia"
rows += [[summary, 5, round(total/5, 2), round(total, 2), ""]]
write(costs / "Estimate_5.csv", ["Pozycja", "Ilość", "Stawka USD", "Koszt USD", "Źródło"], rows)
files = sorted(Path(sys.argv[1]).glob("Studio*"))
assert len([p for p in files if p.suffix == ".drl"]) == 2
files = [p for p in files if p.suffix != ".gbrjob"]
assert len(files) == 10
with zipfile.ZipFile(dest / "FAB_B3_DFM.zip", "w", zipfile.ZIP_DEFLATED) as z:
    for file in files:
        z.write(file, file.name)
