#!/usr/bin/env python3
"""LED brightness / 10: R32 1k -> 10k, R33/R34 2.2k -> 22k. Edits schematic and board fields in place. Run once."""
import os, re, pcbnew
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'hp5x21_interface_v2')
NEW = {'R32': ('10k', 'C25744', '0402WGF1002TCE'), 'R33': ('22k', 'C25768', '0402WGF2202TCE'), 'R34': ('22k', 'C25768', '0402WGF2202TCE')}
s = open(D + '.kicad_sch').read()
parts = re.split(r'(?=\n\t\(symbol\n)', s)
desc = {}
for i, p in enumerate(parts):
    m = re.search(r'\(property "Reference" "(R3[234])"', p)
    if not m: continue
    ref = m[1]
    for k, v in zip(('Value', 'LCSC', 'MPN'), NEW[ref]):
        p, n = re.subn(r'(\(property "%s" ")[^"]*"' % k, r'\g<1>%s"' % v, p, count=1); assert n == 1
    p = p.replace('~1mA', '~0.1mA')
    desc[ref] = re.search(r'\(property "Description" "([^"]*)"', p)[1]; parts[i] = p
assert set(desc) == set(NEW)
open(D + '.kicad_sch', 'w').write(''.join(parts))
b = pcbnew.LoadBoard(D + '.kicad_pcb')
for ref, (v, c, m) in NEW.items():
    f = b.FindFootprintByReference(ref); f.SetValue(v)
    f.GetField('LCSC').SetText(c); f.GetField('MPN').SetText(m); f.GetField('Description').SetText(desc[ref])
pcbnew.SaveBoard(D + '.kicad_pcb', b); print(desc)
