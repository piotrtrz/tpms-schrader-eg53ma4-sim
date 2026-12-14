#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p checks ../Dokumentacja
kicad-cli sch erc --exit-code-violations -o checks/ERC.txt Studio.kicad_sch
kicad-cli sch export pdf -o ../Dokumentacja/Schematic.pdf Studio.kicad_sch
kicad-cli sch export netlist --format kicadxml -o checks/net.xml Studio.kicad_sch
kicad-cli pcb drc --exit-code-violations --schematic-parity --refill-zones --save-board -o checks/DRC.txt Studio.kicad_pcb
kicad-cli pcb export pdf --layers F.Fab,F.Silkscreen,Edge.Cuts,F.Mask --black-and-white --mode-single -o ../Dokumentacja/Assembly.pdf Studio.kicad_pcb
kicad-cli pcb export pos --format csv --units mm --side front --smd-only -o checks/pos.csv Studio.kicad_pcb
fab=$(mktemp -d)
trap 'rm -rf "$fab"' EXIT
kicad-cli pcb export gerbers --layers F.Cu,B.Cu,F.Mask,B.Mask,F.Silkscreen,B.Silkscreen,F.Paste,Edge.Cuts -o "$fab/" Studio.kicad_pcb
kicad-cli pcb export drill --excellon-separate-th --format excellon --excellon-units mm -o "$fab/" Studio.kicad_pcb
python3 package.py "$fab"
python3 check_placement.py
for file in ../Obudowa/{B3,B3_Lid,RED_spacer,BLUE_spacer}.stl; do test -s "$file"; done
