#!/usr/bin/env python3
"""Generate hp5x21_power.kicad_sch (KiCad 10) from a compact netlist description.

Every connection is a short wire stub from the pin tip, ending in either a power
symbol (GND/+5V/VBUS) or a local net label. Unused pins get no-connect flags.
"""
import math, re, sys, uuid
sys.path.insert(0, __import__('os').path.dirname(__file__))
from symlib import get, pins, block

PROJECT = 'hp5x21_power'
OUT = sys.argv[1]
SCH_UUID = '67972a2f-d1af-44ff-8b55-eac082d92f3e'
U = lambda: str(uuid.uuid4())
KL = '/usr/share/kicad/symbols/'
Q = '/home/alvaro/code/kicad6/symbols/quesadillon.kicad_sym'

# ---- library symbols ------------------------------------------------------
def load(lib_id):
    lib, name = lib_id.split(':')
    path = Q if lib == 'quesadillon' else KL + lib + '.kicad_sym'
    b = get(path, name)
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

def symbol(lib_id, ref, value, x, y, rot=0, fields=None, power=False, in_bom=True, refpos=None, valpos=None, just='left'):
    fields = dict(fields or {})
    for k in ('Footprint', 'Datasheet', 'Description'):
        fields.setdefault(k, '')
    pm = pinmap(lib_id)
    rx, ry = (x, y - 3.81) if not power else (x, y + 5.08)
    o = (f'\t(symbol\n\t\t(lib_id "{lib_id}")\n\t\t(at {x} {y} {rot})\n\t\t(unit 1)\n\t\t(body_style 1)\n'
         f'\t\t(exclude_from_sim no)\n\t\t(in_bom {"yes" if in_bom and not power else "no"})\n\t\t(on_board {"no" if power else "yes"})\n'
         f'\t\t(in_pos_files {"no" if power else "yes"})\n\t\t(dnp {"yes" if ref in DNP else "no"})\n\t\t(fields_autoplaced yes)\n\t\t(uuid "{U()}")\n')
    fa = 90 if rot in (90, 270) else 0       # field angle relative to symbol: keeps text horizontal
    if power:
        refpos = refpos or (x, y + 3.81)
        valpos = valpos or (x, y + 3.81)
        just = None
    rp = refpos or (x + 2.54, y - 1.27)
    vp = valpos or (x + 2.54, y + 1.27)
    o += prop('Reference', ref, rp[0], rp[1], fa, hide=power, just=just)
    o += prop('Value', value, vp[0], vp[1], fa, just=just)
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

POWER = {'GND': 'power:GND', '+5V': 'power:+5V'}

def power_sym(net, x, y, outward):
    lib_id = POWER[net]
    a = pinmap(lib_id)['1']['a']
    rot = int((outward - a) % 360)
    pwr_n[0] += 1
    vx, vy = step(x, y, outward, 3.81)
    symbol(lib_id, f'#PWR{pwr_n[0]:02d}', net, x, y, rot, power=True, refpos=(vx, vy), valpos=(vx, vy))

DNP = {'J3'}   # backup 5V header: fitted only if the card traces can't carry the boost current
PIN = {}
def place(lib_id, ref, value, x, y, rot=0, nets=None, fields=None, stub=2.54, refpos=None, valpos=None, just='left', in_bom=True):
    """nets: {pin_number: net_name, None (no-connect) or '~' (wired by link())}"""
    symbol(lib_id, ref, value, x, y, rot, fields, refpos=refpos, valpos=valpos, just=just, in_bom=in_bom)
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
        ex, ey = step(px, py, out, slen)
        wire((px, py), (ex, ey))
        if net in POWER:
            if int(out) % 180 == 0:          # horizontal pin: corner, then upright symbol
                up = 270 if net == 'GND' else 90
                cx, cy = step(ex, ey, up, 2.54)
                wire((ex, ey), (cx, cy))
                power_sym(net, cx, cy, up)
            else:
                power_sym(net, ex, ey, out)
        else:
            label(net, ex, ey, int(out) % 360)

def link(a, b):
    wire(PIN[a], PIN[b])

def flag(net, x, y):
    """PWR_FLAG on a net, via a power symbol (or label) at the same point."""
    pwr_n[0] += 1
    symbol('power:PWR_FLAG', f'#FLG{pwr_n[0]:02d}', 'PWR_FLAG', x, y, 0, power=True, refpos=(x, y - 3.81), valpos=(x, y - 3.81))
    wire((x, y), (x, y + 2.54))
    if net in POWER:
        power_sym(net, x, y + 2.54, 270)
    else:
        label(net, x, y + 2.54, 270)

# ---- parts ----------------------------------------------------------------
# v1.1: 5V arrives from the interface board through the A4 card (A4J1 3+C / 1+A -> XA4 B / E). No USB-C, fuse,
# TVS or LED here any more (they are on interface v2). Passives are hand-solder footprints (0805; bleeder 1206) on the bottom side.
C0805 = 'Capacitor_SMD:C_0805_2012Metric_Pad1.18x1.45mm_HandSolder'
R1206 = 'Resistor_SMD:R_1206_3216Metric_Pad1.30x1.75mm_HandSolder'   # bleeder: 0805's 0.8 mm pad gap is under the 1 mm HV clearance
def mpn(m, mfr):
    return {'MPN': m, 'Manufacturer': mfr}

# 5V reservoir at the module input -------------------------------------------------
place('Device:C_Small', 'C1', '22uF', 127.0, 96.52, 0, nets={'1': '+5V', '2': 'GND'},
      fields={'Footprint': C0805, 'Description': 'Bulk at module input: the boost pulls pulsed current at the end of the A4 card traces (10V X5R)',
              **mpn('CL21A226MPQNNNE', 'Samsung Electro-Mechanics')})
place('Device:C_Small', 'C2', '22uF', 137.16, 96.52, 0, nets={'1': '+5V', '2': 'GND'},
      fields={'Footprint': C0805, 'Description': 'Bulk at module input (10V X5R)',
              **mpn('CL21A226MPQNNNE', 'Samsung Electro-Mechanics')})
place('Device:C_Small', 'C3', '100nF', 147.32, 96.52, 0, nets={'1': '+5V', '2': 'GND'},
      fields={'Footprint': C0805, 'Description': 'HF decoupling at module input (50V X7R)',
              **mpn('CL21B104KBCNNNC', 'Samsung Electro-Mechanics')})

# HV module -------------------------------------------------------------------
place('quesadillon:NCH8200HV', 'U1', 'NCH8200HV', 182.88, 88.9, 0, refpos=(182.88, 81.28), valpos=(182.88, 96.52), just=None,
      nets={'1': '+5V', '2': 'GND', '3': 'HV', '4': 'GND'},
      fields={'Footprint': 'alvarop:Omnixie_NCH8200HV_SMD',
              'Datasheet': 'https://media-cdn.elecrow.com/media/qb/tmp/common/file/2023/09/NCH8200HV_Datasheet_EN_v2.1.0.3_a8167951c1351173ce922150fd08f003.pdf',
              'Description': 'Omnixie 170V boost module, hand-soldered (or 1x2 sockets). Pinout inferred from 3D model: verify GND-GND continuity',
              'MPN': 'NCH8200HV', 'Manufacturer': 'Omnixie'})
place('Device:R_Small', 'R4', '470k', 208.28, 91.44, 0, nets={'1': 'HV', '2': '~'},
      fields={'Footprint': R1206, 'Description': 'HV bleeder (1206, 200V working), 2x470k = 0.18mA, 31mW',
              **mpn('RMCF1206FT470K', 'Stackpole Electronics')})
place('Device:R_Small', 'R5', '470k', 208.28, 101.6, 0, nets={'1': '~', '2': 'GND'},
      fields={'Footprint': R1206, 'Description': 'HV bleeder, second half',
              **mpn('RMCF1206FT470K', 'Stackpole Electronics')})

# A4 connector ------------------------------------------------------------------
J2 = {'B': '+5V', 'E': ('GND', 7.62), '6': 'HV'}
for p in 'ACDF12345':
    J2[p] = None
place('quesadillon:HP5x21_XA4', 'J2', '305-012-520-202', 248.92, 88.9, 0, nets=J2, refpos=(248.92, 76.2), valpos=(248.92, 101.6), just=None,
      fields={'Footprint': 'alvarop:305-012-520-202',
              'Datasheet': 'https://files.edac.net/edac/content/series/og/English/EDAC%20305%20315%20355%20Series%20Card%20Edge%20Connectors%20English%20Ordering%20Guide.pdf',
              'Description': 'Mates with HP 5321B A4 middle edge (XA4). Hand-soldered. DigiKey EDC305122-ND',
              'MPN': '305-012-520-202', 'Manufacturer': 'EDAC'})

link(('R4', '2'), ('R5', '1'))

# Backup 5V wire: same footprint and pin order as interface v2 J4 (1 = +5V, 2 = GND) ----------------
place('Connector_Generic:Conn_01x02', 'J3', 'BACKUP 5V', 116.84, 111.76, 0, refpos=(116.84, 106.68), valpos=(116.84, 109.22), just=None,
      nets={'1': '+5V', '2': 'GND'},
      fields={'Footprint': 'Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical',
              'Description': 'Unpopulated. Backup wire from interface v2 J4 if the A4 card traces cannot carry the boost current'}, in_bom=False)

# Test points -------------------------------------------------------------------
TPF = 'TestPoint:TestPoint_THTPad_D2.0mm_Drill1.0mm'
# +5V / GND: probe J3's holes
place('Connector:TestPoint', 'TP3', 'HV', 142.24, 129.54, 0, nets={'1': 'HV'}, fields={'Footprint': TPF}, in_bom=False)

# Power flags: 5V and GND only come in through connectors ----------------------
flag('+5V', 60.96, 124.46)
flag('GND', 71.12, 124.46)

# Notes -------------------------------------------------------------------------
text('HP 5x21 power: 170V for the A4 nixies, fed with 5V through the A4 card from the interface board (v2)', 25.4, 25.4, 2, True)
text('5V/GND enter at A4J1 3+C / 1+A on the interface board and reach XA4 B / E over the card (measured <= 50mV drop at 0.6A). J3 is a backup wire.', 25.4, 31.75)
text('XA4 pinout from HP 5221B/5321B manual Fig 8-6: B = +5.1V (logic), E = GND, 6 = +155V (nixie anodes). All other pins unused.', 25.4, 35.56)
text('HV: NCH8200HV fixed ~170V. In-counter rail measured 167-169V; 43-45V across A4 R1 (20k) when lit = ~2.2mA/tube. Total HV load ~14mA (30mA max).', 25.4, 39.37)
text('DANGER 170V: keep HV copper >= 1mm from everything else; R4+R5 bleed HV to 0V after power-off.', 25.4, 43.18, 1.27, True)
text('NCH8200HV pinout (VIN/GND left, VOUT/GND right) inferred from Omnixie 3D model + datasheet diagram:\\nverify with a meter that pins 2 and 4 are both GND before first power-up.', 25.4, 140.97)

# ---- assemble -------------------------------------------------------------------
hdr = (f'(kicad_sch\n\t(version 20260306)\n\t(generator "eeschema")\n\t(generator_version "10.0")\n'
       f'\t(uuid "{SCH_UUID}")\n\t(paper "A4")\n\t(title_block\n\t\t(title "HP 5x21 Power (NCH8200HV)")\n'
       f'\t\t(date "2026-12-21")\n\t\t(rev "1.2")\n\t\t(company "alvarop.com")\n\t)\n\t(lib_symbols\n')
libs = ''.join('\t\t' + b.replace('\n', '\n\t') + '\n' for b in LIBS.values())
doc = hdr + libs + '\t)\n' + ''.join(items) + '\t(sheet_instances\n\t\t(path "/"\n\t\t\t(page "1")\n\t\t)\n\t)\n\t(embedded_fonts no)\n)\n'
open(OUT, 'w').write(doc)
print('wrote', OUT, len(items), 'items')
