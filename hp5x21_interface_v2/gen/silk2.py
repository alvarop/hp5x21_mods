#!/usr/bin/env python3
"""Silkscreen for an assembled board: reference designators go to Fab, except connectors (J*).
Test points show their net name. Function labels (USB, BOOT, ...) are kept and re-placed so nothing
touches pads, other silk or the board edge.  Usage: silk2.py board.kicad_pcb"""
import sys, pcbnew

MM = pcbnew.FromMM
PCB = sys.argv[1]
b = pcbnew.LoadBoard(PCB)
# function labels placed like refdes, after them: ref -> text
LABELS = {'J1': 'USB', 'D3': '5V', 'D4': 'A4', 'D2': 'LED', 'SW1': 'BOOT', 'SW2': 'RST', 'J3': 'SWD', 'JP1': 'CUT=COUNTER', 'J4': None}
KEEP_REF = ('J',)
ONLY_TB = {'J4'}   # label text follows pad order, so keep it above/below
PAD_CLR, SILK_CLR, EDGE_CLR = 0.15, 0.1, 0.3


def box(bb, grow=0.0):
    g = MM(grow)
    return (bb.GetLeft() - g, bb.GetTop() - g, bb.GetRight() + g, bb.GetBottom() + g)


def hit(a, c):
    return a[0] < c[2] and c[0] < a[2] and a[1] < c[3] and c[1] < a[3]


ec = b.GetBoardEdgesBoundingBox()
EDGE = box(ec, -EDGE_CLR)

# remove old free labels that we now regenerate

layers = {pcbnew.F_SilkS: 'F', pcbnew.B_SilkS: 'B'}
pads = {'F': [], 'B': []}
silk = {'F': [], 'B': []}
crt = {'F': [], 'B': []}
for fp in b.Footprints():
    side = 'B' if fp.IsFlipped() else 'F'
    for p in fp.Pads():
        bx = box(p.GetBoundingBox(), PAD_CLR)
        if p.GetAttribute() in (pcbnew.PAD_ATTRIB_PTH, pcbnew.PAD_ATTRIB_NPTH):
            pads['F'].append(bx); pads['B'].append(bx)
        else:
            pads['B' if p.IsOnLayer(pcbnew.B_Cu) else 'F'].append(bx)
    for g in fp.GraphicalItems():
        if g.GetLayer() in layers and not isinstance(g, pcbnew.PCB_TEXT):
            silk[layers[g.GetLayer()]].append(box(g.GetBoundingBox(), SILK_CLR))
    cy = fp.GetCourtyard(pcbnew.B_CrtYd if side == 'B' else pcbnew.F_CrtYd)
    crt[side].append((fp.GetReference(), box(cy.BBox()) if cy.OutlineCount() else box(fp.GetBoundingBox(False))))
MOVABLE = {v for v in LABELS.values() if v} | {'5V  GND', 'GND  5V'}
for d in b.GetDrawings():
    if isinstance(d, pcbnew.PCB_TEXT) and d.GetText().strip() in MOVABLE:
        continue
    if d.GetLayer() in layers:
        silk[layers[d.GetLayer()]].append(box(d.GetBoundingBox(), SILK_CLR))

placed = {'F': [], 'B': []}
fails = []


def candidates(fp, txt, h, only_tb=False):
    side = 'B' if fp.IsFlipped() else 'F'
    own = [c for r, c in crt[side] if r == fp.GetReference()]
    cb = own[0] if own else box(fp.GetBoundingBox(False))
    cx, cy = (cb[0] + cb[2]) / 2, (cb[1] + cb[3]) / 2
    out = []
    for ang in ((0,) if only_tb else (0, 90)):
        txt.SetTextAngle(pcbnew.EDA_ANGLE(ang, pcbnew.DEGREES_T))
        txt.SetPosition(pcbnew.VECTOR2I(0, 0))
        t0 = box(txt.GetBoundingBox())
        tw, th = t0[2] - t0[0], t0[3] - t0[1]
        for d in (0.1, 0.35, 0.7, 1.1, 1.6, 2.2, 3.0):
            D = MM(d)
            for name, x, y in (('t', cx, cb[1] - D - th / 2), ('b', cx, cb[3] + D + th / 2),
                               ('l', cb[0] - D - tw / 2, cy), ('r', cb[2] + D + tw / 2, cy),
                               ('tl', cb[0] + tw / 2, cb[1] - D - th / 2), ('tr', cb[2] - tw / 2, cb[1] - D - th / 2),
                               ('bl', cb[0] + tw / 2, cb[3] + D + th / 2), ('br', cb[2] - tw / 2, cb[3] + D + th / 2)):
                if only_tb and name not in ('t', 'b'):
                    continue
                score = d + (0.25 if ang else 0) + (0.1 if name in ('l', 'r') else 0) + (0.15 if len(name) == 2 else 0)
                out.append((score, ang, int(x), int(y)))
    out.sort()
    return out


def try_place(fp, txt, h, soft):
    side = 'B' if fp.IsFlipped() else 'F'
    txt.SetLayer(pcbnew.B_SilkS if side == 'B' else pcbnew.F_SilkS)
    txt.SetMirrored(side == 'B')
    txt.SetTextSize(pcbnew.VECTOR2I(MM(h), MM(h)))
    txt.SetTextThickness(MM(0.15 if h >= 0.8 else 0.12))
    txt.SetVisible(True)
    for score, ang, x, y in candidates(fp, txt, h, fp.GetReference() in ONLY_TB and not isinstance(txt, pcbnew.PCB_FIELD)):
        txt.SetTextAngle(pcbnew.EDA_ANGLE(ang, pcbnew.DEGREES_T))
        txt.SetPosition(pcbnew.VECTOR2I(x, y))
        t = box(txt.GetBoundingBox(), 0.02)
        if not (t[0] >= EDGE[0] and t[1] >= EDGE[1] and t[2] <= EDGE[2] and t[3] <= EDGE[3]):
            continue
        if any(hit(t, o) for o in pads[side]) or any(hit(t, o) for o in silk[side]) or any(hit(t, o) for o in placed[side]):
            continue
        if not soft and any(hit(t, c) for r, c in crt[side] if r != fp.GetReference()):
            continue
        placed[side].append(box(txt.GetBoundingBox(), SILK_CLR))
        return True
    return False


def j4_text(fp):
    pads = sorted(fp.Pads(), key=lambda p: p.GetPosition().x)
    return '  '.join('GND' if p.GetNetname() == 'GND' else '5V' for p in pads)

existing = {}
for d in list(b.GetDrawings()):
    if isinstance(d, pcbnew.PCB_TEXT) and d.GetLayer() in layers:
        existing.setdefault(d.GetText().strip(), []).append(d)
# the old fixed J4 label
for t in existing.pop('5V  GND', []) + existing.pop('GND  5V', []):
    t.SetText('__J4__')
    existing.setdefault('__J4__', []).append(t)

jobs = []
for fp in b.Footprints():
    ref = fp.GetReference()
    fab = pcbnew.B_Fab if fp.IsFlipped() else pcbnew.F_Fab
    if ref.startswith('TP'):
        fp.Reference().SetLayer(fab)
        jobs.append((fp, fp.Value()))
    elif ref.startswith(KEEP_REF):
        jobs.append((fp, fp.Reference()))
    else:
        fp.Reference().SetLayer(fab)
    if ref in LABELS:
        want = LABELS[ref] or j4_text(fp)
        key = '__J4__' if ref == 'J4' else want
        t = (existing.get(key) or [None])[0]
        if t is None:
            t = pcbnew.PCB_TEXT(b); b.Add(t)
        t.SetText(want)
        jobs.append((fp, t))
# dense parts first: more neighbours within 4 mm -> earlier
def density(job):
    p = job[0].GetPosition()
    return -sum(1 for f in b.Footprints() if (f.GetPosition() - p).EuclideanNorm() < MM(4))
jobs.sort(key=lambda j: (isinstance(j[1], pcbnew.PCB_FIELD), density(j)))   # labels before connector refs

for fp, txt in jobs:
    ok = False
    for h, soft in ((0.8, False), (0.8, True), (0.6, False), (0.6, True)):
        if try_place(fp, txt, h, soft):
            ok = True
            break
    if not ok:
        fails.append(fp.GetReference() + ':' + txt.GetText())
        if isinstance(txt, pcbnew.PCB_FIELD):
            txt.SetLayer(pcbnew.B_Fab if fp.IsFlipped() else pcbnew.F_Fab)
        else:
            txt.SetLayer(pcbnew.Cmts_User)
# values stay on fab
for fp in b.Footprints():
    if not fp.GetReference().startswith('TP'):
        fp.Value().SetLayer(pcbnew.B_Fab if fp.IsFlipped() else pcbnew.F_Fab)

pcbnew.SaveBoard(PCB, b)
print('no room on silk (moved to Fab):', fails)
