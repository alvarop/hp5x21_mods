#!/usr/bin/env python3
"""Approximate overlap check for a generated .kicad_sch: text/labels/power symbols/symbol bodies.
Usage: schcheck.py file.kicad_sch   -> prints overlapping pairs"""
import math, re, sys

def parse(s):
    toks = re.findall(r'\(|\)|"(?:[^"\\]|\\.)*"|[^\s()]+', s)
    st = [[]]
    for t in toks:
        if t == '(':
            st.append([])
        elif t == ')':
            x = st.pop(); st[-1].append(x)
        else:
            st[-1].append(t[1:-1] if t.startswith('"') else t)
    return st[0][0]

def kids(n, name): return [c for c in n if isinstance(c, list) and c and c[0] == name]
def kid(n, name):
    k = kids(n, name); return k[0] if k else None

S = parse(open(sys.argv[1]).read())
CW = 0.9  # char width factor

def tbox(txt, x, y, size, ang, hj, vj):
    w, h = len(txt) * size * CW, size * 1.1
    horiz = ang % 180 == 0
    if not horiz:
        w, h = h, w
    if horiz:
        x0 = {'left': x, 'right': x - w}.get(hj, x - w / 2)
        y0 = {'bottom': y - h, 'top': y}.get(vj, y - h / 2)
    else:   # vertical text reads bottom->top; 'left' justify grows upward
        y0 = {'left': y - h, 'right': y}.get(hj, y - h / 2)
        x0 = {'bottom': x - w, 'top': x}.get(vj, x - w / 2)
    return (x0, y0, x0 + w, y0 + h)

def just(eff):
    j = kid(eff, 'justify') if eff else None
    hj = vj = None
    for t in (j or [])[1:]:
        if t in ('left', 'right'): hj = t
        if t in ('top', 'bottom'): vj = t
    return hj, vj

def size_of(eff):
    f = kid(eff, 'font'); sz = kid(f, 'size') if f else None
    return float(sz[1]) if sz else 1.27

# ---- library geometry ----------------------------------------------------------------
libgeo = {}
for ls in kids(kid(S, 'lib_symbols'), 'symbol'):
    pts = []
    def walk(n):
        for c in n:
            if not isinstance(c, list): continue
            if c[0] == 'rectangle':
                pts.extend([tuple(map(float, kid(c, 'start')[1:3])), tuple(map(float, kid(c, 'end')[1:3]))])
            elif c[0] in ('polyline',):
                for xy in kids(kid(c, 'pts'), 'xy'): pts.append((float(xy[1]), float(xy[2])))
            elif c[0] == 'circle':
                cx, cy = map(float, kid(c, 'center')[1:3]); r = float(kid(c, 'radius')[1])
                pts.extend([(cx - r, cy - r), (cx + r, cy + r)])
            elif c[0] == 'arc':
                for k in ('start', 'mid', 'end'): pts.append(tuple(map(float, kid(c, k)[1:3])))
            elif c[0] == 'pin':
                at = kid(c, 'at'); L = float(kid(c, 'length')[1]); a = math.radians(float(at[3]))
                x, y = float(at[1]), float(at[2])
                pts.extend([(x, y), (x + L * math.cos(a), y + L * math.sin(a))])
            elif c[0] == 'symbol':
                walk(c)
    walk(ls)
    libgeo[ls[1]] = pts

boxes = []   # (kind, owner, desc, box)
for sy in kids(S, 'symbol'):
    lid = kid(sy, 'lib_id')[1]; at = kid(sy, 'at'); sx, sy_, rot = float(at[1]), float(at[2]), float(at[3])
    ref = [p[2] for p in kids(sy, 'property') if p[1] == 'Reference'][0]
    t = math.radians(rot)
    P = [(sx + x * math.cos(t) - y * math.sin(t), sy_ - (x * math.sin(t) + y * math.cos(t))) for x, y in libgeo.get(lid, [])]
    if P:
        xs, ys = [p[0] for p in P], [p[1] for p in P]
        b = (min(xs), min(ys), max(xs), max(ys))
        if ref.startswith('#PWR'):
            b = (b[0] - 0.3, b[1] - 0.3, b[2] + 0.3, b[3] + 0.3)
        boxes.append(('body', ref, lid, b))
    for p in kids(sy, 'property'):
        if p[1] not in ('Reference', 'Value'): continue
        eff = kid(p, 'effects')
        if kid(p, 'hide') and kid(p, 'hide')[1] == 'yes': continue
        if eff and any(isinstance(c, list) and c[0] == 'hide' and c[1] == 'yes' for c in eff): continue
        pat = kid(p, 'at'); ang = (float(pat[3]) + rot) % 180
        hj, vj = just(eff)
        boxes.append(('field', ref, p[2], tbox(p[2], float(pat[1]), float(pat[2]), size_of(eff), ang, hj, vj)))

for lb in kids(S, 'label'):
    at = kid(lb, 'at'); eff = kid(lb, 'effects'); hj, vj = just(eff)
    boxes.append(('label', None, lb[1], tbox(lb[1], float(at[1]), float(at[2]), size_of(eff), float(at[3]), hj, vj)))
for tx in kids(S, 'text'):
    at = kid(tx, 'at'); eff = kid(tx, 'effects'); hj, vj = just(eff)
    boxes.append(('text', None, tx[1][:30], tbox(tx[1], float(at[1]), float(at[2]), size_of(eff), float(at[3]), hj, vj)))

def hit(a, b, m=0.1):
    return a[0] < b[2] - m and b[0] < a[2] - m and a[1] < b[3] - m and b[1] < a[3] - m

n = 0
for i in range(len(boxes)):
    for j in range(i + 1, len(boxes)):
        A, B = boxes[i], boxes[j]
        if A[0] == 'body' and B[0] == 'body' and not (A[1].startswith('#PWR') or B[1].startswith('#PWR')):
            if not hit(A[3], B[3], 0.3): continue
        if A[1] and A[1] == B[1]: continue                      # own field inside own body
        if 'body' in (A[0], B[0]):
            bd, ot = (A, B) if A[0] == 'body' else (B, A)
            if bd[1].startswith('#PWR') and ot[0] == 'body' and ot[1].startswith('#PWR') is False:
                pass
        if hit(A[3], B[3]):
            n += 1
            c = ((A[3][0] + A[3][2]) / 2, (A[3][1] + A[3][3]) / 2)
            print(f'@({c[0]:6.1f},{c[1]:6.1f})  {A[0]}:{A[1] or ""}:{A[2]}  <->  {B[0]}:{B[1] or ""}:{B[2]}')
print(n, 'overlaps', file=sys.stderr)
