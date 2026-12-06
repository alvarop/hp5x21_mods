#!/usr/bin/env python3
"""Update the hand-placed board in place: sync with the schematic netlist (new parts, values, fields, nets,
JP2->JP1) and apply the agreed placement tweaks. Usage: pcbupd.py netlist board.kicad_pcb"""
import re, sys, pcbnew

NET, PCB = sys.argv[1], sys.argv[2]
MM = pcbnew.FromMM
LIBDIRS = {'alvarop': '/home/alvaro/code/kicad6/footprints/alvarop.pretty',
           'easyeda': '/home/alvaro/code/kicad6/footprints/easyeda.pretty'}
STD = '/usr/share/kicad/footprints/{}.pretty'

s = open(NET).read()
comps = {}
for m in re.finditer(r'\(comp\s*\(ref "([^"]+)"\)(.*?)\n\t\t\)\n', s, re.S):
    ref, body = m.group(1), m.group(2)
    comps[ref] = dict(
        value=re.search(r'\(value "([^"]*)"\)', body).group(1),
        footprint=re.search(r'\(footprint "([^"]*)"\)', body).group(1),
        uuid=re.search(r'\n\t\t\t\(tstamps "([^"]*)"\)', body).group(1),
        props=dict(re.findall(r'\(property\s*\(name "([^"]*)"\)\s*\(value "([^"]*)"\)', body)),
        desc=(re.search(r'\n\t\t\t\(description "([^"]*)"\)', body) or [None, ''])[1])
nets = {}
for m in re.finditer(r'\(net\s*\(code "(\d+)"\)\s*\(name "([^"]*)"\)(?:\s*\(class "([^"]*)"\))?(.*?)\n\t\t\)', s, re.S):
    nets[m.group(2)] = re.findall(r'\(ref "([^"]+)"\)\s*\(pin "([^"]+)"\)', m.group(4))
pad_net = {(r, p): name for name, nodes in nets.items() for r, p in nodes}

b = pcbnew.LoadBoard(PCB)
netinfo = {}
for name in nets:
    n = b.FindNet(name)
    if not n:
        n = pcbnew.NETINFO_ITEM(b, name); b.Add(n)
    netinfo[name] = n

fps = {f.GetReference(): f for f in b.Footprints()}
by_path = {f.GetPath().AsString().strip('/'): f for f in b.Footprints()}

# ---- sync -----------------------------------------------------------------------------------------
added = []
for ref, c in sorted(comps.items()):
    f = by_path.get(c['uuid']) or fps.get(ref)
    if f is None:
        lib, name = c['footprint'].split(':')
        f = pcbnew.FootprintLoad(LIBDIRS.get(lib, STD.format(lib)), name)
        f.SetFPIDAsString(c['footprint']); f.SetPath(pcbnew.KIID_PATH('/' + c['uuid']))
        f.SetSheetname('Root'); f.SetSheetfile('hp5x21_interface_v2.kicad_sch')
        b.Add(f); added.append(ref)
    if f.GetReference() != ref:
        print('rename', f.GetReference(), '->', ref)
        f.SetReference(ref)
    f.SetValue(c['value'])
    f.GetField('Description').SetText(c['desc'])
    for k in ('LCSC', 'MPN', 'Manufacturer'):
        if c['props'].get(k):
            f.SetField(k, c['props'][k]); f.GetField(k).SetVisible(False)
    for pad in f.Pads():
        n = pad_net.get((ref, pad.GetNumber()))
        if n and pad.GetNetname() != n:
            if pad.GetNetname():
                print(f'  net {ref}.{pad.GetNumber()}: {pad.GetNetname()} -> {n}')
            pad.SetNet(netinfo[n])
    if ref in ('J3', 'J4', 'JP1'):
        f.SetExcludedFromBOM(True); f.SetExcludedFromPosFiles(True)
print('added', added)
fps = {f.GetReference(): f for f in b.Footprints()}
extra = [r for r in fps if r not in comps]
assert not extra, extra


# ---- placement ------------------------------------------------------------------------------------
def pos(ref, x, y, rot=None):
    f = fps[ref]; f.SetPosition(pcbnew.VECTOR2I(MM(x), MM(y)))
    if rot is not None:
        f.SetOrientationDegrees(rot)


def turn180(ref):
    f = fps[ref]; f.SetOrientationDegrees((f.GetOrientationDegrees() + 180) % 360)


def pad_xy(ref, num):
    p = [q for q in fps[ref].Pads() if q.GetNumber() == num][0].GetPosition()
    return p.x / 1e6, p.y / 1e6


def face(ref, net, target, rots):
    """pick the rotation (from rots) that puts the pad on `net` closest to target (x, y)"""
    best = None
    for r in rots:
        fps[ref].SetOrientationDegrees(r)
        p = [q for q in fps[ref].Pads() if q.GetNetname() == net][0].GetPosition()
        d = (p.x / 1e6 - target[0]) ** 2 + (p.y / 1e6 - target[1]) ** 2
        if best is None or d < best[0]:
            best = (d, r)
    fps[ref].SetOrientationDegrees(best[1])


# U2: pins up, toward D5/D6/C1 (VIN = pin 3) and the MCU; C1 right at VIN
turn180('U2')
vin = pad_xy('U2', '3')
pos('C1', 185.8, 130.6); face('C1', '/+5V_LDO', vin, (90, -90))
# flips that shorten connections
for r in ('C35', 'D4', 'J4'):
    turn180(r)
# MCU right side: pins 70-74 are unused (flash is in the package) -> room for R6, C12, C14
pos('C14', 154.25, 126.95); face('C14', '+3V3', pad_xy('U1', '76'), (0, 180))
pos('R6', 154.25, 128.2); face('R6', '/QSPI_SS', pad_xy('U1', '75'), (0, 180))
pos('C12', 154.25, 129.45); face('C12', '+3V3', pad_xy('U1', '69'), (0, 180))
# MCU top row decoupling, ~1 mm from the pins
for ref, pin in (('C17', '15'), ('C8', '10'), ('C15', '5')):
    x, _ = pad_xy('U1', pin)
    net = [q.GetNetname() for q in fps[ref].Pads() if q.GetNetname() != 'GND'][0]
    pos(ref, x, 122.65); face(ref, net, pad_xy('U1', pin), (90, -90))
# MCU bottom row: decoupling + ADC filter caps
for ref, x, pin in (('C18', 143.64, '41'), ('C16', 146.6, '50'), ('C11', 147.65, '51'),
                    ('C56', 149.5, '53'), ('C57', 150.55, '54'), ('C20', 151.74, '60')):
    net = [q for q in fps[ref].Pads() if q.GetNetname() != 'GND'][0].GetNetname()
    pos(ref, x, 136.35); face(ref, net, pad_xy('U1', pin), (90, -90))
# status LED grouped with the power LEDs
pos('R32', 173.6, 121.0); pos('D2', 176.3, 121.0)
face('D2', '/LED_A', pad_xy('R32', '2'), (0, 180))
face('R32', '/LED_A', pad_xy('D2', [q.GetNumber() for q in fps['D2'].Pads() if q.GetNetname() == '/LED_A'][0]), (0, 180))

pcbnew.SaveBoard(PCB, b)
print('saved')
