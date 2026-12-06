#!/usr/bin/env python3
"""Plan shifter x positions and GPIO assignment for hp5x21_interface_v2 from real pad geometry.

Writes assign.json:
  shifters: {IC1: x, ...}
  sig2ch:   {'IO1_D': ('IC1', 0..7)}   channel k = A_k (pin 3+k) <-> B_k (pin 21-k)
  ch2gpio:  {'IC1:0': 17, ...}
  oe_gpio:  n
"""
import json, math, sys, pcbnew
sys.path.insert(0, '/tmp/claude-1000/s/978306234737/scratchpad/gen2')
from v2place import *

MM = pcbnew.FromMM
STD = '/usr/share/kicad/footprints/{}.pretty'
LIB = {'alvarop': '/home/alvaro/code/kicad6/footprints/alvarop.pretty'}


def load(fpid, x, y, rot, back=False):
    lib, name = fpid.split(':')
    fp = pcbnew.FootprintLoad(LIB.get(lib, STD.format(lib)), name)
    b.Add(fp)
    fp.SetPosition(pcbnew.VECTOR2I(MM(x), MM(y)))
    if back:
        fp.Flip(fp.GetPosition(), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
    fp.SetOrientationDegrees(rot)
    return fp


def pads(fp):
    return {p.GetNumber(): (p.GetPosition().x / 1e6, p.GetPosition().y / 1e6) for p in fp.Pads()}


b = pcbnew.BOARD()
J = load('alvarop:305-036-520-202', *J2_POS)
jp = pads(J)

# connector pin -> signal (fixed by the A4 card, HP manual Table 3-1 / v1 interface)
SIG = {'5': 'IO1_D', '6': 'IO1_A', '7': 'IO1_B', '8': 'IO1_C', '9': 'IO4_B', '10': 'IO4_C', '11': 'IO5_A', '12': 'IO5_D',
       '13': 'IO5_B', '14': 'IO5_C', '15': 'IO0_C', '16': 'IO0_B', '17': 'IO0_A', '18': 'IO0_D',
       'E': 'IO2_D', 'F': 'IO2_A', 'H': 'IO2_B', 'J': 'IO2_C', 'K': 'IO4_D', 'L': 'IO4_A', 'M': 'IO3_C', 'N': 'IO3_B',
       'P': 'IO3_D', 'R': 'IO3_A'}
GROUPS = {'IC1': ['5', '6', '7', '8', 'E', 'F', 'H', 'J'],
          'IC2': ['9', '10', '11', '12', 'K', 'L', 'M', 'N'],
          'IC3': ['13', '14', '15', '16', '17', '18', 'P', 'R']}
for p in ('1', '3', 'A', 'C'):
    print('J2', p, jp[p])

out = {'shifters': {}, 'sig2ch': {}, 'ch2gpio': {}, 'shifter_rot': None}
chB = []  # (ref, k, (x, y)) for B pads
for ref, pins in GROUPS.items():
    xs = [jp[p][0] for p in pins]
    x = round((min(xs) + max(xs)) / 2, 2)
    # choose rotation so A side (pins 3-10) faces the connector (smaller y)
    rot = 90
    fp = load(TSSOP, x, SHIFTER_Y, rot)
    pp = pads(fp)
    if pp['3'][1] > pp['14'][1]:
        rot = -90
        fp.SetOrientationDegrees(rot)
        pp = pads(fp)
    out['shifters'][ref] = x
    out['shifter_rot'] = rot
    # A pads sorted by x  <->  signals sorted by connector x (number row first on ties: it is nearer the edge)
    a = sorted(range(8), key=lambda k: pp[str(3 + k)][0])
    s = sorted(pins, key=lambda p: (jp[p][0], jp[p][1]))
    for k, p in zip(a, s):
        out['sig2ch'][SIG[p]] = (ref, k)
    for k in range(8):
        chB.append((ref, k, pp[str(21 - k)]))

# RP2354B with the rotated cluster
cl = cluster_positions()
U = load('alvarop:RPi_RP2350B_QFN-80_Vias', cl['U1'][0], cl['U1'][1], cl['U1'][2])
up = pads(U)
# pad number -> GPIO (RP2350B QFN-80)
PAD2GPIO = {}
gp = {1: 4, 2: 5, 3: 6, 4: 7, 6: 8, 7: 9, 8: 10, 9: 11, 11: 12, 12: 13, 13: 14, 14: 15, 16: 16, 17: 17, 18: 18, 19: 19,
      20: 20, 21: 21, 22: 22, 23: 23, 25: 24, 26: 25, 27: 26, 28: 27, 36: 28, 37: 29, 38: 30, 39: 31, 40: 32,
      42: 33, 43: 34, 44: 35, 45: 36, 46: 37, 47: 38, 48: 39, 49: 40, 52: 41, 53: 42, 54: 43, 55: 44, 56: 45, 57: 46, 58: 47,
      77: 0, 78: 1, 79: 2, 80: 3}
RADIO = {23, 24, 25, 29}             # Pico W / Pico 2 W defaults: WL_ON, DATA, CS, CLK
RESERVED = RADIO | set(range(32, 48)) | {0, 1, 2, 3}       # data uses GPIO4-27 only       # ADC pins kept for sensing; GPIO0-3 spare on the USB side
cx, cy = cl['U1'][:2]


def t(pt):  # angle, 0 = pointing down (south), increasing clockwise (south -> west -> north -> east)
    dx, dy = pt[0] - cx, pt[1] - cy
    return math.degrees(math.atan2(-dx, dy)) % 360


cand = []
for pad, g in gp.items():
    if g in RESERVED:
        continue
    pos = up[str(pad)]
    cand.append((t(pos), g, pos))
cand.sort()
# keep only candidates on the up-facing and left-facing sides (t between 45 and 225)
cand = [c for c in cand if 45 <= c[0] <= 225]
chB.sort(key=lambda c: t(c[2]))
print(len(cand), 'candidate GPIOs for', len(chB), 'channels')
assert len(cand) >= len(chB)
# monotonic assignment, skipping len(cand)-len(chB) candidates, minimising angular error (DP)
n, m = len(chB), len(cand)
INF = 1e18
dp = [[INF] * (m + 1) for _ in range(n + 1)]
dp[0] = [0.0] * (m + 1)
choice = {}
for i in range(1, n + 1):
    for j in range(1, m + 1):
        skip = dp[i][j - 1]
        take = dp[i - 1][j - 1] + abs(t(chB[i - 1][2]) - cand[j - 1][0])
        if take <= skip:
            dp[i][j] = take; choice[(i, j)] = 'take'
        else:
            dp[i][j] = skip; choice[(i, j)] = 'skip'
i, j = n, m
used = set()
while i > 0:
    if choice[(i, j)] == 'take':
        ref, k, _ = chB[i - 1]
        out['ch2gpio'][f'{ref}:{k}'] = cand[j - 1][1]
        used.add(cand[j - 1][1])
        i -= 1
    j -= 1
left = [c for c in cand if c[1] not in used]
out['oe_gpio'] = 3
out['spare_gpio'] = [c[1] for c in left]
print(json.dumps(out, indent=1))
json.dump(out, open('/tmp/claude-1000/s/978306234737/scratchpad/gen2/assign.json', 'w'), indent=1)
