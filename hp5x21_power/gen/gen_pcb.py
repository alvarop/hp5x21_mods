#!/usr/bin/env python3
"""Build hp5x21_power.kicad_pcb from the schematic netlist with KiCad's pcbnew API.

Footprints are linked to their schematic symbols (path = /<symbol uuid>) so that
"Update PCB from Schematic" keeps them. Placement, outline and GND pours are set here;
routing is left for review. Usage: gen_pcb.py <netlist> <out.kicad_pcb>

v1.1: card connector + NCH8200HV on top; the hand-soldered SMD passives on the bottom, under the module
between its pins (C1-C3 across VIN/GND, R4/R5 down the VOUT/GND column).
"""
import re, sys, pcbnew

NET = sys.argv[1]
OUT = sys.argv[2]
LIBDIRS = {
    'alvarop': '/home/alvaro/code/kicad6/footprints/alvarop.pretty',
    'easyeda': '/home/alvaro/code/kicad6/footprints/easyeda.pretty',
}
STD = '/usr/share/kicad/footprints/{}.pretty'
MM = pcbnew.FromMM

# ---- parse netlist ----------------------------------------------------------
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
        ds=(re.search(r'\n\t\t\t\(datasheet "([^"]*)"\)', body) or [None, ''])[1],
    )
nets = {}
for m in re.finditer(r'\(net\s*\(code "(\d+)"\)\s*\(name "([^"]*)"\)(?:\s*\(class "([^"]*)"\))?(.*?)\n\t\t\)', s, re.S):
    name, cls, body = m.group(2), m.group(3), m.group(4)
    nodes = re.findall(r'\(ref "([^"]+)"\)\s*\(pin "([^"]+)"\)', body)
    nets[name] = (cls, nodes)
print(len(comps), 'components,', len(nets), 'nets')

# ---- board ------------------------------------------------------------------
b = pcbnew.BOARD()
b.SetCopperLayerCount(2)
ds = b.GetDesignSettings()

netinfo = {}
for name in nets:
    n = pcbnew.NETINFO_ITEM(b, name)
    b.Add(n)
    netinfo[name] = n
pad_net = {}
for name, (cls, nodes) in nets.items():
    for ref, pin in nodes:
        pad_net[(ref, pin)] = name

# placement: ref -> (x, y, rot, side); SMD: the pad-1 position is given instead of the centre (see below)
X0, Y0, W, H = 102.5, 101.0, 49.0, 31.5
U1X, U1Y = 119.08, 115.5            # module pin 1 (VIN): straight below the J2 pin 1 / 2 gap, where +5V comes down from J2-B
P = {
    'J2': (127.0, 107.0, 0, 'F'),   # EDAC 305-012 along the top edge; the A4 card plugs in here
    'U1': (U1X, U1Y, 0, 'F'),       # NCH8200HV, pin 1 (VIN) top-left, pin 3 (VOUT) top-right
    'J3': (U1X - 5.08, U1Y, 0, 'F'),  # backup 5V header, pin 1 in line with VIN, pin 2 (GND) further west
    'TP3': (U1X + 21.42, U1Y, 0, 'F'),  # HV test point, in line with VOUT
    # bottom: caps hang below the VIN -> GND pin pair, 100n nearest the pins; pad 1 (+5V) up
    'C3': (U1X + 2.42, 118.27, 0, 'B'),
    'C1': (U1X + 4.82, 118.27, 0, 'B'),
    'C2': (U1X + 7.22, 118.27, 0, 'B'),
    # bleeder straight down the VOUT (pin 3) -> GND (pin 4) column; pad 1 up
    'R4': (U1X + 15.24, 117.6, 0, 'B'),
    'R5': (U1X + 15.24, 123.3, 0, 'B'),
}
WANT = {  # direction pad 2 must lie from pad 1
    'J3': (-1, 0), 'C1': (0, 1), 'C2': (0, 1), 'C3': (0, 1), 'R4': (0, 1), 'R5': (0, 1)}

for ref, c in sorted(comps.items()):
    lib, name = c['footprint'].split(':')
    path = LIBDIRS.get(lib, STD.format(lib))
    fp = pcbnew.FootprintLoad(path, name)
    assert fp, c['footprint']
    fp.SetReference(ref)
    fp.SetValue(c['value'])
    fp.SetFPIDAsString(c['footprint'])
    fp.GetField('Description').SetText(c['desc'])
    fp.GetField('Datasheet').SetText(c['ds'])
    fp.SetPath(pcbnew.KIID_PATH('/' + c['uuid']))
    fp.SetSheetname('Root')
    fp.SetSheetfile('hp5x21_power.kicad_sch')
    for k in ('LCSC', 'MPN', 'Manufacturer'):
        if c['props'].get(k):
            fp.SetField(k, c['props'][k])
            f = fp.GetField(k)
            if f:
                f.SetVisible(False)
    x, y, rot, side = P[ref]
    b.Add(fp)
    if side == 'B':
        fp.Flip(fp.GetPosition(), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
    fp.SetOrientationDegrees(rot)
    if ref in WANT:                 # turn until pad 2 lies in the wanted direction from pad 1
        for rot in (0, 90, 180, 270):
            fp.SetOrientationDegrees(rot)
            p1, p2 = [q.GetPosition() for q in sorted(fp.Pads(), key=lambda q: q.GetNumber())[:2]]
            d = (p2.x - p1.x, p2.y - p1.y)
            if (d[0] > 0) - (d[0] < 0) == WANT[ref][0] and (d[1] > 0) - (d[1] < 0) == WANT[ref][1]:
                break
        else:
            raise SystemExit(ref)
    fp.SetPosition(pcbnew.VECTOR2I(MM(x), MM(y)))
    if ref in WANT or ref in ('U1', 'J2', 'TP3'):   # (x, y) is pad 1: shift so it lands there
        p1 = [q for q in fp.Pads() if q.GetNumber() == '1'][0].GetPosition()
        fp.Move(pcbnew.VECTOR2I(MM(x) - p1.x, MM(y) - p1.y)) if ref != 'J2' else None
    for pad in fp.Pads():
        n = pad_net.get((ref, pad.GetNumber()))
        if n:
            pad.SetNet(netinfo[n])
    if ref in ('J3', 'TP3'):
        fp.SetExcludedFromBOM(True)        # unpopulated / test point (in_bom no in the schematic)
    if ref in ('J2', 'U1', 'J3', 'TP3'):
        fp.SetExcludedFromPosFiles(True)   # hand-soldered THT

# reference designators (x, y, angle): caps labelled below, bleeder to the west, J3 / TP3 above
REF = {'C3': (U1X + 2.42, 121.9, 0), 'C1': (U1X + 4.82, 121.9, 0), 'C2': (U1X + 7.22, 121.9, 0),
       'R4': (U1X + 13.0, 119.15, 0), 'R5': (U1X + 13.0, 124.85, 0),
       'J3': (U1X - 6.35, 113.2, 0), 'TP3': (U1X + 21.42, 112.9, 0)}
for fp in b.GetFootprints():
    if fp.GetReference() in REF:
        x, y, a = REF[fp.GetReference()]
        t = fp.Reference()
        t.SetTextAngleDegrees(a)
        t.SetTextSize(pcbnew.VECTOR2I(MM(0.8), MM(0.8)))
        t.SetTextThickness(MM(0.12))
        t.SetPosition(pcbnew.VECTOR2I(MM(x), MM(y)))

# ---- outline (rounded rectangle) ---------------------------------------------
def seg(x1, y1, x2, y2, layer=pcbnew.Edge_Cuts, w=0.1):
    sh = pcbnew.PCB_SHAPE(b)
    sh.SetShape(pcbnew.SHAPE_T_SEGMENT)
    sh.SetStart(pcbnew.VECTOR2I(MM(x1), MM(y1)))
    sh.SetEnd(pcbnew.VECTOR2I(MM(x2), MM(y2)))
    sh.SetLayer(layer)
    sh.SetWidth(MM(w))
    b.Add(sh)

def arc(cx, cy, sx, sy, ang):
    sh = pcbnew.PCB_SHAPE(b)
    sh.SetShape(pcbnew.SHAPE_T_ARC)
    sh.SetCenter(pcbnew.VECTOR2I(MM(cx), MM(cy)))
    sh.SetStart(pcbnew.VECTOR2I(MM(sx), MM(sy)))
    sh.SetArcAngleAndEnd(pcbnew.EDA_ANGLE(ang, pcbnew.DEGREES_T), True)
    sh.SetLayer(pcbnew.Edge_Cuts)
    sh.SetWidth(MM(0.1))
    b.Add(sh)

r = 2.0
x1, y1, x2, y2 = X0, Y0, X0 + W, Y0 + H
seg(x1 + r, y1, x2 - r, y1); seg(x2, y1 + r, x2, y2 - r)
seg(x2 - r, y2, x1 + r, y2); seg(x1, y2 - r, x1, y1 + r)
arc(x2 - r, y1 + r, x2 - r, y1, 90)
arc(x2 - r, y2 - r, x2, y2 - r, 90)
arc(x1 + r, y2 - r, x1 + r, y2, 90)
arc(x1 + r, y1 + r, x1, y1 + r, 90)

# ---- silkscreen text ---------------------------------------------------------------
def text(t, x, y, size=1.0, layer=pcbnew.F_SilkS, bold=False, thick=0.15):
    tx = pcbnew.PCB_TEXT(b)
    if layer == pcbnew.B_SilkS:
        tx.SetMirrored(True)
    tx.SetText(t)
    tx.SetPosition(pcbnew.VECTOR2I(MM(x), MM(y)))
    tx.SetLayer(layer)
    tx.SetTextSize(pcbnew.VECTOR2I(MM(size), MM(size)))
    tx.SetTextThickness(MM(thick))
    tx.SetBold(bold)
    b.Add(tx)

text('HP5x21 POWER', 110.0, 124.5, 1.2, bold=True, thick=0.2)
text('v1.1  2026-12', 110.0, 126.5, 0.8, thick=0.12)
text('+5V', U1X - 5.08, U1Y + 2.0, 0.8, thick=0.12)
text('GND', U1X - 7.62, U1Y + 2.0, 0.8, thick=0.12)
text('HV', U1X + 21.42, U1Y + 2.0, 0.8, thick=0.12)
text('170V!', U1X + 21.42, 124.5, 1.2, bold=True, thick=0.2)
text('A4 XA4 (B=+5V E=GND 6=HV)', 127.0, 113.0, 0.7, layer=pcbnew.B_SilkS, thick=0.12)

# ---- GND pours on both layers -----------------------------------------------------
def zone(layer):
    z = pcbnew.ZONE(b)
    z.SetLayer(layer)
    z.SetNet(netinfo['GND'])
    z.SetLocalClearance(MM(0.3))
    z.SetMinThickness(MM(0.25))
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
    z.SetThermalReliefGap(MM(0.3))
    z.SetThermalReliefSpokeWidth(MM(0.5))
    ol = z.Outline()
    ol.NewOutline()
    m = 0.3
    for px, py in ((x1 + m, y1 + m), (x2 - m, y1 + m), (x2 - m, y2 - m), (x1 + m, y2 - m)):
        ol.Append(MM(px), MM(py))
    b.Add(z)
zone(pcbnew.F_Cu)
zone(pcbnew.B_Cu)

filler = pcbnew.ZONE_FILLER(b)
filler.Fill(b.Zones())
b.SetFileName(OUT)
pcbnew.SaveBoard(OUT, b)
print('saved', OUT, '- now run refill.py on it (the net classes load from the .kicad_pro with the board)')
