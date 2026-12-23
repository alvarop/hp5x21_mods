#!/usr/bin/env python3
"""Replace BT1 (CR1220 holder on the back, too tall for the 5321B rear panel) with C60, an optional radial supercap on the front.
Removes BT1, its net's tracks and its two GND stubs. Placement only, no routing. Run once. Usage: place_c60.py netlist board.kicad_pcb

Position, mm from the board's top-left corner: can centred at (89, 21). 9.5 mm is kept clear for the can (9.0 max). Both leads come
out on the back at y = 21, between the printer connector's surround (lower rim y 14-17) and the STD lever (y 26-33), each +/- 2."""
import re, sys, pcbnew
NET, PCB = sys.argv[1:3]
MM = pcbnew.FromMM; V = lambda x, y: pcbnew.VECTOR2I(MM(100 + x), MM(100 + y))
CX, CY, PITCH = 89.0, 21.0, 3.5
s = open(NET).read()
c = re.search(r'\(comp\s*\(ref "C60"\)(.*?)\n\t\t\)\n', s, re.S)[1]; g = lambda k: re.search(r'\n\t\t\t\(%s "([^"]*)"\)' % k, c)[1]
pad_net = {(r, p): m[1] for m in re.finditer(r'\(net\s*\(code "\d+"\)\s*\(name "([^"]*)"\)(.*?)(?=\n\t\t\(net|\Z)', s, re.S)
           for r, p in re.findall(r'\(ref "([^"]+)"\)\s*\(pin "([^"]+)"\)', m[2])}
b = pcbnew.LoadBoard(PCB); assert not b.FindFootprintByReference('C60')

old = b.FindFootprintByReference('BT1'); oldnet = 'Net-(BT1-+)'; gnd = [p for p in old.Pads() if p.GetNetname() == 'GND']
dead = [t for t in b.GetTracks() if t.GetNetname() == oldnet]
dead += [t for t in b.GetTracks() if t.GetClass() == 'PCB_TRACK' and t.GetNetname() == 'GND' and t.GetLayer() == pcbnew.B_Cu
         and any(p.HitTest(t.GetStart()) != p.HitTest(t.GetEnd()) for p in gnd)]
print('removed tracks:', len(dead), sorted({t.GetNetname() for t in dead}))
for t in dead: b.Delete(t)
u = b.FindFootprintByReference('U5'); sheet = u.GetSheetname(), u.GetSheetfile()
b.Delete(old)

lib, name = g('footprint').split(':')
f = pcbnew.FootprintLoad(f'/usr/share/kicad/footprints/{lib}.pretty', name)
f.SetFPIDAsString(g('footprint')); f.SetReference('C60'); f.SetValue(g('value')); f.SetPath(pcbnew.KIID_PATH('/' + g('tstamps')))
f.SetSheetname(sheet[0]); f.SetSheetfile(sheet[1]); f.GetField('Datasheet').SetText(g('datasheet')); f.GetField('Description').SetText(g('description'))
for k, v in re.findall(r'\(property\s*\(name "(MPN|Manufacturer)"\)\s*\(value "([^"]*)"\)', c):
    f.SetField(k, v); f.GetField(k).SetVisible(False)
f.SetDNP(True); f.SetExcludedFromBOM(True); f.SetExcludedFromPosFiles(True)
b.Add(f); f.SetPosition(V(CX - PITCH / 2, CY)); f.Reference().SetVisible(False); f.Value().SetVisible(False)
for r in ('C60', 'R37'):
    for p in b.FindFootprintByReference(r).Pads():
        n = pad_net[r, p.GetNumber()]; q = b.FindNet(n)
        if not q: q = pcbnew.NETINFO_ITEM(b, n); b.Add(q)
        p.SetNet(q); print(r, p.GetNumber(), n, p.GetPosition().x / 1e6 - 100, p.GetPosition().y / 1e6 - 100)
t = pcbnew.PCB_TEXT(b); t.SetText('+'); t.SetLayer(pcbnew.F_SilkS); t.SetPosition(V(CX - 5.7, CY)); t.SetTextSize(V(-98.5, -98.5)); t.SetTextThickness(MM(0.25)); b.Add(t)   # clear of a 9 mm can
b.BuildConnectivity(); pcbnew.SaveBoard(PCB, b)
