#!/usr/bin/env python3
"""Add and place the RTC parts (U6, C58, C59, R35-R37 on top; BT1 on the back). Placement only, no routing.
Moves nothing that is already on the board. Run once. Usage: place_rtc.py netlist board.kicad_pcb"""
import re, sys, pcbnew
NET, PCB = sys.argv[1:3]
V = lambda x, y: pcbnew.VECTOR2I(pcbnew.FromMM(x), pcbnew.FromMM(y))
POS = {'U6': (160.6, 133.2, 270), 'C58': (159.7, 135.2, 180), 'C59': (162.05, 130.75, 90),
       'R35': (160.95, 130.75, 270), 'R36': (161.95, 135.65, 90), 'R37': (181.6, 113.6, 90), 'BT1': (187.2, 120.3, 270)}
s = open(NET).read()
comps = {m[1]: m[2] for m in re.finditer(r'\(comp\s*\(ref "([^"]+)"\)(.*?)\n\t\t\)\n', s, re.S)}
pad_net = {}
for m in re.finditer(r'\(net\s*\(code "\d+"\)\s*\(name "([^"]*)"\)(.*?)(?=\n\t\t\(net|\Z)', s, re.S):
    for r, p in re.findall(r'\(ref "([^"]+)"\)\s*\(pin "([^"]+)"\)', m[2]): pad_net[r, p] = m[1]
b = pcbnew.LoadBoard(PCB)
def net(name):
    n = b.FindNet(name)
    if not n:
        n = pcbnew.NETINFO_ITEM(b, name); b.Add(n)
    return n
sheetfile = b.FindFootprintByReference('U5').GetSheetfile(); sheetname = b.FindFootprintByReference('U5').GetSheetname()
for ref, (x, y, rot) in POS.items():
    assert not b.FindFootprintByReference(ref), ref
    c = comps[ref]; g = lambda k: (re.search(r'\n\t\t\t\(%s "([^"]*)"\)' % k, c) or [0, ''])[1]
    lib, name = g('footprint').split(':')
    f = pcbnew.FootprintLoad(f'/usr/share/kicad/footprints/{lib}.pretty', name)
    f.SetFPIDAsString(g('footprint')); f.SetReference(ref); f.SetValue(g('value'))
    f.SetPath(pcbnew.KIID_PATH('/' + g('tstamps'))); f.SetSheetname(sheetname); f.SetSheetfile(sheetfile)
    f.GetField('Datasheet').SetText(g('datasheet')); f.GetField('Description').SetText(g('description'))
    for k, v in re.findall(r'\(property\s*\(name "(LCSC|MPN|Manufacturer)"\)\s*\(value "([^"]*)"\)', c):
        f.SetField(k, v); f.GetField(k).SetVisible(False)
    b.Add(f); f.SetPosition(V(x, y))
    if ref == 'BT1':
        f.Flip(f.GetPosition(), pcbnew.FLIP_DIRECTION_LEFT_RIGHT); f.SetExcludedFromPosFiles(True)
    f.SetOrientationDegrees(rot)
    f.Reference().SetVisible(ref == 'BT1'); f.Value().SetVisible(ref == 'BT1')
    if ref == 'BT1':                                 # open side faces the board edge: the cell slides in from there
        for t, y in ((f.Reference(), 133.6), (f.Value(), 135.1)):
            t.SetLayer(pcbnew.B_SilkS); t.SetKeepUpright(False); t.SetPosition(V(187.2, y)); t.SetTextAngleDegrees(0)
            t.SetTextSize(V(1, 1)); t.SetTextThickness(pcbnew.FromMM(0.15)); t.SetMirrored(True)
    for p in f.Pads():
        if (ref, p.GetNumber()) in pad_net: p.SetNet(net(pad_net[ref, p.GetNumber()]))
for f in b.GetFootprints():                          # GPIO32-34: unconnected-(...) -> RTC nets
    for p in f.Pads():
        n = pad_net.get((f.GetReference(), p.GetNumber()))
        if n and p.GetNetname() != n:
            print(f.GetReference(), p.GetNumber(), p.GetNetname(), '->', n); p.SetNet(net(n))
tb = b.GetTitleBlock(); tb.SetRevision('2.1'); b.SetTitleBlock(tb)
b.BuildConnectivity(); pcbnew.SaveBoard(PCB, b)
for r in POS:
    for p in b.FindFootprintByReference(r).Pads():
        if p.GetNumber(): print(r, p.GetNumber(), p.GetNetname(), round(p.GetPosition().x/1e6, 2), round(p.GetPosition().y/1e6, 2))
