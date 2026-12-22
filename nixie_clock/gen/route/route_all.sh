#!/bin/bash
# Rebuild the board from the netlist: place, then every routing stage. Usage: route_all.sh netlist
set -e
cd "$(dirname "$0")/../.."
python3 gen/layout.py > /dev/null; python3 gen/board_setup.py
/usr/bin/python3 gen/place.py "$1" nixie_clock.kicad_pcb
for s in gen/route/stage*.py; do echo "$s"; PYTHONPATH=gen /usr/bin/python3 "$s" nixie_clock.kicad_pcb; done
/usr/bin/python3 ../hp5x21_power/gen/refill.py nixie_clock.kicad_pcb
