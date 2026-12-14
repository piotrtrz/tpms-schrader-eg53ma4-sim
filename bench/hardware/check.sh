#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
scripts=$PWD
revision=${1:-B1}
case "$revision" in
    B1) ;;
    B2|B3) cd "$revision" ;;
    *) echo "Usage: $0 [B1|B2|B3]" >&2; exit 2 ;;
esac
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
python3 "$scripts/package.py" "$fab"
python3 "$scripts/check_placement.py" "$revision"
if [[ "$revision" == B2 ]]; then
    python3 -m zipfile -c Studio_B2_order.zip \
        JLCPCB/FAB_B2_DFM.zip JLCPCB/BOM_B2.csv JLCPCB/CPL_B2.csv \
        ../ANT1_LCSC_5.csv THT_B2.csv \
        Assembly.pdf Schematic.pdf Estimate_5.csv Cost_5.csv ORDER.md
fi
if [[ "$revision" == B3 ]]; then
    for file in ORDER.md THT_B3.csv Fit_B3.pdf ../../case/B3/{B3,B3_Lid,RED_spacer,BLUE_spacer}.stl; do test -s "$file"; done
    python3 -m zipfile -c Studio_B3_order.zip \
        JLCPCB/FAB_B3_DFM.zip JLCPCB/BOM_B3.csv JLCPCB/CPL_B3.csv \
        Assembly.pdf Schematic.pdf Estimate_5.csv Cost_5.csv ORDER.md THT_B3.csv Fit_B3.pdf \
        ../../case/B3/{B3,B3_Lid,RED_spacer,BLUE_spacer}.stl
fi
