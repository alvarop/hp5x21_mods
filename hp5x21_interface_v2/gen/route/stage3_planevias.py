#!/usr/bin/env python3
"""Stage 3: plane vias. Every SMD pad on GND (In1) or +3V3 (In2) that is not yet tied to a via gets its own
short stub + via just outside the pad, pointing away from its part's centre. Adjacent same-net pins of one
part (e.g. TSSOP GND 11/12, VCCB 23/24) are bridged pad-to-pad and share one via. No GND/3V3 traces
between parts. Edits the board in place.
Skipped here (own stages): J1/U4 (USB), U2 (LDO tab, power stage)."""
import math, sys, pcbnew
from rlib import Board
from viaplace import place_near_pad

SKIP = {'J1', 'U4', 'U2'}
B = Board(sys.argv[1])
b = B.b
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
b.BuildConnectivity()
conn = b.GetConnectivity()


def anchored(p):
    for it in conn.GetConnectedItems(p):
        k = it.GetClass()
        if k == 'PCB_VIA' or (k == 'PAD' and it.HasHole()):
            return True
    return False


def prefer(p):
    """directions to try: away from the footprint centre first, then diagonals, then sideways"""
    f = p.GetParentFootprint()
    c, q = f.GetPosition(), p.GetPosition()
    dx, dy = (q.x - c.x) / 1e6, (q.y - c.y) / 1e6
    h = 'E' if dx > 0 else 'W'
    v = 'S' if dy > 0 else 'N'
    if abs(dx) >= abs(dy):
        return [h, v + h, ('N' if v == 'S' else 'S') + h, v, 'N' if v == 'S' else 'S']
    return [v, v + h, v + ('W' if h == 'E' else 'E'), h, 'W' if h == 'E' else 'E']


todo = [p for p in b.GetPads() if p.GetNetname() in ('GND', '+3V3') and not p.HasHole()
        and p.GetParentFootprint().GetReference() not in SKIP and not anchored(p)]
done = set()
log = []
for p in sorted(todo, key=lambda p: (p.GetParentFootprint().GetReference(), p.GetNumber())):
    key = (p.GetParentFootprint().GetReference(), p.GetNumber(), p.GetPosition().x, p.GetPosition().y)
    if key in done:
        continue
    ref = key[0]
    # bridge same-net neighbours of the same part within one pin pitch (<= 0.8 mm), then one via for the group
    grp = [p]
    for q in todo:
        k2 = (q.GetParentFootprint().GetReference(), q.GetNumber(), q.GetPosition().x, q.GetPosition().y)
        if k2 != key and k2[0] == ref and q.GetNetname() == p.GetNetname() and k2 not in done:
            if math.hypot((q.GetPosition().x - p.GetPosition().x) / 1e6, (q.GetPosition().y - p.GetPosition().y) / 1e6) <= 0.8:
                grp.append(q)
    for q in grp[1:]:
        B.track(p.GetNetname(), 0.2, [(p.GetPosition().x / 1e6, p.GetPosition().y / 1e6), (q.GetPosition().x / 1e6, q.GetPosition().y / 1e6)])
    for q in grp:
        done.add((q.GetParentFootprint().GetReference(), q.GetNumber(), q.GetPosition().x, q.GetPosition().y))
    err = None
    for host in grp:
        try:
            xy = place_near_pad(B, ref, host.GetNumber(), prefer(host))
            log.append(f'{ref}.{"+".join(q.GetNumber() for q in grp)} {p.GetNetname()} via at {xy}')
            break
        except RuntimeError as e:
            err = e
    else:
        log.append(f'FAILED {ref}.{p.GetNumber()}: {err}')
print('\n'.join(log))
B.save(sys.argv[1])
