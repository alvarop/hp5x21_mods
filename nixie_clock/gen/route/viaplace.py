"""Via placement with a clearance check against everything already on the board.
A via is never placed in or overlapping a pad (any net), keeps CLR to other-net copper, HOLE to other holes."""
import math, pcbnew
import rlib

from layout import OX, OY
M = pcbnew.FromMM
HOLE, EDGE = 0.25, 0.5
HV = lambda n: n == '+170V' or n.startswith(('/ANODE', '/HV_BLEED')) or ('_K' in n and n.startswith('/T'))
CLR_ = lambda a, b: 1.0 if HV(a) or HV(b) else 0.15


def _circle(x, y, r):
    return pcbnew.SHAPE_CIRCLE(pcbnew.VECTOR2I(M(x), M(y)), M(r))


def via_ok(b, net, x, y, d=0.6, drill=0.3, why=False):
    x, y = x + OX, y + OY
    r = d / 2
    c = _circle(x, y, r)
    bb = b.GetBoardEdgesBoundingBox()
    if not (bb.GetLeft() / 1e6 + EDGE + r <= x <= bb.GetRight() / 1e6 - EDGE - r and
            bb.GetTop() / 1e6 + EDGE + r <= y <= bb.GetBottom() / 1e6 - EDGE - r):
        return 'edge' if why else False
    P = pcbnew.VECTOR2I(M(x), M(y))
    for p in b.GetPads():
        same = p.GetNetname() == net
        for lay in (pcbnew.F_Cu, pcbnew.B_Cu):
            if not p.IsOnLayer(lay):
                continue
            # never touch a pad (no via-in-pad); other nets need full clearance
            if p.GetEffectiveShape(lay).Collide(c, M(0.05 if same else CLR_(net, p.GetNetname()))):
                return f'pad {p.GetParentFootprint().GetReference()}.{p.GetNumber()}' if why else False
        if p.HasHole():
            hp = p.GetPosition()
            if math.hypot(hp.x / 1e6 - x, hp.y / 1e6 - y) < p.GetDrillSize().x / 2e6 + drill / 2 + HOLE:
                return 'hole' if why else False
    for t in b.GetTracks():
        if t.GetClass() == 'PCB_VIA':
            q = t.GetPosition()
            dd = math.hypot(q.x / 1e6 - x, q.y / 1e6 - y)
            if dd < t.GetDrill() / 2e6 + drill / 2 + HOLE or (t.GetNetname() != net and dd < t.GetWidth(pcbnew.F_Cu) / 2e6 + r + CLR_(net, t.GetNetname())):
                return f'via {t.GetNetname()}' if why else False
        elif t.GetNetname() != net and t.GetEffectiveShape().Collide(c, M(CLR_(net, t.GetNetname()))):
            return f'track {t.GetNetname()} {t.GetLayerName()}' if why else False
    for fp in b.Footprints():                     # footprint keep-outs (RM2 antenna, Tag-Connect)
        for z in fp.Zones():
            if z.GetIsRuleArea() and z.GetDoNotAllowVias() and z.Outline().Collide(P, M(r)):
                return f'keepout {fp.GetReference()}' if why else False
    for z in b.Zones():
        if z.GetIsRuleArea():
            if z.GetDoNotAllowVias() and z.Outline().Collide(P, M(r)):
                return 'keepout' if why else False
        elif z.GetNetname() != net and z.GetLayer() in (pcbnew.F_Cu, pcbnew.B_Cu) and z.Outline().Collide(P, M(r + CLR_(net, z.GetNetname()))):
            return f'zone {z.GetNetname()}' if why else False
    return True


def place_near_pad(B, ref, num, prefer, d=0.6, drill=0.3, gap=0.1, stub=0.2, extra=()):
    """Put a via just outside pad ref.num, trying directions in `prefer` order ('N','S','E','W','NE',...),
    then `extra` absolute (x, y) spots. Adds a stub track pad->via. Returns (x, y)."""
    b = B.b
    f = b.FindFootprintByReference(ref)
    p = [q for q in f.Pads() if q.GetNumber() == str(num)][0]
    net = p.GetNetname()
    bb = p.GetBoundingBox()
    px, py = p.GetPosition().x / 1e6 - OX, p.GetPosition().y / 1e6 - OY
    hw, hh = bb.GetWidth() / 2e6, bb.GetHeight() / 2e6
    r = d / 2
    vec = {'N': (0, -1), 'S': (0, 1), 'E': (1, 0), 'W': (-1, 0), 'NE': (1, -1), 'NW': (-1, -1), 'SE': (1, 1), 'SW': (-1, 1)}
    cands = []
    for k in prefer:
        dx, dy = vec[k]
        for push in (0, 0.15, 0.3):
            if dx and dy:          # diagonal: equal offsets so the stub is exactly 45 deg
                o = min(hw, hh)
                while math.hypot(max(o - hw, 0), max(o - hh, 0)) < gap + r:
                    o += 0.01
                o += push
                ox, oy = o * dx, o * dy
            else:
                ox = (hw + gap + r + push) * dx
                oy = (hh + gap + r + push) * dy
            cands.append((round(px + ox, 3), round(py + oy, 3)))
    cands += list(extra)
    for x, y in cands:
        if via_ok(b, net, x, y, d, drill):
            B.via(net, x, y, d, drill)
            B.track(net, stub, [(px, py), (x, y)])
            return x, y
    raise RuntimeError(f'no via spot for {ref}.{num} ({net}): ' + ', '.join(f'{c}:{via_ok(b, net, *c, d, drill, why=True)}' for c in cands[:6]))
