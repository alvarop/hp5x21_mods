#!/usr/bin/env python3
"""Build the nixie clock board (outline, stack-up, placement, planes, silk; no tracks) from the schematic netlist.
Destroys any routing: routing is redone by the scripts in route/. Usage: place.py netlist out.kicad_pcb"""
import os, re, sys, uuid, pcbnew
from layout import P, FID, OX, OY, W, H, TUBE_X, TUBE_Y

NET, OUT = sys.argv[1:3]
MM = pcbnew.FromMM
V = lambda x, y: pcbnew.VECTOR2I(MM(OX + x), MM(OY + y))
K6 = '/home/alvaro/code/kicad6/footprints/{}.pretty'
STD = '/usr/share/kicad/footprints/{}.pretty'

s = open(NET).read()
comps, nets = {}, {}
SCH_UUID = uuid.UUID(re.search(r"SCH_UUID = '([^']+)'", open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'schfw.py')).read())[1])
def link(ref, ids):
    """Symbol UUID the footprint links to: unit 1 for multi-unit parts (the netlist lists their units in no fixed order)."""
    if len(ids) == 1: return ids[0]
    u = str(uuid.uuid5(SCH_UUID, f'{ref}:1')); assert u in ids, (ref, ids)
    return u
for m in re.finditer(r'\(comp\s*\(ref "([^"]+)"\)(.*?)\n\t\t\)\n', s, re.S):
    b_ = m.group(2)
    g = lambda pat: (re.search(pat, b_) or [None, ''])[1]
    comps[m.group(1)] = dict(value=g(r'\(value "([^"]*)"\)'), fp=g(r'\(footprint "([^"]*)"\)'), uuid=link(m.group(1), re.findall(r'"([^"]*)"', g(r'\n\t\t\t\(tstamps ([^)]*)\)'))),
                             desc=g(r'\n\t\t\t\(description "([^"]*)"\)'), ds=g(r'\n\t\t\t\(datasheet "([^"]*)"\)'),
                             props=dict(re.findall(r'\(property\s*\(name "([^"]*)"\)\s*\(value "([^"]*)"\)', b_)),
                             flags=set(re.findall(r'\(property\s*\(name "([^"]*)"\)\s*\)', b_)))
for m in re.finditer(r'\(net\s*\(code "(\d+)"\)\s*\(name "([^"]*)"\)(?:\s*\(class "([^"]*)"\))?(.*?)\n\t\t\)', s, re.S):
    nets[m.group(2)] = re.findall(r'\(ref "([^"]+)"\)\s*\(pin "([^"]+)"\)', m.group(4))
assert set(comps) == set(P), (set(comps) ^ set(P))

b = pcbnew.NewBoard(OUT)
b.SetCopperLayerCount(4)
b.GetDesignSettings().SetBoardThickness(MM(1.6))
ni = {}
for n in nets:
    ni[n] = pcbnew.NETINFO_ITEM(b, n); b.Add(ni[n])
pad_net = {(r, p): n for n, nodes in nets.items() for r, p in nodes}

LABELLED = {'V1', 'V2', 'V3', 'V4'}
for ref, c in sorted(comps.items()):
    lib, name = c['fp'].split(':')
    f = pcbnew.FootprintLoad((K6 if lib in ('alvarop', 'easyeda') else STD).format(lib), name)
    assert f, c['fp']
    f.SetReference(ref); f.SetValue(c['value']); f.SetFPIDAsString(c['fp'])
    # keep only our own part fields: vendor fields in the footprint (LCSC Part, lcsc_pn) can override the schematic's part number
    for fld in list(f.GetFields()):
        if fld.GetName() not in ('Reference', 'Value', 'Datasheet', 'Description'):
            f.Remove(fld)
    f.GetField('Description').SetText(c['desc']); f.GetField('Datasheet').SetText(c['ds'])
    for k in ('LCSC', 'MPN', 'Manufacturer'):
        if c['props'].get(k):
            f.SetField(k, c['props'][k]); f.GetField(k).SetVisible(False)
    f.SetPath(pcbnew.KIID_PATH('/' + c['uuid'])); f.SetSheetname('/'); f.SetSheetfile('nixie_clock.kicad_sch')
    f.SetDNP('dnp' in c['flags']); f.SetExcludedFromBOM('exclude_from_bom' in c['flags'])
    f.SetExcludedFromPosFiles('exclude_from_pos_files' in c['flags'])
    if ref == 'U6':                 # KiCad's footprint names a model file that KiCad does not ship: use the one in kicad6/3d
        f.Models().clear(); k = pcbnew.FP_3DMODEL(); k.m_Filename = '${ALVAROP_3D_DIR}/MicroCrystal_RV-3032-C7.step'; k.m_Rotation.z = 90; f.Models().push_back(k)
    x, y, a = P[ref]
    b.Add(f)
    if ref[0] == 'V':
        f.Flip(f.GetPosition(), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
    f.SetOrientationDegrees(a); f.SetPosition(V(x, y))
    for p in f.Pads():
        n = pad_net.get((ref, p.GetNumber()))
        if n: p.SetNet(ni[n])
    # designators on the Fab layer: the board is too dense for readable ones on silk (OpenDFX PCB-DFA-081)
    back = f.IsFlipped()
    r = f.Reference(); r.SetLayer(pcbnew.B_Fab if back else pcbnew.F_Fab); f.Value().SetVisible(False)
    r.SetTextSize(pcbnew.VECTOR2I(MM(0.5), MM(0.5))); r.SetTextThickness(MM(0.08)); r.SetPosition(f.GetPosition())
    for g in list(f.GraphicalItems()):
        if g.GetClass() == 'PCB_TEXT' and '${REFERENCE}' in g.GetText():
            f.Remove(g)
        elif g.GetClass() == 'PCB_TEXT' and g.GetLayer() in (pcbnew.F_SilkS, pcbnew.B_SilkS) and min(g.GetTextSize()) < MM(1.0):
            g.SetTextSize(pcbnew.VECTOR2I(MM(1), MM(1))); g.SetTextThickness(MM(0.15))

for i, (x, y) in enumerate(FID, 1):
    f = pcbnew.FootprintLoad(STD.format('Fiducial'), 'Fiducial_1mm_Mask2mm'); f.SetReference(f'FID{i}'); f.SetFPIDAsString('Fiducial:Fiducial_1mm_Mask2mm')
    b.Add(f); f.SetPosition(V(x, y)); f.SetBoardOnly(True); f.SetExcludedFromBOM(True); f.SetExcludedFromPosFiles(True)
    f.Reference().SetVisible(False); f.Value().SetVisible(False)

# tubes must face the front: pin 6 towards +y, and pin 1 right of centre seen from the top
for t, x in TUBE_X.items():
    f = b.FindFootprintByReference(f'V{t}'); pos = {p.GetNumber(): p.GetPosition() for p in f.Pads()}
    assert pos['6'].y > V(x, TUBE_Y + 4).y and pos['1'].x > V(x, 0).x and pos['1'].y < V(0, TUBE_Y).y, f'V{t} orientation'

# ---- outline: 3 mm corner radius ------------------------------------------------------------------
R = 3.0
def shape(kind, *pts, layer=pcbnew.Edge_Cuts, w=0.1):
    g = pcbnew.PCB_SHAPE(b, kind); g.SetLayer(layer); g.SetWidth(MM(w))
    if kind == pcbnew.SHAPE_T_ARC: g.SetArcGeometry(*(V(*p) for p in pts))
    else: g.SetStart(V(*pts[0])); g.SetEnd(V(*pts[1]))
    b.Add(g)
k = R * (1 - 0.5 ** 0.5)
SEG, ARC = pcbnew.SHAPE_T_SEGMENT, pcbnew.SHAPE_T_ARC
shape(SEG, (R, 0), (W - R, 0)); shape(ARC, (W - R, 0), (W - k, k), (W, R)); shape(SEG, (W, R), (W, H - R)); shape(ARC, (W, H - R), (W - k, H - k), (W - R, H))
shape(SEG, (W - R, H), (R, H)); shape(ARC, (R, H), (k, H - k), (0, H - R)); shape(SEG, (0, H - R), (0, R)); shape(ARC, (0, R), (k, k), (R, 0))

# ---- planes ---------------------------------------------------------------------------------------
def zone(net, layer, pts, name, prio=0, clr=0.25):
    z = pcbnew.ZONE(b); z.SetLayer(layer); z.SetNet(ni[net]); z.SetZoneName(name); z.SetAssignedPriority(prio)
    z.SetLocalClearance(MM(clr)); z.SetMinThickness(MM(0.2)); z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
    z.SetThermalReliefGap(MM(0.25)); z.SetThermalReliefSpokeWidth(MM(0.3)); z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
    o = z.Outline(); o.NewOutline()
    for x, y in pts: o.Append(V(x, y))
    b.Add(z)
e = 0.5
zone('GND', pcbnew.In1_Cu, [(e, e), (W - e, e), (W - e, 49.0), (e, 49.0)], 'GND_IN1')            # stops behind the tubes
zone('+3V3', pcbnew.In2_Cu, [(e, e), (W - e, e), (W - e, 38.3), (e, 38.3)], '3V3_IN2')           # logic only; +170V runs on In2 in front of it
# the radio footprint keeps F, In1 and B clear at the antenna but not In2
rx, ry, _ = P['U5']
z = pcbnew.ZONE(b); z.SetIsRuleArea(True); z.SetZoneName('RM2_ANT_IN2'); z.SetLayer(pcbnew.In2_Cu)
z.SetDoNotAllowTracks(True); z.SetDoNotAllowVias(True); z.SetDoNotAllowPads(True); z.SetDoNotAllowZoneFills(True); z.SetDoNotAllowFootprints(False)
o = z.Outline(); o.NewOutline()
for dx, dy in ((-17.75, -3.25), (17.75, -3.25), (17.75, -21.75), (-17.75, -21.75)): o.Append(V(rx + dx, ry + dy))
b.Add(z)

# ---- silk ------------------------------------------------------------------------------------------
def text(t, x, y, size=1.0, w=None, layer=pcbnew.F_SilkS, a=0, just=0):
    g = pcbnew.PCB_TEXT(b); g.SetText(t); g.SetLayer(layer); g.SetTextSize(pcbnew.VECTOR2I(MM(size), MM(size)))
    g.SetTextThickness(MM(w or max(0.15, size * 0.15))); g.SetPosition(V(x, y)); g.SetTextAngleDegrees(a)
    if layer == pcbnew.B_SilkS: g.SetMirrored(True)
    b.Add(g)
import json
SILK = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'silk.json')
if os.path.exists(SILK):
    for t in json.load(open(SILK)): text(**{**t, 'layer': getattr(pcbnew, t.get('layer', 'F_SilkS'))})

# USB-C connector as its maker draws it: 0.6 mm shell slots (OpenDFX PCB-DFM-042 recommends 1.0, allows 0.5)
jx, jy, _ = P['J1']
z = pcbnew.ZONE(b); z.SetIsRuleArea(True); z.SetZoneName('OpenDFX minimum J1'); ls = pcbnew.LSET(); ls.AddLayer(pcbnew.F_Cu); ls.AddLayer(pcbnew.In1_Cu); ls.AddLayer(pcbnew.In2_Cu); ls.AddLayer(pcbnew.B_Cu); z.SetLayerSet(ls)
for fn in ('Tracks', 'Vias', 'Pads', 'ZoneFills', 'Footprints'): getattr(z, 'SetDoNotAllow' + fn)(False)
o = z.Outline(); o.NewOutline()
for dx, dy in ((-5.2, -3.6), (5.2, -3.6), (5.2, 4.6), (-5.2, 4.6)): o.Append(V(jx + dx, jy + dy))
b.Add(z)

tb = b.GetTitleBlock(); tb.SetTitle('Nixie Clock'); tb.SetDate('2026-12-22'); tb.SetRevision('1.0'); tb.SetCompany('alvarop.com')
pcbnew.SaveBoard(OUT, b)
print(len(comps), 'parts placed')
