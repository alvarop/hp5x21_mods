#!/usr/bin/env python3
"""Routing-style checks DRC doesn't do. Usage: check_rules.py board.kicad_pcb
- angle:    (away from pads / vias) two segments of a net meet with a turn sharper than 45 deg (every segment at a node needs some
            other segment it continues from at >= 135 deg; a 90 deg T fails, a 45 deg branch passes)
- tee:      a segment ends on the middle of another segment (junction without a vertex); the angle check
            treats it as a node, so a hidden 90 deg T still fails
- offaxis:  segment not at a multiple of 45 deg
- tiny:     segment shorter than 0.05 mm (router / drag residue)
- width:    width changes where exactly two segments meet away from any pad or via (0.15 -> 0.2 breakout allowed)
- viapad:   via copper touches a pad (via-in-pad)"""
import sys, math, collections, pcbnew

b = pcbnew.LoadBoard(sys.argv[1])
mm = lambda v: v / 1e6
K = lambda x, y: (round(x, 3), round(y, 3))
out = collections.defaultdict(list)

segs = []
for t in b.GetTracks():
    if t.GetClass() == 'PCB_TRACK':
        s, e = t.GetStart(), t.GetEnd()
        segs.append((t.GetNetname(), t.GetLayerName(), K(mm(s.x), mm(s.y)), K(mm(e.x), mm(e.y)), round(mm(t.GetWidth()), 3)))
vias = [t for t in b.GetTracks() if t.GetClass() == 'PCB_VIA']
viapts = {K(mm(v.GetPosition().x), mm(v.GetPosition().y)) for v in vias}
pads = [p for f in b.GetFootprints() for p in f.Pads()]


def onpad(pt, layer):
    lid = b.GetLayerID(layer)
    v = pcbnew.VECTOR2I(pcbnew.FromMM(pt[0]), pcbnew.FromMM(pt[1]))
    return any(p.IsOnLayer(lid) and p.HitTest(v) for p in pads)


nodes = collections.defaultdict(list)       # (net, layer, pt) -> [(direction, width)]
for net, lay, a, c, w in segs:
    L = math.dist(a, c)
    if L < 0.05:
        out['tiny'].append(f'{net} {lay} {a}->{c} {L:.3f}')
        continue
    ang = math.degrees(math.atan2(c[1] - a[1], c[0] - a[0])) % 45
    if min(ang, 45 - ang) > 0.5:
        out['offaxis'].append(f'{net} {lay} {a}->{c}')
    nodes[(net, lay, a)].append(((c[0] - a[0]) / L, (c[1] - a[1]) / L, w))
    nodes[(net, lay, c)].append(((a[0] - c[0]) / L, (a[1] - c[1]) / L, w))

# tee: an endpoint lying strictly inside another same-net, same-layer segment
byl = collections.defaultdict(list)
for sg in segs:
    byl[(sg[0], sg[1])].append(sg)
for (net, lay), ss in byl.items():
    ends = {p for s in ss for p in (s[2], s[3])}
    for _, _, a, c, _w in ss:
        L = math.dist(a, c)
        if L < 0.05:
            continue
        for p in ends:
            if p in (a, c):
                continue
            t = ((p[0] - a[0]) * (c[0] - a[0]) + (p[1] - a[1]) * (c[1] - a[1])) / L ** 2
            if 0.001 < t < 0.999:
                d = abs((p[0] - a[0]) * (c[1] - a[1]) - (p[1] - a[1]) * (c[0] - a[0])) / L
                if d < 0.002:
                    out['tee'].append(f'{net} {lay} {p} on {a}->{c}')
                    # the junction counts as a node: the through segment leaves it both ways
                    nodes[(net, lay, p)] += [((a[0] - p[0]) / math.dist(a, p), (a[1] - p[1]) / math.dist(a, p), _w),
                                             ((c[0] - p[0]) / math.dist(c, p), (c[1] - p[1]) / math.dist(c, p), _w)]

for (net, lay, pt), ds in nodes.items():
    if len(ds) >= 2 and pt not in viapts and not onpad(pt, lay):      # a corner inside a pad / via is not a corner
        for i, (dx, dy, _) in enumerate(ds):
            best = max(math.degrees(math.acos(max(-1, min(1, dx * ex + dy * ey)))) for j, (ex, ey, _) in enumerate(ds) if j != i)
            if best < 134.5:
                out['angle'].append(f'{net} {lay} at {pt}: {180 - best:.0f} deg turn')
                break
    breakout = {ds[0][2], ds[1][2]} == {0.15, 0.2} if len(ds) == 2 else False    # thin QFN breakout -> 0.2
    if len(ds) == 2 and ds[0][2] != ds[1][2] and not breakout and pt not in viapts and not onpad(pt, lay):
        out['width'].append(f'{net} {lay} at {pt}: {ds[0][2]} / {ds[1][2]}')

for v in vias:
    for lid in (pcbnew.F_Cu, pcbnew.B_Cu):
        vs = v.GetEffectiveShape(lid)
        hit = [p for p in pads if p.IsOnLayer(lid) and p.GetEffectiveShape(lid).Collide(vs, 0)]
        if hit:
            p = hit[0]
            out['viapad'].append(f'{v.GetNetname()} via ({mm(v.GetPosition().x):.3f},{mm(v.GetPosition().y):.3f}) '
                                 f'touches {p.GetParentFootprint().GetReference()}.{p.GetNumber()} on {b.GetLayerName(lid)}')
            break

for k in ('angle', 'tee', 'offaxis', 'tiny', 'width', 'viapad'):
    print(f'{k}: {len(out[k])}')
    for s in out[k]:
        print('   ', s)
sys.exit(1 if any(out.values()) else 0)
