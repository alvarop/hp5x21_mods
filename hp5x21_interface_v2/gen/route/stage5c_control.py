#!/usr/bin/env python3
"""Stage 5c: control / misc signals. Edits the board in place. F.Cu wherever the net can stay on top without
crossing; a B.Cu hop only where a crossing is unavoidable:
- ~OE: U1 pin 80 -> B.Cu: R17 (pull-up) and the three shifter pin-22 vias (one B.Cu line at y 119.7).
- A4_EN (pin 79) and LED (pin 78, GPIO1) run east with ~OE between the IC1 bus and the USB pair. LED stays on
  F.Cu to R32; A4_EN hops under the +5V_A4 feed (TP2 -> R15) to R12 / U3 EN.
- ~USB_BOOT: R6 (right of U1) -> SW1 (left of U1): B.Cu under U1.
- SWCLK / SWDIO / RUN: the radio bus leaves U1 below them, heading west, so they cross it on B.Cu to J3;
  RUN carries on to SW2.
- Radio (WL_ON/CS/DATA/CLK): F.Cu bus west under the crystal and J3, north along the RM2's east side.
  R30/R31 turn 180 deg (DATA side down) so DO and DATA don't cross. WL_IRQ hops over CS/ON on B.Cu
  (the RM2 has IRQ between CS and ON, so one crossing is inherent).
- VBUS_SNS / A4_SNS: F.Cu along the bottom edge out of the filter caps, B.Cu north past the USB pair,
  F.Cu into the dividers.
- Short local nets (switch pads, LED anodes, U3 CT)."""
import sys, pcbnew
from rlib import Board
from viaplace import via_ok

B = Board(sys.argv[1])
b = B.b
P = B.pad
W, TH = 0.2, 0.15
M = pcbnew.FromMM


def via(net, x, y):
    ok = via_ok(b, net, x, y)
    assert ok is True, (net, x, y, via_ok(b, net, x, y, why=True))
    B.via(net, x, y)


def F(net, pts, w=W):
    B.track(net, w, pts)


def Bc(net, pts, w=W):
    B.track(net, w, pts, 'B')


def drop_pad_stubs(ref, num):
    p = [q for q in b.FindFootprintByReference(ref).Pads() if q.GetNumber() == str(num)][0]
    for t in list(b.GetTracks()):
        if t.GetClass() == 'PCB_TRACK' and p.GetPosition() in (t.GetStart(), t.GetEnd()):
            b.Delete(t)


def stub_end(ref, num):
    """(x, y) of the free end of the stage-2 stub on pad ref.num"""
    p = [q for q in b.FindFootprintByReference(ref).Pads() if q.GetNumber() == str(num)][0]
    for t in b.GetTracks():
        if t.GetClass() == 'PCB_TRACK':
            if t.GetStart() == p.GetPosition():
                return t.GetEnd().x / 1e6, t.GetEnd().y / 1e6
            if t.GetEnd() == p.GetPosition():
                return t.GetStart().x / 1e6, t.GetStart().y / 1e6
    raise KeyError((ref, num))


# R30/R31 180 deg: DATA pads down, DO / IRQ pads up
for r in ('R30', 'R31'):
    fp = b.FindFootprintByReference(r)
    fp.SetOrientationDegrees(fp.GetOrientationDegrees() + 180)

drop_pad_stubs('U1', 40)                # GPIO32 no longer used (LED moved to GPIO1)
assert abs(P('R30', 2)[1] - 127.71) < 0.01 and abs(P('R30', 1)[1] - 126.69) < 0.01, (P('R30', 1), P('R30', 2))

# ======================================================================================================
# Right column: ~OE (80), A4_EN (79), LED (78): up-right together, east between the IC1 bus and the USB pair
# ======================================================================================================
ROW_OE, ROW_EN, ROW_LED = 123.1, 123.55, 124.05
grp = [(80, '/~{OE}', 278.7, ROW_OE), (79, '/A4_EN', 279.2, ROW_EN), (78, '/LED', 279.7, ROW_LED)]
for pin, net, k, row in grp:
    drop_pad_stubs('U1', pin)
    px, py = P('U1', pin)
    xs = k - py
    F(net, [(px, py), (xs, py)], TH)
    F(net, [(xs, py), (k - row, row)])
# ~OE: row east past the IC1 bus, via, B.Cu
OEV = (158.5, 122.7)
F('/~{OE}', [(278.7 - ROW_OE, ROW_OE), (OEV[0] - 0.4, ROW_OE), OEV])
via('/~{OE}', *OEV)
r17 = P('R17', 2)
R17V = (r17[0], 115.6)
via('/~{OE}', *R17V)
F('/~{OE}', [r17, R17V])
YOE = 119.7
oe_x = sorted(P(ic, 22)[0] for ic in ('IC1', 'IC2', 'IC3'))
xs_ = sorted(oe_x + [R17V[0], OEV[0]])                  # every junction is a vertex of the line
Bc('/~{OE}', [(x, YOE) for x in xs_])
for x in oe_x:
    Bc('/~{OE}', [(x, 119.0), (x, YOE)])
Bc('/~{OE}', [R17V, (R17V[0], YOE)])
Bc('/~{OE}', [OEV, (OEV[0], YOE)])

# A4_EN: row east, via, B.Cu north between the +5V_A4 and +5V trunks, via, F.Cu to R12 and U3 EN
ENV1, ENV2 = (171.97, ROW_EN), (171.97, 115.0)
F('/A4_EN', [(279.2 - ROW_EN, ROW_EN), ENV1])
via('/A4_EN', *ENV1); via('/A4_EN', *ENV2)
Bc('/A4_EN', [ENV1, ENV2])
r12, u3en = P('R12', 1), P('U3', 3)
F('/A4_EN', [ENV2, (ENV2[0], r12[1] + (r12[0] - ENV2[0])), r12])
F('/A4_EN', [r12, (r12[0] + (u3en[1] - r12[1]), u3en[1]), u3en])

# LED: row east, up-right, straight up into R32
r32 = P('R32', 1)
F('/LED', [(279.7 - ROW_LED, ROW_LED), (r32[0] - (ROW_LED - 123.2), ROW_LED), (r32[0], 123.2), r32])

# ======================================================================================================
# ~USB_BOOT: R6 -> B.Cu under U1 -> SW1
# ======================================================================================================
r6 = P('R6', 2)
UBV = (r6[0] + 0.775, r6[1])
via('/~{USB_BOOT}', *UBV)
F('/~{USB_BOOT}', [r6, UBV])
sw1a, sw1b = P('SW1', 1), P('SW1', 2)
SWV = (sw1a[0] + 0.9, sw1a[1])
via('/~{USB_BOOT}', *SWV)
F('/~{USB_BOOT}', [sw1b, sw1a, SWV])
YB_ = 126.3
Bc('/~{USB_BOOT}', [UBV, (UBV[0] - (UBV[1] - YB_), YB_), (SWV[0] + (YB_ - SWV[1]), YB_), SWV])   # above U1's EP vias

# ======================================================================================================
# SWD + RUN: vias west of the left column, B.Cu to J3 (and RUN on to SW2)
# ======================================================================================================
# SWCLK angles down-left clear of the +1V1 via / C10; SWDIO steps out under it; RUN's via sits inside the pin
# ring (all three keep clear of the 0.6 mm +1V1 trunk on In2 at y 130.3)
sv = {'/SWCLK': (139.8, 131.9), '/SWDIO': (141.55, 131.0), '/RUN': (143.265, 131.3)}
for pin, net in ((33, '/SWCLK'), (34, '/SWDIO'), (35, '/RUN')):
    drop_pad_stubs('U1', pin)
px, py = P('U1', 33)
F('/SWCLK', [(px, py), (sv['/SWCLK'][0] + (sv['/SWCLK'][1] - py), py), sv['/SWCLK']], TH)
px, py = P('U1', 34)
F('/SWDIO', [(px, py), (sv['/SWDIO'][0] + 0.1, py), sv['/SWDIO']], TH)
F('/RUN', [P('U1', 35), sv['/RUN']], TH)
for net, v in sv.items():
    via(net, *v)
j2_, j4_, j3_ = P('J3', 2), P('J3', 4), P('J3', 3)
JV2, JV4 = (j2_[0], 134.45), (j4_[0], 134.45)
JV3 = (j3_[0], 137.35)
for net, v, pd in (('/SWDIO', JV2, j2_), ('/SWCLK', JV4, j4_), ('/RUN', JV3, j3_)):
    via(net, *v)
    F(net, [v, pd])
x0, y0 = sv['/SWCLK']
Bc('/SWCLK', [(x0, y0), (JV4[0], y0 + (x0 - JV4[0])), JV4])
x0, y0 = sv['/SWDIO']
Bc('/SWDIO', [(x0, y0), (JV2[0] + (JV2[1] - y0), y0), JV2])
x0, y0 = sv['/RUN']
YR = 137.75
sw2a, sw2b = P('SW2', 1), P('SW2', 2)
SW2V = (sw2a[0], 131.5)
via('/RUN', *SW2V)
F('/RUN', [sw2b, sw2a]); F('/RUN', [sw2a, SW2V])
XR = 141.6
Bc('/RUN', [(x0, y0), (XR, y0 + (x0 - XR)), (XR, YR - 0.4), (XR - 0.4, YR), (JV3[0] + 0.4, YR), JV3])
Bc('/RUN', [(JV3[0] + 0.4, YR), (SW2V[0] + (YR - SW2V[1]), YR), SW2V])
# RUN_SW: SW2 pads 3/4 and R4
sw2c, sw2d, r4 = P('SW2', 3), P('SW2', 4), P('R4', 1)
F('/RUN_SW', [sw2d, sw2c]); F('/RUN_SW', [sw2c, (sw2c[0], r4[1])])

# ======================================================================================================
# Radio bus: pins 36..39 down-left off the QFN, west under the crystal / above J3, north along the RM2
# ======================================================================================================
wl = [(36, '/WL_ON', 273.4, 132.75), (37, '/WL_CS', 273.9, 133.1), (38, '/WL_DATA', 274.4, 133.45), (39, '/WL_CLK', 274.9, 133.8)]
XV = {'/WL_CLK': 117.85, '/WL_DATA': P('R30', 2)[0], '/WL_CS': 120.8, '/WL_ON': 121.3}
for pin, net, k, row in wl:
    drop_pad_stubs('U1', pin)
    px, py = P('U1', pin)
    xs = k - py
    xv = XV[net]
    F(net, [(px, py), (xs, py)], TH)
    F(net, [(xs, py), (k - row, row), (xv + 0.5, row), (xv, row - 0.5)])
# CLK -> U5.3
u53 = P('U5', 3)
F('/WL_CLK', [(XV['/WL_CLK'], 133.3), (XV['/WL_CLK'], u53[1] + (XV['/WL_CLK'] - 116.8)), (116.8, u53[1]), u53])
# DATA -> R30.2, R31.2, U5.5
r30d, r31d, u55 = P('R30', 2), P('R31', 2), P('U5', 5)
F('/WL_DATA', [(r30d[0], 132.95), r30d])
F('/WL_DATA', [r30d, r31d])
F('/WL_DATA', [r30d, (r30d[0] - (r30d[1] - u55[1]), u55[1]), u55])
# DO: R30.1 -> U5.6
r30o, u56 = P('R30', 1), P('U5', 6)
F('/WL_DO', [r30o, (u56[0] + 0.87 + (r30o[1] - u56[1]), r30o[1]), (u56[0] + 0.87, u56[1]), u56])
# C42's +3V3 via (stage 3 put it south, where ON comes down into U5.13): move it east
for t in list(b.GetTracks()):
    q = t.GetPosition() if t.GetClass() == 'PCB_VIA' else None
    if t.GetNetname() == '+3V3' and ((q and abs(q.x / 1e6 - 106.0) < 0.01 and abs(q.y / 1e6 - 120.98) < 0.01) or
                                     (t.GetClass() == 'PCB_TRACK' and abs(t.GetStart().x / 1e6 - 106.0) < 0.01 and
                                      abs(t.GetEnd().x / 1e6 - 106.0) < 0.01 and max(t.GetStart().y, t.GetEnd().y) / 1e6 > 120.9)):
        b.Delete(t)
from viaplace import place_near_pad
place_near_pad(B, 'C42', 1, ['E', 'W'])

# CS / ON up the east side, west over the RM2's top row
ROW_CS, ROW_ON = 121.5, 120.9
u59 = P('U5', 9)
xc = XV['/WL_CS']
F('/WL_CS', [(xc, 132.6), (xc, ROW_CS + 0.5), (xc - 0.5, ROW_CS), (u59[0] + 0.5, ROW_CS), (u59[0], ROW_CS + 0.5), u59])
xo = XV['/WL_ON']
u512, u513 = P('U5', 12), P('U5', 13)
F('/WL_ON', [(xo, 132.25), (xo, ROW_ON + 0.6), (xo - 0.6, ROW_ON), (u512[0] + 0.5, ROW_ON), (u513[0] + 0.5, ROW_ON), (u513[0], ROW_ON + 0.5), u513])
F('/WL_ON', [(u512[0] + 0.5, ROW_ON), (u512[0], ROW_ON + 0.5), u512])
# IRQ: R31.1 -> via -> B.Cu -> via above U5.10
r31i, u510 = P('R31', 1), P('U5', 10)
IV1, IV2 = (r31i[0], 126.1), (u510[0], 121.5)
via('/WL_IRQ', *IV1); via('/WL_IRQ', *IV2)
F('/WL_IRQ', [r31i, IV1]); F('/WL_IRQ', [IV2, u510])
Bc('/WL_IRQ', [IV1, (IV1[0] - (IV1[1] - IV2[1]), IV2[1]), IV2])

# ======================================================================================================
# ADC sense lines: F.Cu out of the filter caps along the bottom edge, B.Cu north, F.Cu into the dividers
# ======================================================================================================
YA, YV_ = 137.9, 138.4
c56, c57 = P('C56', 1), P('C57', 1)
# A4_SNS: down between C57 and C20, east, via, B.Cu north (between J4's pads, past C51), via, F.Cu to R15/R16
XA = (c57[0] + P('C20', 1)[0]) / 2
F('/A4_SNS', [c57, (XA - 0.25, c57[1]), (XA, c57[1] + 0.25), (XA, YA - 0.3), (XA + 0.3, YA), (164.73, YA)])
AV1, AV2 = (164.73, YA), (165.2, 115.0)
via('/A4_SNS', *AV1); via('/A4_SNS', *AV2)
Bc('/A4_SNS', [AV1, (164.73, 119.5), (165.2, 119.03), AV2])
r15, r16 = P('R15', 2), P('R16', 1)
F('/A4_SNS', [AV2, (AV2[0] + (AV2[1] - r15[1]), r15[1]), r15])
F('/A4_SNS', [r15, (r15[0] + 0.35, r15[1]), (169.4, r15[1] + 0.25), (169.4, r16[1] - 0.25), (169.65, r16[1]), r16])
# VBUS_SNS: down west of C56, east under A4_SNS, via, B.Cu north (west of J1), via, F.Cu over R32/D2 to R13/R14
F('/VBUS_SNS', [(148.44, c56[1]), (148.44, YV_ - 0.3), (148.74, YV_), (166.3, YV_)])
VV1, VV2 = (166.3, YV_), (168.5, 122.4)
via('/VBUS_SNS', *VV1); via('/VBUS_SNS', *VV2)
Bc('/VBUS_SNS', [VV1, (166.3, VV2[1] + (VV2[0] - 166.3)), VV2])
r13, r14 = P('R13', 2), P('R14', 1)
YS = 120.0
F('/VBUS_SNS', [VV2, (VV2[0], YS + 0.4), (VV2[0] + 0.4, YS), (r13[0] - 0.4, YS), (r13[0], YS + 0.4), r13])
F('/VBUS_SNS', [r13, (r13[0] + 0.35, r13[1]), (r13[0] + 0.6, r13[1] + 0.25), (r13[0] + 0.6, r14[1] - 0.25),
                (r13[0] + 0.85, r14[1]), r14])

# ======================================================================================================
# Short local links
# ======================================================================================================
F('/LED_A', [P('R32', 2), P('D2', 2)])
F('/LEDA4_A', [P('R34', 2), P('D4', 2)])
r33, d3 = P('R33', 2), P('D3', 2)
F('/LED5V_A', [r33, (r33[0], d3[1] + (d3[0] - r33[0])), d3])
u36, c32 = P('U3', 6), P('C32', 1)
F('Net-(U3-CT)', [u36, (c32[0] - (u36[1] - c32[1]), u36[1]), c32])

B.save(sys.argv[1])
print('stage 5c done')
