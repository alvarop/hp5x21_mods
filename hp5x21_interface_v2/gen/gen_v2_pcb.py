#!/usr/bin/env python3
"""Build hp5x21_interface_v2.kicad_pcb (placement + outline only, unrouted) from the schematic netlist."""
import json, re, sys, pcbnew
sys.path.insert(0, '/tmp/claude-1000/s/978306234737/scratchpad/gen2')
from v2place import *

NET, OUT = sys.argv[1], sys.argv[2]
A = json.load(open('/tmp/claude-1000/s/978306234737/scratchpad/gen2/assign.json'))
LIBDIRS = {'alvarop': '/home/alvaro/code/kicad6/footprints/alvarop.pretty',
           'easyeda': '/home/alvaro/code/kicad6/footprints/easyeda.pretty'}
STD = '/usr/share/kicad/footprints/{}.pretty'
MM = pcbnew.FromMM
NOPOS = {'J2', 'J3', 'J4', 'JP2', 'U5', 'TP1', 'TP2', 'TP3', 'TP4', 'TP5'}

# ---- netlist ------------------------------------------------------------------------------------
s = open(NET).read()
comps = {}
for m in re.finditer(r'\(comp\s*\(ref "([^"]+)"\)(.*?)\n\t\t\)\n', s, re.S):
    ref, body = m.group(1), m.group(2)
    comps[ref] = dict(
        value=re.search(r'\(value "([^"]*)"\)', body).group(1),
        footprint=re.search(r'\(footprint "([^"]*)"\)', body).group(1),
        uuid=re.search(r'\n\t\t\t\(tstamps "([^"]*)"\)', body).group(1),
        props=dict(re.findall(r'\(property\s*\(name "([^"]*)"\)\s*\(value "([^"]*)"\)', body)),
        desc=(re.search(r'\n\t\t\t\(description "([^"]*)"\)', body) or [None, ''])[1],
        ds=(re.search(r'\n\t\t\t\(datasheet "([^"]*)"\)', body) or [None, ''])[1])
nets = {}
for m in re.finditer(r'\(net\s*\(code "(\d+)"\)\s*\(name "([^"]*)"\)(?:\s*\(class "([^"]*)"\))?(.*?)\n\t\t\)', s, re.S):
    nets[m.group(2)] = re.findall(r'\(ref "([^"]+)"\)\s*\(pin "([^"]+)"\)', m.group(4))
print(len(comps), 'components,', len(nets), 'nets')

b = pcbnew.BOARD()
b.SetCopperLayerCount(4)
netinfo = {}
for name in nets:
    n = pcbnew.NETINFO_ITEM(b, name); b.Add(n); netinfo[name] = n
pad_net = {(r, p): name for name, nodes in nets.items() for r, p in nodes}

# ---- placement ------------------------------------------------------------------------------------
P = {}
P['J2'] = J2_POS
for ic, x in A['shifters'].items():
    P[ic] = (x, SHIFTER_Y, A['shifter_rot'])
P.update(cluster_positions())

# RM2: antenna flush with the bottom edge (keep-out rule area is part of the footprint)
P['U5'] = (109.0, Y0 + H - 8.25, 180)
P.update({
    'C40': (102.6, 119.6, 90), 'C41': (104.4, 119.9, 90), 'C42': (106.0, 119.9, 90),
    'R30': (118.6, 127.2, 90), 'R31': (120.0, 127.2, 90),
    'R32': (113.3, 120.0, 0), 'D2': (116.6, 120.0, 180),
    # shifter OE pull-up, near GPIO3
    'R17': (148.2, 122.0, 0),
    # USB-C, ESD, CC, protection, LDO (right, under the A4J1 power pins)
    'J1': (171.0, 133.6, 0),
    'U4': (161.8, 133.2, 90),
    'R10': (166.4, 128.6, 0), 'R11': (175.6, 128.6, 0),
    'F1': (181.0, 128.4, 0),
    'D1': (181.6, 136.4, 0),
    'C30': (184.5, 125.0, 0),
    'U2': (190.5, 133.0, 90),
    'C1': (184.6, 131.6, 90), 'C5': (190.5, 127.2, 0), 'C19': (151.8, 131.2, 90),
    # switched A4 supply, right under A4J1 pin 3/C
    'U3': (175.8, 112.6, 0), 'C32': (179.2, 113.6, 90), 'R12': (172.4, 113.6, 90),
    'C35': (175.6, 116.6, 0),
    'J4': (161.6, 125.6, 90),   # backup 5V wire (unpopulated)
    'JP2': (176.0, 110.1, 180),  # display/counter cut-jumper: U3 VOUT -> A4J1 pin 3
    'D5': (180.6, 131.1, 180), 'D6': (180.6, 133.4, 180),   # LDO diode-OR (cathodes toward C1)
    'R34': (178.6, 117.2, 0), 'D4': (181.2, 117.2, 0),   # A4 output on
    'R33': (176.6, 124.6, 0), 'D3': (179.2, 124.6, 0),   # USB 5V present
    'R13': (154.6, 136.4, 90), 'R14': (155.8, 136.4, 90), 'R15': (157.0, 136.4, 90), 'R16': (158.2, 136.4, 90),
    # boot / reset / SWD (right edge)
    'R6': (153.6, 124.2, 90), 'SW1': (188.5, 117.5, 0), 'SW2': (188.5, 112.5, 0), 'R4': (184.6, 117.0, 90),
    'J3': (131.4, 135.7, 0),   # Tag-Connect next to the MCU SWD pins
    'TP1': (162.0, 121.5, 0), 'TP2': (169.0, 116.6, 0), 'TP3': (165.0, 121.5, 0), 'TP4': (152.8, 128.0, 0), 'TP5': (168.0, 121.5, 0),
})
# shifter decoupling at the pin-1 end: C(VCCA, +5V) next to pin 1, C(VCCB, +3V3) next to pins 23/24
SH_CAPS = {'IC1': ('C50', 'C51'), 'IC2': ('C52', 'C53'), 'IC3': ('C54', 'C55')}

for ref, c in sorted(comps.items()):
    lib, name = c['footprint'].split(':')
    fp = pcbnew.FootprintLoad(LIBDIRS.get(lib, STD.format(lib)), name)
    assert fp, c['footprint']
    fp.SetReference(ref); fp.SetValue(c['value']); fp.SetFPIDAsString(c['footprint'])
    fp.GetField('Description').SetText(c['desc']); fp.GetField('Datasheet').SetText(c['ds'])
    fp.SetPath(pcbnew.KIID_PATH('/' + c['uuid'])); fp.SetSheetname('Root'); fp.SetSheetfile('hp5x21_interface_v2.kicad_sch')
    for k in ('LCSC', 'MPN', 'Manufacturer'):
        if c['props'].get(k):
            fp.SetField(k, c['props'][k]); fp.GetField(k).SetVisible(False)
    b.Add(fp)
    if ref in P:
        pos = P[ref]
        fp.SetPosition(pcbnew.VECTOR2I(MM(pos[0]), MM(pos[1])))
        if len(pos) > 3 and pos[3]:
            fp.Flip(fp.GetPosition(), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
        fp.SetOrientationDegrees(pos[2])
    for pad in fp.Pads():
        n = pad_net.get((ref, pad.GetNumber()))
        if n:
            pad.SetNet(netinfo[n])
    if ref in NOPOS:
        fp.SetExcludedFromPosFiles(True)
    if ref in ('J3', 'J4', 'JP2'):
        fp.SetExcludedFromBOM(True)

for ic, (ca, cb) in SH_CAPS.items():
    f = b.FindFootprintByReference(ic)
    p1 = [p for p in f.Pads() if p.GetNumber() == '1'][0].GetPosition()
    sgn = 1 if p1.x > f.GetPosition().x else -1
    x = f.GetPosition().x / 1e6 + sgn * 5.0
    for ref, y in ((ca, SHIFTER_Y - 2.2), (cb, SHIFTER_Y + 2.2)):
        g = b.FindFootprintByReference(ref)
        g.SetPosition(pcbnew.VECTOR2I(MM(x), MM(y))); g.SetOrientationDegrees(90)

missing = [r for r in comps if r not in P and r not in sum(SH_CAPS.values(), ())]
assert not missing, missing

# ---- outline ------------------------------------------------------------------------------------------
def seg(x1, y1, x2, y2, layer=pcbnew.Edge_Cuts, w=0.1):
    sh = pcbnew.PCB_SHAPE(b); sh.SetShape(pcbnew.SHAPE_T_SEGMENT)
    sh.SetStart(pcbnew.VECTOR2I(MM(x1), MM(y1))); sh.SetEnd(pcbnew.VECTOR2I(MM(x2), MM(y2)))
    sh.SetLayer(layer); sh.SetWidth(MM(w)); b.Add(sh)

def arc(cx, cy, sx, sy, ang):
    sh = pcbnew.PCB_SHAPE(b); sh.SetShape(pcbnew.SHAPE_T_ARC)
    sh.SetCenter(pcbnew.VECTOR2I(MM(cx), MM(cy))); sh.SetStart(pcbnew.VECTOR2I(MM(sx), MM(sy)))
    sh.SetArcAngleAndEnd(pcbnew.EDA_ANGLE(ang, pcbnew.DEGREES_T), True)
    sh.SetLayer(pcbnew.Edge_Cuts); sh.SetWidth(MM(0.1)); b.Add(sh)

r = 2.0
x1, y1, x2, y2 = X0, Y0, X0 + W, Y0 + H
seg(x1 + r, y1, x2 - r, y1); seg(x2, y1 + r, x2, y2 - r); seg(x2 - r, y2, x1 + r, y2); seg(x1, y2 - r, x1, y1 + r)
arc(x2 - r, y1 + r, x2 - r, y1, 90); arc(x2 - r, y2 - r, x2, y2 - r, 90)
arc(x1 + r, y2 - r, x1 + r, y2, 90); arc(x1 + r, y1 + r, x1, y1 + r, 90)

def text(t, x, y, size=1.0, layer=pcbnew.F_SilkS, thick=0.15, mirror=False):
    tx = pcbnew.PCB_TEXT(b); tx.SetText(t); tx.SetLayer(layer)
    tx.SetPosition(pcbnew.VECTOR2I(MM(x), MM(y))); tx.SetTextSize(pcbnew.VECTOR2I(MM(size), MM(size)))
    tx.SetTextThickness(MM(thick)); tx.SetMirrored(mirror); b.Add(tx)

text('HP5x21 INTERFACE v2.0', 140.0, 101.6, 1.0)
text('alvarop.com 2026-12', 140.0, 101.6, 1.0, pcbnew.B_SilkS, mirror=True)
text('5V  GND', 162.9, 127.6, 0.6)

pcbnew.SaveBoard(OUT, b)
print('saved', OUT)
