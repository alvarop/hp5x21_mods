#!/usr/bin/env python3
"""Add the RTC block (U6 RV-3032-C7, BT1 Keystone 3000 / CR1220) to the existing schematic. Run once.
Edits the file in place instead of regenerating it, so every existing symbol keeps its UUID (and its board link)."""
import os, re, uuid
HERE = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(HERE, '../hp5x21_interface_v2.kicad_sch')
LIB = os.path.expanduser('~/code/kicad6/symbols/quesadillon.kicad_sym')
s = open(P).read()
assert '"U6"' not in s, 'RTC already added'
ROOT = re.search(r'\n\t\(uuid "([^"]+)"', s)[1]
U = lambda: str(uuid.uuid4())
n = lambda v: f'{round(v, 2):g}'
FONT = '(effects\n{t}\t(font\n{t}\t\t(size 1.27 1.27)\n{t}\t){j}\n{t})'
def eff(t, j=''):
    return FONT.format(t=t, j=f'\n{t}\t(justify {j})' if j else '')
def block(text, start):                     # balanced (...) starting at start
    d = 0; q = False
    for i in range(start, len(text)):
        c = text[i]
        if c == '"' and text[i-1] != '\\': q = not q
        elif not q:
            d += (c == '(') - (c == ')')
            if d == 0: return text[start:i+1]

# ---- library symbol: pinout from the RV-3032-C7 application manual rev 1.3, section 2.1 ----
PINS = [('2', 'SDA', 'bidirectional', -12.7, 2.54, 0), ('8', 'SCL', 'input', -12.7, 0, 0), ('3', '~{INT}', 'open_collector', -12.7, -2.54, 0),
        ('1', 'VBACKUP', 'power_in', 12.7, 2.54, 180), ('7', 'CLKOUT', 'output', 12.7, 0, 180), ('4', 'EVI', 'input', 12.7, -2.54, 180),
        ('6', 'VDD', 'power_in', 0, 10.16, 270), ('5', 'VSS', 'power_in', 0, -10.16, 90)]
DS = 'https://www.microcrystal.com/fileadmin/Media/Products/RTC/App.Manual/RV-3032-C7_App-Manual.pdf'
def prop(name, val, x, y, hide, t, j='', ang=0):
    h = f'\n{t}\t(hide yes)' if hide else ''
    return f'{t}(property "{name}" "{val}"\n{t}\t(at {n(x)} {n(y)} {ang}){h}\n{t}\t(show_name no)\n{t}\t(do_not_autoplace no)\n{t}\t{eff(t+chr(9), j)}\n{t})\n'
SOIC = 'Package_SON:MicroCrystal_C7_SON-8_1.5x3.2mm_P0.9mm'
sym = ('\t(symbol "RV-3032-C7"\n\t\t(exclude_from_sim no)\n\t\t(in_bom yes)\n\t\t(on_board yes)\n\t\t(in_pos_files yes)\n\t\t(duplicate_pin_numbers_are_jumpers no)\n'
       + prop('Reference', 'U', -10.16, 8.89, False, '\t\t', 'left') + prop('Value', 'RV-3032-C7', 2.54, 8.89, False, '\t\t', 'left')
       + prop('Footprint', SOIC, 0, -12.7, True, '\t\t') + prop('Datasheet', DS, 0, -15.24, True, '\t\t')
       + prop('Description', 'I2C real-time clock, temperature compensated +-2.5ppm, 160nA, battery switchover, SON-8', 0, -17.78, True, '\t\t')
       + '\t\t(symbol "RV-3032-C7_0_1"\n\t\t\t(rectangle\n\t\t\t\t(start -10.16 7.62)\n\t\t\t\t(end 10.16 -7.62)\n\t\t\t\t(stroke\n\t\t\t\t\t(width 0.254)\n\t\t\t\t\t(type default)\n\t\t\t\t)\n\t\t\t\t(fill\n\t\t\t\t\t(type background)\n\t\t\t\t)\n\t\t\t)\n\t\t)\n'
       + '\t\t(symbol "RV-3032-C7_1_1"\n'
       + ''.join(f'\t\t\t(pin {ty} line\n\t\t\t\t(at {n(x)} {n(y)} {a})\n\t\t\t\t(length 2.54)\n\t\t\t\t(name "{nm}"\n\t\t\t\t\t{eff(chr(9)*5)}\n\t\t\t\t)\n\t\t\t\t(number "{no}"\n\t\t\t\t\t{eff(chr(9)*5)}\n\t\t\t\t)\n\t\t\t)\n' for no, nm, ty, x, y, a in PINS)
       + '\t\t)\n\t\t(embedded_fonts no)\n\t)\n')
lib = open(LIB).read()
if '(symbol "RV-3032-C7"' not in lib:
    i = lib.rstrip().rindex(')')
    open(LIB, 'w').write(lib[:i] + sym + ')\n')
dev = open('/usr/share/kicad/symbols/Device.kicad_sym').read()
bat = block(dev, dev.index('(symbol "Battery_Cell"')).replace('(symbol "Battery_Cell"', '(symbol "Device:Battery_Cell"', 1)
new = '\t\t' + bat.replace('\n', '\n\t') + '\n' + '\n'.join('\t' + l if l else l for l in sym.replace('(symbol "RV-3032-C7"', '(symbol "quesadillon:RV-3032-C7"', 1).rstrip('\n').split('\n')) + '\n'
i = s.index('\n\t(lib_symbols\n') + len('\n\t(lib_symbols\n')
s = s[:i] + new + s[i:]

# ---- schematic items ----
out = []
used = {int(x) for x in re.findall(r'"#PWR0*(\d+)"', s)}
def inst(lib_id, ref, val, x, y, rot, pins, fields=(), rp=None, vp=None, j='left', bom='yes', board='yes', pos='yes', hideref=False):
    rp = rp or (x + 2.54, y - 1.27); vp = vp or (x + 2.54, y + 1.27)
    f = dict(fields); fp = f.pop('Footprint', ''); ds = f.pop('Datasheet', ''); de = f.pop('Description', '')
    t = '\t\t'
    out.append(f'\t(symbol\n{t}(lib_id "{lib_id}")\n{t}(at {n(x)} {n(y)} {rot})\n{t}(unit 1)\n{t}(body_style 1)\n{t}(exclude_from_sim no)\n{t}(in_bom {bom})\n{t}(on_board {board})\n{t}(in_pos_files {pos})\n{t}(dnp no)\n{t}(uuid "{U()}")\n'
               + prop('Reference', ref, *rp, hideref, t, j, rot % 180) + prop('Value', val, *vp, False, t, j, rot % 180) + prop('Footprint', fp, x, y, True, t)
               + prop('Datasheet', ds, x, y, True, t) + prop('Description', de, x, y, True, t) + ''.join(prop(k, v, x, y, True, t) for k, v in f.items())
               + ''.join(f'{t}(pin "{p}"\n{t}\t(uuid "{U()}")\n{t})\n' for p in pins)
               + f'{t}(instances\n{t}\t(project "hp5x21_interface_v2"\n{t}\t\t(path "/{ROOT}"\n{t}\t\t\t(reference "{ref}")\n{t}\t\t\t(unit 1)\n{t}\t\t)\n{t}\t)\n{t})\n\t)\n')
def pwr(net, x, y):
    k = next(i for i in range(1, 999) if i not in used); used.add(k)
    vy = y - 3.81 if net[0] == '+' else y + 3.81
    inst(f'power:{net}', f'#PWR{k:02d}', net, x, y, 0, ['1'], rp=(x, vy), vp=(x, vy), j='', bom='no', board='no', pos='no', hideref=True)
def wire(*p):
    for (a, b), (c, d) in zip(p, p[1:]):
        out.append(f'\t(wire\n\t\t(pts\n\t\t\t(xy {n(a)} {n(b)}) (xy {n(c)} {n(d)})\n\t\t)\n\t\t(stroke\n\t\t\t(width 0)\n\t\t\t(type default)\n\t\t)\n\t\t(uuid "{U()}")\n\t)\n')
def junction(x, y):
    out.append(f'\t(junction\n\t\t(at {n(x)} {n(y)})\n\t\t(diameter 0)\n\t\t(color 0 0 0 0)\n\t\t(uuid "{U()}")\n\t)\n')
def label(t, x, y, a):
    out.append(f'\t(label "{t}"\n\t\t(at {n(x)} {n(y)} {a})\n\t\t{eff(chr(9)*2, "right bottom" if a == 180 else "left bottom")}\n\t\t(uuid "{U()}")\n\t)\n')
def text(t, x, y, size, bold=False):
    b = '\n\t\t\t\t(bold yes)' if bold else ''
    out.append(f'\t(text "{t}"\n\t\t(exclude_from_sim no)\n\t\t(at {n(x)} {n(y)} 0)\n\t\t(effects\n\t\t\t(font\n\t\t\t\t(size {size} {size}){b}\n\t\t\t)\n\t\t\t(justify left bottom)\n\t\t)\n\t\t(uuid "{U()}")\n\t)\n')
part = lambda c, m, f: {'LCSC': c, 'MPN': m, 'Manufacturer': f}
R = lambda ref, v, x, y, rot, d, p, **k: inst('Device:R_Small', ref, v, x, y, rot, '12', {'Footprint': 'Resistor_SMD:R_0402_1005Metric', 'Description': d, **p}, **k)
C = lambda ref, x, y, d: inst('Device:C_Small', ref, '100nF', x, y, 0, '12', {'Footprint': 'Capacitor_SMD:C_0402_1005Metric', 'Description': d, **part('C1525', 'CL05B104KO5NNNC', 'Samsung Electro-Mechanics')})

X, Y = 304.8, 154.94                          # U6 centre
text('RTC: keeps time without power or Wi-Fi', 271.78, 123.19, 2, True)
inst('quesadillon:RV-3032-C7', 'U6', 'RV-3032-C7', X, Y, 0, '12345678',
     {'Footprint': SOIC, 'Datasheet': DS, 'Description': 'I2C RTC, +-2.5ppm temperature compensated, 160nA on battery',
      **part('C5366550', 'RV-3032-C7-32.768KHZ-2.5PPM-TA-QA', 'Micro Crystal')}, rp=(X - 10.16, Y - 8.89), vp=(X + 1.27, Y - 8.89))
wire((X, Y - 10.16), (X, 134.62), (X, 132.08)); wire((X, 134.62), (312.42, 134.62)); junction(X, 134.62); pwr('+3V3', X, 132.08)
C('C58', 312.42, 137.16, 'U6 VDD decoupling, at pin 6'); pwr('GND', 312.42, 139.7)
pwr('GND', X, Y + 10.16)
P5K1 = part('C25905', '0402WGF5101TCE', 'UNI-ROYAL')
for ref, x, y, net in (('R35', 289.56, Y - 2.54, 'RTC_SDA'), ('R36', 279.4, Y, 'RTC_SCL')):
    R(ref, '5.1k', x, 142.24, 0, f'{net} pull-up', P5K1); pwr('+3V3', x, 139.7)
    wire((x, 144.78), (x, y)); junction(x, y)
    wire((X - 12.7, y), (x, y), (274.32, y)); label(net, 274.32, y, 180)
wire((X - 12.7, Y + 2.54), (274.32, Y + 2.54)); label('RTC_INT', 274.32, Y + 2.54, 180)
wire((X + 12.7, Y - 2.54), (322.58, Y - 2.54), (327.66, Y - 2.54)); junction(322.58, Y - 2.54)
inst('power:PWR_FLAG', '#FLG%02d' % (1 + max(int(x) for x in re.findall(r'"#FLG0*(\d+)"', s))), 'PWR_FLAG', 322.58, Y - 2.54, 0, ['1'],
     rp=(322.58, Y - 4.45), vp=(322.58, Y - 6.35), j='', bom='no', board='no', pos='no', hideref=True)
C('C59', 322.58, Y, 'U6 VBACKUP decoupling, at pin 1'); pwr('GND', 322.58, Y + 2.54)
R('R37', '1k', 330.2, Y - 2.54, 90, 'Limits battery current if U6 is shorted (manual: 100-1000 ohm)', part('C11702', '0402WGF1001TCE', 'UNI-ROYAL'), rp=(330.2, Y - 6.6), vp=(330.2, Y - 4.45), j='')
wire((332.74, Y - 2.54), (335.28, Y - 2.54))
inst('Device:Battery_Cell', 'BT1', 'CR1220', 335.28, Y + 2.54, 0, '12',
     {'Footprint': 'Battery:BatteryHolder_Keystone_3000_1x12mm', 'Datasheet': 'https://www.keyelco.com/userAssets/file/K75p11.pdf',
      'Description': 'CR1220 holder on the BACK, hand-soldered (Digi-Key 36-3000-ND). Tabs +, centre pad -', 'MPN': '3000', 'Manufacturer': 'Keystone Electronics'},
     rp=(339.09, Y + 1.27), vp=(339.09, Y + 3.81), pos='no')
pwr('GND', 335.28, Y + 5.08)
wire((X + 12.7, Y + 2.54), (317.5, Y + 3.81)); pwr('GND', 317.5, Y + 3.81)
out.append(f'\t(no_connect\n\t\t(at {n(X + 12.7)} {n(Y)})\n\t\t(uuid "{U()}")\n\t)\n')
text('Firmware: write EEPROM C0h = 0x60 once: battery switchover on (LSM), CLKOUT off,', 271.78, 175.26, 1.27)
text('trickle charger OFF (CR1220 is not rechargeable: never enable TCM).', 271.78, 177.8, 1.27)

# ---- U1 GPIO32/33/34: no-connect -> net label, in the style of WL_CLK on GPIO31 ----
lx, ly = map(float, re.search(r'\(label "WL_CLK"\n\t\t\(at (25[\d.]+) ([\d.]+) 0\)', s).groups())
for i, net in enumerate(('RTC_SDA', 'RTC_SCL', 'RTC_INT'), 1):
    y = ly + 2.54 * i
    m = re.search(r'\t\(no_connect\n\t\t\(at 254 %s\)\n\t\t\(uuid "[^"]+"\)\n\t\)\n' % re.escape(n(y)), s); assert m, y
    s = s[:m.start()] + s[m.end():]
    if lx != 254: wire((254, y), (lx, y))
    label(net, lx, y, 0)
s = s.replace('(rev "2.0")', '(rev "2.1")', 1)
i = s.index('\n\t(sheet_instances'); s = s[:i + 1] + ''.join(out) + s[i + 1:]
open(P, 'w').write(s)
