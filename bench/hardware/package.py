"""Generate JLC manufacturing inputs after ERC, DRC and parity checks."""
import csv
import json
from pathlib import Path
import sys
import xml.etree.ElementTree as ET
import zipfile

dest = Path("JLCPCB")
dest.mkdir(exist_ok=True)
parts = {p["code"]: p for p in json.loads(Path("prices.json").read_text())}
groups = {}
refs = set()
net = ET.parse("checks/net.xml")
for part in net.findall("components/comp"):
    ref = part.attrib["ref"]
    if ref in ("J3", "ANT1"):
        continue
    code = part.findtext("fields/field[@name='LCSC']")
    assert parts[code]["mpn"] == part.findtext("fields/field[@name='MPN']")
    footprint = part.findtext("footprint").split(":")[1]
    value = "TS-1187A-B-A-B" if ref.startswith("SW") else part.findtext("value")
    groups.setdefault((value, footprint, code), []).append(ref)
    refs.add(ref)

def write(path, header, rows):
    with open(path, "w", encoding="utf-8-sig", newline="") as out:
        writer = csv.writer(out)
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

cpl = []
with open("checks/pos.csv") as f:
    for row in csv.DictReader(f):
        ref = row["Ref"]
        if ref not in refs or row["Side"] != "top":
            raise ValueError(row)
        # U1's library origin is centred on its pad rows. The antenna
        # projects 6.2 mm further up, so shift to the 18 x 20 body centre.
        y = float(row["PosY"]) + (3.1 if ref == "U1" else 0)
        cpl.append([ref, f'{float(row["PosX"]):.4f}mm', f'{y:.4f}mm', "Top", float(row["Rot"]) % 360])
assert len(cpl) == len(refs) == 21 and {r[0] for r in cpl} == refs
write(dest/"BOM_B1.csv", ["Comment","Designator","Footprint","LCSC Part #","MPN","Quantity"], bom)
write(dest/"CPL_B1.csv", ["Designator","Mid X","Mid Y","Layer","Rotation"], cpl)
write("Cost_5.csv", ["LCSC","MPN","Library","Stock","Qty","USD/pc","USD","Source"], cost)
print("5 boards, components USD", round(sum(c[6] for c in cost), 4))

# Indicative Economic rates checked 2026-12-13. The cart determines actual
# joint counts, feeder exemptions, shield assembly and inspection charges.
rates = "https://jlcpcb.com/help/article/pcb-assembly-price"
estimate = [
    ["Części do montażu", 1, round(sum(c[6] for c in cost), 4), "Cost_5.csv"],
    ["PCB dwuwarstwowe, cena od", 1, 2, "https://jlcpcb.com/blog/flexible-pcb-cost"],
    ["Przygotowanie montażu", 1, 8.18, rates],
    ["Szablon", 1, 1.53, rates],
    ["Podajniki, bez zwolnień", sum(c[2] == "expand" for c in cost), 3.07, rates],
    ["Montaż SMT, założono ok. 100 lutów na płytkę", 5 * 100, 0.0016, rates],
    ["Sprężynki AILM005 luzem", 5, 0.1097, "https://www.lcsc.com/product-detail/C55084675.html"],
]
rows = [[name, qty, price, round(qty*price, 4), source] for name, qty, price, source in estimate]
total = sum(r[3] for r in rows)
rows += [["Szacunek bez dostaw, podatków i dopłat", 5, round(total/5, 2), round(total, 2), ""]]
write("Estimate_5.csv", ["Pozycja", "Ilość", "Stawka USD", "Koszt USD", "Źródło"], rows)
files = sorted(Path(sys.argv[1]).glob("Studio*"))
assert len([p for p in files if p.suffix == ".drl"]) == 2
files = [p for p in files if p.suffix != ".gbrjob"]
assert len(files) == 10
with zipfile.ZipFile(dest/"FAB_B1_DFM.zip", "w", zipfile.ZIP_DEFLATED) as z:
    for file in files:
        z.write(file, file.name)
