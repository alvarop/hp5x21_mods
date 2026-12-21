#!/usr/bin/env python3
"""Power board v1.1 -> v1.2 placement. Run once on the committed v1.1 board, then route.

- Outline 46.4 mm wide: under the EDAC 305-012's 46.79 mm (with ears) even at JLC's +0.2 mm.
- NCH8200HV surface-mounted (castellations) on the bottom with the other parts; only J2 is on top.
- All tracks are removed.
Usage: place_v12.py <board>
"""
import sys, pcbnew
MM, mm = pcbnew.FromMM, pcbnew.ToMM
V = lambda x, y: pcbnew.VECTOR2I(MM(x), MM(y))
b = pcbnew.LoadBoard(sys.argv[1])
F = {f.GetReference(): f for f in b.GetFootprints()}
assert not F['U1'].GetFPIDAsString().endswith('_SMD'), 'already v1.2'

for t in list(b.GetTracks()):
    b.Delete(t)

# ---- outline ----
X1, X2, Y1, Y2, R = 103.8, 150.2, 101.0, 132.5, 2.0
for d in list(b.GetDrawings()):
    if d.GetLayer() == pcbnew.Edge_Cuts:
        b.Delete(d)
def edge(shape):
    s = pcbnew.PCB_SHAPE(b, shape); s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(MM(0.1)); return s
for a, c in (((X1+R, Y1), (X2-R, Y1)), ((X2, Y1+R), (X2, Y2-R)), ((X2-R, Y2), (X1+R, Y2)), ((X1, Y2-R), (X1, Y1+R))):
    s = edge(pcbnew.SHAPE_T_SEGMENT); s.SetStart(V(*a)); s.SetEnd(V(*c)); b.Add(s)
k = R * (1 - 2 ** -.5)
for a, m, c in (((X1, Y1+R), (X1+k, Y1+k), (X1+R, Y1)), ((X2-R, Y1), (X2-k, Y1+k), (X2, Y1+R)),
                ((X2, Y2-R), (X2-k, Y2-k), (X2-R, Y2)), ((X1+R, Y2), (X1+k, Y2-k), (X1, Y2-R))):
    s = edge(pcbnew.SHAPE_T_ARC); s.SetArcGeometry(V(*a), V(*m), V(*c)); b.Add(s)

# ---- module: swap to the castellated footprint, bottom side ----
old = F['U1']
nets = {p.GetNumber(): p.GetNet() for p in old.Pads()}
u = pcbnew.FootprintLoad('/home/alvaro/code/kicad6/footprints/alvarop.pretty', 'Omnixie_NCH8200HV_SMD')
u.SetFPIDAsString('alvarop:Omnixie_NCH8200HV_SMD')
u.SetReference('U1'); u.SetValue(old.GetValue()); u.SetPath(old.GetPath())
u.SetSheetname(old.GetSheetname()); u.SetSheetfile(old.GetSheetfile())
for f in old.GetFields():
    if f.GetName() not in ('Reference', 'Value', 'Footprint'):
        u.SetField(f.GetName(), f.GetText()); u.GetField(f.GetName()).SetVisible(False)
b.Delete(old); b.Add(u)
u.SetExcludedFromPosFiles(True)
for p in u.Pads():
    p.SetNet(nets[p.GetNumber()])
u.Flip(u.GetPosition(), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
UX, UY = 133.0, 129.14                      # pin 1 (VIN) hole, bottom right of the module
u.SetPosition(V(UX, UY))
for a in (0, 90, 180, 270):                 # HV pad straight above VIN, next to J2 pin 6
    u.SetOrientationDegrees(a)
    p = {q.GetNumber(): q.GetPosition() for q in u.Pads()}
    if abs(p['3'].x - p['1'].x) < 10 and p['3'].y < p['1'].y:
        break
else:
    raise SystemExit('U1 orientation')
F['U1'] = u

# ---- the rest: pad 1 position and direction of pad 2 ----
for ref, x, y, d in (('C2', 137.6, UY-4.6, (1, 0)), ('C1', 137.6, UY-2.3, (1, 0)), ('C3', 137.6, UY, (1, 0)),
                     ('R4', 142.0, 113.9, (0, 1)), ('R5', 142.0, 119.6, (0, 1))):
    f = F[ref]
    for a in (0, 90, 180, 270):
        f.SetOrientationDegrees(a)
        q = {p.GetNumber(): p.GetPosition() for p in f.Pads()}
        v = q['2'] - q['1']
        if (round(mm(v.x)) > 0) - (round(mm(v.x)) < 0) == d[0] and (round(mm(v.y)) > 0) - (round(mm(v.y)) < 0) == d[1]:
            break
    else:
        raise SystemExit(ref)
    f.Move(V(x, y) - q['1'])
F['TP3'].SetPosition(V(146.4, 113.9))

def ref_at(r, x, y, a=0):
    t = F[r].Reference(); t.SetPosition(V(x, y)); t.SetTextAngleDegrees(a)
    t.SetTextSize(V(0.8, 0.8)); t.SetTextThickness(MM(0.12))
for r, dy in (('C2', -4.6), ('C1', -2.3), ('C3', 0)):
    ref_at(r, 142.0, UY + dy)
ref_at('R4', 144.4, 115.45); ref_at('R5', 144.4, 121.15); ref_at('U1', 137.2, 120.0); ref_at('TP3', 146.4, 117.4)

# ---- silk: top is now empty below J2, so the title goes in the middle; HV warning at the only top HV point ----
C, L = pcbnew.GR_TEXT_H_ALIGN_CENTER, pcbnew.GR_TEXT_H_ALIGN_LEFT
for d in list(b.GetDrawings()):
    if isinstance(d, pcbnew.PCB_TEXT) and d.GetText() not in ('GND', '+5V'):
        b.Delete(d)
F['TP3'].Reference().SetVisible(False)
def text(t, x, y, size=0.8, bottom=False, bold=False):
    n = pcbnew.PCB_TEXT(b); n.SetText(t); n.SetLayer(pcbnew.B_SilkS if bottom else pcbnew.F_SilkS)
    n.SetMirrored(bottom); n.SetTextSize(V(size, size)); n.SetTextThickness(MM(0.2 if bold else 0.12)); n.SetBold(bold)
    n.SetHorizJustify(C); n.SetPosition(V(x, y)); b.Add(n)
text('HP5x21 POWER', 127.0, 125.0, 1.5, bold=True)
text('v1.2  2026-12  alvarop.com', 127.0, 127.6)
text('170V!', 146.0, 117.0, 1.2, bold=True)
text('170V!', 146.6, 126.0, 1.2, bottom=True, bold=True)
text('B=+5V  E=GND  6=170V', 127.0, 102.3, bottom=True)

# ---- pours: follow the outline; no bottom copper under the module's HV half ----
def rect(z, x1, y1, x2, y2):
    z.Outline().RemoveAllContours(); z.Outline().NewOutline()
    for x, y in ((x1, y1), (x2, y1), (x2, y2), (x1, y2)):
        z.Outline().Append(MM(x), MM(y))
for z in b.Zones():
    rect(z, X1+.3, Y1+.3, X2-.3, Y2-.3)
k = pcbnew.ZONE(b); k.SetIsRuleArea(True); k.SetZoneName('U1_HV_KEEPOUT'); k.SetLayer(pcbnew.B_Cu)
k.SetDoNotAllowZoneFills(True); k.SetDoNotAllowTracks(True); k.SetDoNotAllowVias(True)
k.SetDoNotAllowPads(False); k.SetDoNotAllowFootprints(False)
rect(k, UX-9.5, UY-16.62, UX+1.38, UY-8.0); b.Add(k)

b.BuildConnectivity(); pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(sys.argv[1], b)
for r in ('U1', 'C1', 'C2', 'C3', 'R4', 'R5'):
    print(r, F[r].GetLayerName(), [(p.GetNumber(), p.GetNetname(), round(mm(p.GetPosition().x), 2), round(mm(p.GetPosition().y), 2)) for p in F[r].Pads()])
