#!/usr/bin/env python3
"""Stage 5f: C19 removed (the RM2 already has C40, 10 uF, at its supply pin). Edits the board in place:
C19, its GND via and stubs go; the C40 -> RM2 pin 14 diagonal it joined is one segment again."""
import sys
from rlib import Board

B = Board(sys.argv[1])
b = B.b
mm = lambda v: round(v / 1e6, 3)
fp = b.FindFootprintByReference('C19')
pads = {(mm(p.GetPosition().x), mm(p.GetPosition().y)): p.GetNetname() for p in fp.Pads()}
ends = lambda t: [(mm(t.GetStart().x), mm(t.GetStart().y)), (mm(t.GetEnd().x), mm(t.GetEnd().y))]
stubs = [t for t in b.GetTracks() if t.GetClass() == 'PCB_TRACK' and set(ends(t)) & set(pads)]
assert len(stubs) == 2, len(stubs)
far = {}
for t in stubs:
    far[t.GetNetname()] = [e for e in ends(t) if e not in pads][0]
    b.Delete(t)
gv = [v for v in b.GetTracks() if v.GetClass() == 'PCB_VIA' and v.GetNetname() == 'GND'
      and (mm(v.GetPosition().x), mm(v.GetPosition().y)) == far['GND']]
assert len(gv) == 1
b.Delete(gv[0])
j = far['+3V3']                                     # junction on the C40 -> pin 14 diagonal
seg = [t for t in b.GetTracks() if t.GetClass() == 'PCB_TRACK' and t.GetNetname() == '+3V3' and j in ends(t)]
assert len(seg) == 2, len(seg)
a, c = [[e for e in ends(t) if e != j][0] for t in seg]
w = seg[0].GetWidth() / 1e6
for t in seg:
    b.Delete(t)
B.track('+3V3', w, [a, c])
b.Delete(fp)
B.save(sys.argv[1])
print('stage 5f done', far, a, c)
