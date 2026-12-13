#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p checks
kicad-cli sch erc --exit-code-violations -o checks/ERC.txt Studio.kicad_sch
kicad-cli sch export pdf -o Schematic.pdf Studio.kicad_sch
kicad-cli sch export netlist --format kicadxml -o checks/net.xml Studio.kicad_sch
kicad-cli pcb drc --exit-code-violations --schematic-parity --refill-zones --save-board -o checks/DRC.txt Studio.kicad_pcb
kicad-cli pcb export pdf --layers F.Fab,F.Silkscreen,Edge.Cuts,F.Mask --black-and-white --mode-single -o Assembly.pdf Studio.kicad_pcb
kicad-cli pcb export pos --format csv --units mm --side front --smd-only -o checks/pos.csv Studio.kicad_pcb
fab=$(mktemp -d)
kicad-cli pcb export gerbers --layers F.Cu,B.Cu,F.Mask,B.Mask,F.Silkscreen,B.Silkscreen,F.Paste,Edge.Cuts -o "$fab/" Studio.kicad_pcb
kicad-cli pcb export drill --excellon-separate-th --format excellon --excellon-units mm -o "$fab/" Studio.kicad_pcb
python3 package.py "$fab"
