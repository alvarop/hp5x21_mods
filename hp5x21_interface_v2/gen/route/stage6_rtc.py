#!/usr/bin/env python3
"""Route the RTC block and the battery holder. Usage: stage6_rtc.py in.kicad_pcb out.kicad_pcb [vbat-path.json]"""
import sys, os, json, pcbnew
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rlib import Board, M
B = Board(sys.argv[1])
VB, BP = 'Net-(U6-VBACKUP)', 'Net-(BT1-+)'
def move(ref, x, y): B.b.FindFootprintByReference(ref).SetPosition(pcbnew.VECTOR2I(M(x), M(y)))
move('C58', 159.67, 135.2); move('C59', 161.95, 130.75)      # in line with U6 pins 6 and 1
# MCU breakout (0.15), then B.Cu lanes between the decoupling vias
B.track('/RTC_SDA', .15, [(142.54, 133.3), (142.54, 134.9)]); B.via('/RTC_SDA', 142.54, 134.9)
B.track('/RTC_SDA', .2, [(142.54, 134.9), (142.84, 135.2), (159.1, 135.2), (159.6, 134.7), (159.6, 131.0)], 'B'); B.via('/RTC_SDA', 159.6, 131.0)
B.track('/RTC_SDA', .2, [(159.6, 131.0), (160.69, 131.0), (160.95, 131.26)])
x2, y2 = B.pad('U6', 2); xr, yr = B.pad('R35', 2)
B.track('/RTC_SDA', .2, [(xr, yr), (xr, y2 - .6), (x2, y2 - .6 + (x2 - xr)), (x2, y2)])
B.track('/RTC_SCL', .15, [(144.04, 134.4), (144.04, 135.0), (144.34, 135.3), (144.34, 136.4)]); B.via('/RTC_SCL', 144.34, 136.4)
B.track('/RTC_SCL', .2, [(144.34, 136.4), (144.79, 136.85), (162.0, 136.85), (162.85, 136.0), (162.85, 135.17)], 'B')
yk = B.pad('R36', 2)[1]
B.via('/RTC_SCL', 162.85, 135.17); B.track('/RTC_SCL', .2, [(162.85, 135.17), (161.95, 135.17)]); B.track('/RTC_SCL', .2, [(161.95, yk), B.pad('U6', 8)])
B.track('/RTC_INT', .15, [(144.44, 134.4), (144.44, 134.9), (145.04, 135.5), (145.04, 135.85)]); B.via('/RTC_INT', 145.04, 135.85)
B.track('/RTC_INT', .2, [(145.04, 135.85), (145.64, 136.45), (159.65, 136.45), (160.15, 135.95), (160.15, 131.65)], 'B'); B.via('/RTC_INT', 160.15, 131.65)
B.track('/RTC_INT', .2, [(160.15, 131.65), B.pad('U6', 3)])
# supplies: pin -> cap -> via, a via per pad
def stub(net, ref, n, x, y): B.track(net, .2, [B.pad(ref, n), (x, y)]); B.via(net, x, y)
B.track('+3V3', .2, [B.pad('U6', 6), B.pad('C58', 1)]); stub('+3V3', 'C58', 1, 161.0, 135.2)
stub('GND', 'C58', 2, B.pad('C58', 2)[0], 135.95)
stub('GND', 'U6', 4, 158.45, 132.55); stub('GND', 'U6', 5, 158.45, 133.85)
stub('GND', 'C59', 2, 161.95, 129.5); stub('+3V3', 'R35', 1, 160.95, 129.5); stub('+3V3', 'R36', 1, 161.15, B.pad('R36', 1)[1])
B.track(VB, .2, [B.pad('U6', 1), B.pad('C59', 1)])
# battery +
B.track(BP, .3, [B.pad('R37', 2), (181.6, 112.4)]); B.via(BP, 181.6, 112.4)
B.track(BP, .3, [(181.6, 112.4), (187.2, 112.4)], 'B')
B.track(BP, .3, [(181.6, 112.4), (181.3, 112.7), (181.3, 125.9), (183.6, 128.2), (187.2, 128.2)], 'B')
B.track('GND', .5, [(182.75, 117.2), (183.75, 118.2)], 'B'); B.track('GND', .5, [(182.28, 126.0), (184.4, 123.88)], 'B')   # contact pad -> existing vias
if len(sys.argv) > 3:
    for seg in json.load(open(sys.argv[3])):
        if seg[0] == 'V': B.via(VB, *seg[1:])
        else: B.track(VB, .2, seg[1], seg[0])
B.save(sys.argv[2])
