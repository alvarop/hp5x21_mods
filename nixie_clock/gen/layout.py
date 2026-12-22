#!/usr/bin/env python3
"""Layout data for the nixie clock: where every part goes, and which driver serves which cathode.
Run it to write swap.json (read by gen_sch.py); imported by place.py and the route/ scripts.

Board coordinates in mm: x to the right, y towards the FRONT (tubes), origin at the back-left corner, seen from the top.
The tubes hang below, pin 6 (anode, viewing side) towards the front, so V1..V4 read left to right from the front."""
import json, os

OX, OY = 50.0, 50.0            # board origin on the sheet
W, H = 100.0, 64.0
TUBE_Y = 54.5                  # glass front 1.9 mm behind the front edge
TUBE_X = {1: 20.0, 2: 38.0, 3: 62.0, 4: 80.0}      # 18 mm pitch in a pair, 24 mm between the pairs (default, not confirmed)
ROW1_Y, ROW2_Y = 44.33, 39.08  # transistor rows: row 1 (front, collectors on F.Cu), row 2 (back, collectors via B.Cu)
RN_Y, SR_Y = 34.3, 26.45
DIGIT = {11: 0, 10: 1, 9: 2, 8: 3, 7: 4, 5: 5, 4: 6, 3: 7, 2: 8, 1: 9}     # tube pin -> digit (Tn_Kd)

# tube pins, left to right as they fan out (top view). V1/V3 have room on the left, V2/V4 on the right.
ROW1 = {1: (10, 11, 1, 2, 3), 2: (9, 10, 11, 1, 2)}
ROW2 = {1: (7, 8, 9, 4, 5), 2: (7, 8, 3, 4, 5)}
X1 = {1: 13.25, 2: 30.75, 3: 55.25, 4: 72.75}      # first row 1 transistor of each tube, 3.5 mm pitch
X2 = {1: 11.5, 2: 32.5, 3: 53.5, 4: 74.5}

Q = {}                         # ref -> (x, y, row, tube, pin)
for t in range(1, 5):
    k = 1 if t in (1, 3) else 2
    for i, p in enumerate(ROW1[k]):
        Q[f'Q{10 * (t - 1) + DIGIT[p] + 1}'] = (X1[t] + 3.5 * i, ROW1_Y, 1, t, p)
    for i, p in enumerate(ROW2[k]):
        Q[f'Q{10 * (t - 1) + DIGIT[p] + 1}'] = (X2[t] + 3.5 * i, ROW2_Y, 2, t, p)

# base lines as they arrive at the resistor packs: row 2 at its base pad, row 1 up through the gap between two row 2 parts
lines = sorted((x if row == 1 else x - 0.95, q) for q, (x, y, row, t, p) in Q.items())
SWAP = {'gpio': {'0': 'LED', '1': 'HV_EN', '3': 'SR_SER', '4': '~{OE}', '5': 'SR_RCLK', '6': 'SR_SCLK',
                 '20': 'RTC_SDA', '21': 'RTC_SCL', '22': 'RTC_INT',
                 '23': 'WL_ON', '24': 'WL_DATA', '25': 'WL_CS', '29': 'WL_CLK'},
        'rn': {}, 'sr': {}}
RN = {}
SR_X = [27.65 + 13.275 * i for i in range(5)]
for i, (x, q) in enumerate(lines):
    n = int(q[1:]) - 1
    pack, el = i // 4, 4 - i % 4                   # pack turned 270 deg: elements 4 3 2 1 from left to right
    SWAP['rn'][q] = [f'RN{pack + 1}', el]
    SWAP['sr'][f'T{n // 10 + 1}_D{n % 10}'] = [f'U{11 + i // 8}', ('15', '1', '2', '3', '4', '5', '6', '7')[i % 8]]
    RN.setdefault(pack, []).append(x)
RN = {f'RN{p + 1}': (round((min(v) + max(v)) / 2, 2), RN_Y) for p, v in RN.items()}

E_, N_, W_, S_ = 0, 90, 180, 270                   # direction from pad 1 to pad 2 for two-pin parts
UX, UY = 48.0, 10.9                                # U1
P = {}
def put(ref, x, y, a=0): P[ref] = (x, y, a)
def core(ref, dx, dy, a=0): P[ref] = (round(UX + dx, 3), round(UY + dy, 3), a)

for q, (x, y, *_r) in Q.items(): put(q, x, y, 270) # collector to the front, base left, emitter right
for r, (x, y) in RN.items(): put(r, x, y, 270)
for i, x in enumerate(SR_X):
    put(f'U{11 + i}', x, SR_Y, 90)                 # outputs to the front
    put(f'C{50 + i}', x - 5.85, SR_Y - 2.955, N_)  # pad 1 level with pin 16
for t, x in TUBE_X.items(): put(f'V{t}', x, TUBE_Y, 180)
put('H1', 4, 4); put('H2', W - 4, 4); put('H3', 4, H - 4); put('H4', W - 4, H - 4)

# anode resistors: pad 1 (+170V) at the back
put('R41', 8.6, 50.4, S_); put('R42', 47.6, 50.4, S_); put('R43', 52.4, 50.4, S_); put('R44', 91.4, 50.4, S_)

# 170 V module, its load switch and bleeder
put('U7', 18.35, 24.2, 180)
put('C35', 18.5, 29.0, S_); put('C36', 16.55, 28.4, S_); put('U3', 13.9, 29.2, 0); put('C32', 16.55, 30.75, E_); put('R12', 10.9, 30.4, S_)
put('R45', 4.0, 32.0, S_); put('R46', 4.0, 37.6, S_)

# USB-C, protection, 3.3 V regulator
put('J1', 33.0, 3.675, 180)
put('U4', 33.0, 11.9, 90); put('R10', 36.6, 10.3, S_); put('R11', 30.0, 10.9, S_)
put('D1', 27.6, 15.2, S_); put('F1', 24.9, 9.8, W_); put('C30', 23.5, 12.8, S_)
put('U2', 14.0, 4.3, 180); put('C1', 20.9, 2.8, S_); put('C5', 21.6, 6.2, E_)
put('R33', 40.3, 1.3, W_); put('D3', 43.0, 1.3, W_); put('R32', 45.9, 1.3, W_); put('D2', 48.6, 1.3, W_)

# RP2354A core, from Raspberry Pi's RP2350A minimal design (regulator corner unchanged)
P['U1'] = (UX, UY, 0)
core('C6', 2.0, -4.61); core('C7', 2.0, -5.55); core('L1', 2.0, -7.2); core('C9', 4.2, -5.05, S_); core('R3', 4.2, -6.9, S_)
core('C12', -0.36, -4.95, N_); core('R7', -0.98, -7.2, S_); core('R8', 0.02, -7.2, S_); core('R6', -2.8, -5.1, N_)
core('C13', -5.36, -3.0, W_); core('C8', -5.36, -0.8, W_); core('C15', -5.36, 1.2, W_)
core('C17', 5.36, -2.7, E_); core('C11', 5.36, -0.75, E_); core('C14', 5.36, 0.3, E_); core('C16', 3.9, 4.5, E_)
core('C18', -1.84, 5.0, S_); core('C10', 0.2, 5.26, S_); core('R2', -0.8, 5.3, S_)
core('X1', -1.0, 8.6, 270); core('C3', -3.45, 7.5, W_); core('C4', 1.6, 7.6, S_)
put('J3', 60.6, 18.6, 0); put('R17', 42.0, 14.6, S_)

# radio at the back edge, buttons in front of it
put('U5', 73.75, 8.4, 0); put('C41', 83.4, 13.35, E_); put('C40', 84.0, 15.0, E_); put('C42', 82.6, 18.0, E_)
put('R30', 63.6, 13.35, W_); put('R31', 63.6, 14.8, E_)
put('SW2', 69.5, 19.6, 0); put('R4', 73.9, 20.67, E_); put('SW1', 78.6, 19.6, 0)

# clock chip and coin cell (cell slides in from the right edge)
put('U6', 90.4, 11.6, 0); put('C58', 93.2, 11.6, E_); put('C59', 87.8, 9.6, W_); put('R37', 90.6, 8.6, E_)
put('R35', 86.6, 11.15, W_); put('R36', 90.9, 14.4, E_)
put('BT1', 94.0, 24.5, 90)

FID = [(97.3, 10.0), (10.0, 61.4)]                  # top side only: nothing is machine-placed on the bottom

if __name__ == '__main__':
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(SWAP, open(here + '/swap.json', 'w'), indent=1)
    print(len(Q), 'transistors,', len(RN), 'packs', RN)
