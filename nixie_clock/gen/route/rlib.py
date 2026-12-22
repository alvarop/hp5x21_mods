"""Small helpers for scripted routing on the HP5x21 v2 board."""
import pcbnew

M = pcbnew.FromMM
LAYER = {'F': pcbnew.F_Cu, 'B': pcbnew.B_Cu, 'In1': pcbnew.In1_Cu, 'In2': pcbnew.In2_Cu}


class Board:
    def __init__(self, path):
        self.b = pcbnew.LoadBoard(path)

    def net(self, n):
        x = self.b.FindNet(n)
        assert x, n
        return x

    def pad(self, ref, num):
        f = self.b.FindFootprintByReference(ref)
        p = [q for q in f.Pads() if q.GetNumber() == str(num)][0]
        return p.GetPosition().x / 1e6, p.GetPosition().y / 1e6

    def track(self, net, w, pts, layer='F'):
        for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
            t = pcbnew.PCB_TRACK(self.b)
            t.SetStart(pcbnew.VECTOR2I(M(x1), M(y1))); t.SetEnd(pcbnew.VECTOR2I(M(x2), M(y2)))
            t.SetWidth(M(w)); t.SetLayer(LAYER[layer]); t.SetNet(self.net(net)); self.b.Add(t)

    def via(self, net, x, y, d=0.45, drill=0.25):
        v = pcbnew.PCB_VIA(self.b)
        v.SetPosition(pcbnew.VECTOR2I(M(x), M(y))); v.SetWidth(M(d)); v.SetDrill(M(drill))
        v.SetNet(self.net(net)); self.b.Add(v)

    def zone(self, net, pts, layer='F', prio=0, clearance=0.15, minw=0.15, solid=True, name=''):
        z = pcbnew.ZONE(self.b)
        z.SetLayer(LAYER[layer]); z.SetNet(self.net(net)); z.SetAssignedPriority(prio)
        z.SetLocalClearance(M(clearance)); z.SetMinThickness(M(minw)); z.SetZoneName(name)
        z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL if solid else pcbnew.ZONE_CONNECTION_THERMAL)
        z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
        o = z.Outline(); o.NewOutline()
        for x, y in pts:
            o.Append(M(x), M(y))
        self.b.Add(z)
        return z

    def save(self, path, fill=True):
        if fill:
            pcbnew.ZONE_FILLER(self.b).Fill(self.b.Zones())
        pcbnew.SaveBoard(path, self.b)
