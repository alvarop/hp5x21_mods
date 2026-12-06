#!/usr/bin/env python3
"""Generate hp5x21_interface_v2.kicad_sch (KiCad 10): RP2354B + Radio Module 2 + 3x 74LVC4245 + USB-C.

Every connection is a short wire stub from the pin tip ending in a power symbol or a local net label.
GPIO <-> shifter channel assignment comes from plan.py (assign.json), derived from the board geometry.
"""
import json, math, os, re, sys, uuid
HERE = os.path.dirname(os.path.abspath(__file__ if '__file__' in dir() else sys.argv[0]))
sys.path.insert(0, HERE)
from symlib import get, pins, block

PROJECT = 'hp5x21_interface_v2'
OUT = sys.argv[1]
SCH_UUID = 'b3c1e7a4-5d2f-4a8e-9c61-2f0d8e7a4b15'
# keep symbol UUIDs of the existing schematic (the board links footprints to them); RENAME maps new ref -> old ref
RENAME = {'JP1': 'JP2'}
KEEP = {}
TITLE_BLOCK = None
if os.path.exists(OUT):
    for m in re.finditer(r'\(fields_autoplaced yes\)\n\t\t\(uuid "([^"]+)"\)\n\t\t\(property "Reference" "([^"#][^"]*)"', open(OUT).read()):
        KEEP[m.group(2)] = m.group(1)
    _m = re.search(r'\n(\t\(title_block\n.*?\n\t\)\n)', open(OUT).read(), re.S)
    TITLE_BLOCK = _m.group(1) if _m else None

U = lambda: str(uuid.uuid4())
KL = '/usr/share/kicad/symbols/'
LIBFILES = {
    'quesadillon': '/home/alvaro/code/kicad6/symbols/quesadillon.kicad_sym',
    'samacsys': '/home/alvaro/code/kicad6/symbols/samacsys.kicad_sym',
    'easyeda': os.path.join(HERE, 'easyeda_up.kicad_sym'),   # kicad-cli sym upgrade of kicad6 easyeda lib
}
NOPOS = {'J2', 'J3', 'J4', 'JP1', 'U5', 'TP1', 'TP2', 'TP3', 'TP4', 'TP5'}   # hand-soldered: 36-pin THT connector, RM2 (reflow by hand)
DNP = {'U5', 'J4'}   # not stuffed by JLC: RM2 (Digi-Key, reflow by hand), backup 5V header (only if needed)

# ---- library symbols ------------------------------------------------------
def flat(path, name):
    """Symbol block from a library, with (extends ...) resolved."""
    s = open(path).read()
    i = s.find(f'(symbol "{name}"')
    assert i >= 0, (path, name)
    b = block(s, i)
    m = re.search(r'\(extends "([^"]+)"\)', b[:400])
    if not m:
        return b
    base = flat(path, m.group(1))
    props = re.findall(r'\n\t\t\(property "[^"]+".*?\n\t\t\)', b, re.S)
    body = re.sub(r'\n\t\t\(property "[^"]+".*?\n\t\t\)', '', base, flags=re.S)
    body = body.replace(f'(symbol "{m.group(1)}_', f'(symbol "{name}_').replace(f'(symbol "{m.group(1)}"', f'(symbol "{name}"', 1)
    k = body.find('\n', body.find('(on_board'))
    return body[:k] + ''.join(props) + body[k:]

def load(lib_id):
    lib, name = lib_id.split(':')
    path = LIBFILES.get(lib, KL + lib + '.kicad_sym')
    b = flat(path, name)
    if lib == 'easyeda':
        b = b.replace('(pin unspecified', '(pin passive')
    return b.replace(f'(symbol "{name}"', f'(symbol "{lib_id}"', 1)

LIBS = {}
def lib(lib_id):
    if lib_id not in LIBS:
        LIBS[lib_id] = load(lib_id)
    return LIBS[lib_id]

def pinmap(lib_id):
    return {p['num']: p for p in pins(lib(lib_id))}

# ---- geometry -------------------------------------------------------------
G = 1.27
def snap(v): return round(round(v / G) * G, 4)

def pin_pos(sx, sy, rot, p):
    t = math.radians(rot)
    X = sx + (p['x'] * math.cos(t) - p['y'] * math.sin(t))
    Y = sy - (p['x'] * math.sin(t) + p['y'] * math.cos(t))
    out = (p['a'] + rot + 180) % 360          # outward direction, y-up degrees
    return round(X, 4), round(Y, 4), out

def step(x, y, ang, d=2.54):
    t = math.radians(ang)
    return round(x + d * math.cos(t), 4), round(y - d * math.sin(t), 4)

# ---- output accumulators --------------------------------------------------
items = []
pwr_n = [0]

def font(just=None, hide=False):
    j = f'\n\t\t\t\t(justify {just})' if just else ''
    return f'(effects\n\t\t\t\t(font\n\t\t\t\t\t(size 1.27 1.27)\n\t\t\t\t){j}\n\t\t\t)'

def prop(name, val, x, y, ang=0, hide=False, just=None):
    h = '\n\t\t\t(hide yes)' if hide else ''
    return (f'\t\t(property "{name}" "{val}"\n\t\t\t(at {x} {y} {ang}){h}\n\t\t\t(show_name no)\n'
            f'\t\t\t(do_not_autoplace no)\n\t\t\t{font(just)}\n\t\t)\n')

def symbol(lib_id, ref, value, x, y, rot=0, fields=None, power=False, in_bom=True, refpos=None, valpos=None, just='left', hide_value=False):
    fields = dict(fields or {})
    for k in ('Footprint', 'Datasheet', 'Description'):
        fields.setdefault(k, '')
    pm = pinmap(lib_id)
    rx, ry = (x, y - 3.81) if not power else (x, y + 5.08)
    o = (f'\t(symbol\n\t\t(lib_id "{lib_id}")\n\t\t(at {x} {y} {rot})\n\t\t(unit 1)\n\t\t(body_style 1)\n'
         f'\t\t(exclude_from_sim no)\n\t\t(in_bom {"yes" if in_bom and not power else "no"})\n\t\t(on_board {"no" if power else "yes"})\n'
         f'\t\t(in_pos_files {"no" if power or ref in NOPOS else "yes"})\n\t\t(dnp {"yes" if ref in DNP else "no"})\n\t\t(fields_autoplaced yes)\n\t\t(uuid "{KEEP.get(RENAME.get(ref, ref)) or U()}")\n')
    fa = 90 if rot in (90, 270) else 0       # field angle relative to symbol: keeps text horizontal
    if power:
        refpos = refpos or (x, y + 3.81)
        valpos = valpos or (x, y + 3.81)
        just = None
    rp = refpos or (x + 2.54, y - 1.27)
    vp = valpos or (x + 2.54, y + 1.27)
    o += prop('Reference', ref, rp[0], rp[1], fa, hide=power, just=just)
    o += prop('Value', value, vp[0], vp[1], fa, hide=hide_value, just=just)
    for k, v in fields.items():
        o += prop(k, v, x, y, fa, hide=True)
    for num in sorted(set(pm)):
        o += f'\t\t(pin "{num}"\n\t\t\t(uuid "{U()}")\n\t\t)\n'
    o += (f'\t\t(instances\n\t\t\t(project "{PROJECT}"\n\t\t\t\t(path "/{SCH_UUID}"\n'
          f'\t\t\t\t\t(reference "{ref}")\n\t\t\t\t\t(unit 1)\n\t\t\t\t)\n\t\t\t)\n\t\t)\n\t)\n')
    items.append(o)

def wire(a, b):
    items.append(f'\t(wire\n\t\t(pts\n\t\t\t(xy {a[0]} {a[1]}) (xy {b[0]} {b[1]})\n\t\t)\n'
                 f'\t\t(stroke\n\t\t\t(width 0)\n\t\t\t(type default)\n\t\t)\n\t\t(uuid "{U()}")\n\t)\n')

def label(name, x, y, ang):
    just = {0: 'left bottom', 90: 'left bottom', 180: 'right bottom', 270: 'right bottom'}[ang]
    items.append(f'\t(label "{name}"\n\t\t(at {x} {y} {ang})\n\t\t{font(just)}\n\t\t(uuid "{U()}")\n\t)\n')

def noconn(x, y):
    items.append(f'\t(no_connect\n\t\t(at {x} {y})\n\t\t(uuid "{U()}")\n\t)\n')

def text(t, x, y, size=1.27, bold=False):
    b = '\n\t\t\t\t\t(bold yes)' if bold else ''
    items.append(f'\t(text "{t}"\n\t\t(exclude_from_sim no)\n\t\t(at {x} {y} 0)\n\t\t(effects\n\t\t\t(font\n'
                 f'\t\t\t\t(size {size} {size}){b}\n\t\t\t)\n\t\t\t(justify left bottom)\n\t\t)\n\t\t(uuid "{U()}")\n\t)\n')

POWER = {'GND': 'power:GND', '+5V': 'power:+5V', '+3V3': 'power:+3V3', '+1V1': 'power:+1V1'}   # VBUS is a local label (J1 pin stack)

def power_sym(net, x, y):
    """Power symbols are never rotated: GND points down, supplies point up. Value text below GND, above supplies."""
    lib_id = POWER[net]
    pwr_n[0] += 1
    v = (x, round(y + 3.81, 4)) if net == 'GND' else (x, round(y - 3.556, 4))
    symbol(lib_id, f'#PWR{pwr_n[0]:02d}', net, x, y, 0, power=True, refpos=v, valpos=v)

def junction(x, y):
    items.append(f'\t(junction\n\t\t(at {x} {y})\n\t\t(diameter 0)\n\t\t(color 0 0 0 0)\n\t\t(uuid "{U()}")\n\t)\n')

def route(*pts):
    """orthogonal polyline through the given points (pin keys or (x, y))"""
    P = [PIN[p] if p in PIN else p for p in pts]
    for a, b in zip(P, P[1:]):
        assert a[0] == b[0] or a[1] == b[1], (a, b)
        wire(a, b)

def pwr_stub(net, px, py, out, slen, jog=2.54):
    """stub from a pin to an upright power symbol; a pin facing the wrong way gets a stub plus a sideways jog"""
    want = 270 if net == 'GND' else 90
    out = int(round(out)) % 360
    if out % 180 == 0 or out == want:
        ex, ey = step(px, py, out, slen)
        wire((px, py), (ex, ey)); power_sym(net, ex, ey)
        return
    ex, ey = step(px, py, out, max(slen, 5.08))
    wire((px, py), (ex, ey)); wire((ex, ey), (round(ex + jog, 4), ey))
    power_sym(net, round(ex + jog, 4), ey)

PIN = {}
def place(lib_id, ref, value, x, y, rot=0, nets=None, fields=None, stub=2.54, refpos=None, valpos=None, just='left', in_bom=True, hide_value=False):
    """nets: {pin_number: net_name, None (no-connect) or '~' (wired by link())}"""
    symbol(lib_id, ref, value, x, y, rot, fields, refpos=refpos, valpos=valpos, just=just, in_bom=in_bom, hide_value=hide_value)
    pm = pinmap(lib_id)
    done = set()
    for num, net in (nets or {}).items():
        px, py, out = pin_pos(x, y, rot, pm[num])
        key = (px, py)
        PIN[(ref, num)] = key
        if key in done:
            continue           # stacked (hidden) pins share the same tip
        done.add(key)
        if net == '~':
            continue
        if net is None:
            noconn(px, py)
            continue
        slen = stub
        if isinstance(net, tuple):
            net, slen = net
        if net in POWER:
            pwr_stub(net, px, py, out, slen)
            continue
        ex, ey = step(px, py, out, slen)
        wire((px, py), (ex, ey))
        label(net, ex, ey, int(out) % 360)

def link(a, b):
    wire(PIN[a], PIN[b])

def flag(net, x, y):
    """PWR_FLAG on a net. Supplies: upright power symbol on top, flag hanging below. GND / labels: flag on top."""
    pwr_n[0] += 1
    if net in POWER and net != 'GND':
        power_sym(net, x, y)
        wire((x, y), (x, y + 2.54))
        pwr_n[0] += 1
        symbol('power:PWR_FLAG', f'#FLG{pwr_n[0]:02d}', 'PWR_FLAG', x, y + 2.54, 180, power=True,
               refpos=(x, y + 6.35), valpos=(x, y + 6.35))
        return
    symbol('power:PWR_FLAG', f'#FLG{pwr_n[0]:02d}', 'PWR_FLAG', x, y, 0, power=True, refpos=(x, y - 3.81), valpos=(x, y - 3.81))
    wire((x, y), (x, y + 2.54))
    if net in POWER:
        power_sym(net, x, y + 2.54)
    else:
        label(net, x, y + 2.54, 270)
