#!/usr/bin/env python3
"""Sync the hand-placed board with the schematic netlist (values, fields, pad nets) WITHOUT touching placement,
and add the inner-layer pours (In1 GND, In2 +3V3) if missing. Usage: pcbsync.py netlist board.kicad_pcb"""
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



# ---- drop nets no longer used (renamed) -------------------------------------------------------------
used = {p.GetNetname() for f in b.Footprints() for p in f.Pads()}

# ---- inner-layer pours -----------------------------------------------------------------------------
X0, Y0, X1, Y1 = 99.95, 99.95, 195.05, 139.05
def rect(z):
    o = z.Outline(); o.NewOutline()
    for x, y in ((X0, Y0), (X1, Y0), (X1, Y1), (X0, Y1)):
        o.Append(MM(x), MM(y))

have = {(z.GetLayer(), z.GetNetname()) for z in b.Zones() if not z.GetIsRuleArea()}
for layer, net, name in ((pcbnew.In1_Cu, 'GND', 'GND_IN1'), (pcbnew.In2_Cu, '+3V3', '3V3_IN2')):
    if (layer, net) in have:
        continue
    z = pcbnew.ZONE(b); z.SetLayer(layer); z.SetNet(b.FindNet(net)); z.SetZoneName(name)
    rect(z)
    z.SetLocalClearance(MM(0.2)); z.SetMinThickness(MM(0.2))
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
    z.SetThermalReliefGap(MM(0.25)); z.SetThermalReliefSpokeWidth(MM(0.3))
    z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
    b.Add(z); print('zone', name)

# RM2 antenna keep-out: the footprint's rule area misses In2.Cu -> board-level copy on In2
if not any(z.GetIsRuleArea() and z.GetZoneName() == 'RM2_ANT_IN2' for z in b.Zones()):
    src = [z for z in fps['U5'].Zones() if z.GetIsRuleArea()][0]
    k = pcbnew.ZONE(b); k.SetIsRuleArea(True); k.SetLayer(pcbnew.In2_Cu); k.SetZoneName('RM2_ANT_IN2')
    k.SetDoNotAllowZoneFills(True); k.SetDoNotAllowTracks(True); k.SetDoNotAllowVias(True)
    k.SetDoNotAllowPads(False); k.SetDoNotAllowFootprints(False)
    k.Outline().AddOutline(src.Outline().Outline(0))
    b.Add(k); print('keepout RM2_ANT_IN2')

pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(PCB, b)
print('saved')
