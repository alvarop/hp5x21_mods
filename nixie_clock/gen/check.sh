#!/bin/bash
# regenerate, ERC at all severities, overlap check, render
cd "$(dirname "$0")"; S=../nixie_clock.kicad_sch; T=${1:-/tmp}
python3 gen_sch.py $S || exit 1
[ -e ../nixie_clock.kicad_pro ] || python3 make_pro.py
kicad-cli sch erc --severity-all -o $T/erc.rpt $S; grep -E '^\[|@|\*\*' $T/erc.rpt | head -60
python3 ../../hp5x21_interface_v2/gen/schcheck.py $S | head -60
kicad-cli sch export pdf -o $T/clk.pdf $S >/dev/null && pdftoppm -r 110 -png $T/clk.pdf $T/clk
