#!/usr/bin/env python3
"""Stage 4a: crystal. X1/C3/C4/R2 sit exactly at the RP2350B minimal-design positions (rotated with U1),
so the reference's XIN / XOUT / XO_R traces are copied 1:1 (all short, F.Cu, 0.15 mm, no vias).
The reference's top-layer GND pour around the crystal is NOT copied: GND pads use plane vias (stage 3).
Edits the board in place."""
import sys, pcbnew
from rlib import Board

REF = '/home/alvaro/Downloads/RP-010329-CA-1-RP2350B Minimal KiCAD/RPI-RP2350B-MINIMAL_R4-S1_public/RPI-RP2350B-MINIMAL_R4-S1.kicad_pcb'
R = pcbnew.LoadBoard(REF)
B = Board(sys.argv[1])
T = lambda x, y: (round(147.44 - (y - 100), 4), round(129.5 + (x - 100), 4))
n = 0
for t in R.GetTracks():
    if t.GetNetname() in ('/XIN', '/XOUT', 'Net-(C4-Pad1)') and t.GetClass() != 'PCB_VIA':
        assert t.GetLayer() == pcbnew.F_Cu
        B.track(t.GetNetname(), t.GetWidth() / 1e6, [T(t.GetStart().x / 1e6, t.GetStart().y / 1e6), T(t.GetEnd().x / 1e6, t.GetEnd().y / 1e6)])
        n += 1
print('copied', n, 'crystal tracks')
B.save(sys.argv[1])
