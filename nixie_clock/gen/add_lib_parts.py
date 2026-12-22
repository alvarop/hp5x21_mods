#!/usr/bin/env python3
"""Adds the clock's library parts to ~/code/kicad6. Run once: skips anything already there."""
import os, re, glob, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from symlib import block
K = os.path.expanduser('~/code/kicad6/'); L = K + 'symbols/quesadillon.kicad_sym'
P = open('/usr/share/kicad/symbols/power.kicad_sym').read()
F = '(effects (font (size 1.27 1.27)))'
def prop(n, v, x, y, hide): return f'\t\t(property "{n}" "{v}" (at {x} {y} 0){" (hide yes)" if hide else ""} {F})\n'
PINS = {0: 11, 1: 10, 2: 9, 3: 8, 4: 7, 5: 5, 6: 4, 7: 3, 8: 2, 9: 1}
tube = ('\t(symbol "Nixie_B-5560"\n\t\t(pin_names (offset 1.016))\n\t\t(exclude_from_sim no)\n\t\t(in_bom yes)\n\t\t(on_board yes)\n'
        + prop('Reference', 'V', -60.96, 6.35, False) + prop('Value', 'B-5560', -48.26, 6.35, False)
        + prop('Footprint', 'alvarop:Nixie_B-5560_HP1970-0025_MillMax0552', 0, 0, True)
        + prop('Datasheet', 'https://www.tube-tester.com/sites/nixie/data/B-5560/b-5560.htm', 0, 0, True)
        + prop('Description', 'Nixie tube B-5560 / NL-918 / HP 1970-0025. Pin name K0..K9 = the digit that lights, A = anode', 0, 0, True)
        + '\t\t(symbol "Nixie_B-5560_0_1"\n\t\t\t(rectangle (start -62.23 5.08) (end 62.23 -5.08) (stroke (width 0.254) (type default)) (fill (type background)))\n\t\t)\n\t\t(symbol "Nixie_B-5560_1_1"\n'
        + ''.join(f'\t\t\t(pin passive line\n\t\t\t\t(at {round(-57.15 + 12.7 * d, 2):g} -7.62 90)\n\t\t\t\t(length 2.54)\n\t\t\t\t(name "K{d}" {F})\n\t\t\t\t(number "{p}" {F})\n\t\t\t)\n' for d, p in PINS.items())
        + f'\t\t\t(pin passive line\n\t\t\t\t(at 0 7.62 270)\n\t\t\t\t(length 2.54)\n\t\t\t\t(name "A" {F})\n\t\t\t\t(number "6" {F})\n\t\t\t)\n\t\t)\n\t)\n')
hv = '\t' + block(P, P.index('(symbol "+5V"')).replace('+5V', '+170V') + '\n'
s = open(L).read()
for name, body in (('Nixie_B-5560', tube), ('+170V', hv)):
    if f'(symbol "{name}"' not in s:
        i = s.rstrip().rindex(')'); s = s[:i] + body + ')\n'
open(L, 'w').write(s)
out = K + 'footprints/alvarop.pretty/RPi_RP2350A_QFN-60_Vias.kicad_mod'
if not os.path.exists(out):
    import pcbnew
    b = pcbnew.LoadBoard(glob.glob(os.path.expanduser('~/Downloads/RP-010328*/*/*.kicad_pcb'))[0])
    f = b.FindFootprintByReference('U1').Duplicate(True) if False else b.FindFootprintByReference('U1')
    f.SetOrientationDegrees(0); f.SetPosition(pcbnew.VECTOR2I(0, 0))
    for p in f.Pads(): p.SetNetCode(0)
    f.SetFPID(pcbnew.LIB_ID('alvarop', 'RPi_RP2350A_QFN-60_Vias')); f.SetReference('REF**'); f.SetValue('RP2350A')
    f.SetLibDescription('RP2350A/RP2354A QFN-60 7x7mm, copied from the Raspberry Pi RP2350A Minimal design (RP-010328-CA-1), incl. EP via array')
    pcbnew.FootprintSave(K + 'footprints/alvarop.pretty', f)
    t = open(out).read()
    for m in re.findall(r'\(property "([^"]+)"', t):          # vendor part-number fields: they override LCSC in the JLC plugin
        if m not in ('Reference', 'Value', 'Datasheet', 'Description'):
            i = t.index(f'(property "{m}"'); e = i + len(block(t, i)); t = t[:t.rindex('\n', 0, i)] + t[e:]
    t = re.sub(r'\n\t\((?:path|sheetname|sheetfile) "[^"]*"\)', '', t)
    open(out, 'w').write(t)
