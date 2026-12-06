#!/usr/bin/env python3
import sys
import os
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, 'schfw.py')).read())
A = json.load(open(os.path.join(HERE, 'assign.json')))

R0402 = 'Resistor_SMD:R_0402_1005Metric'
C0402 = 'Capacitor_SMD:C_0402_1005Metric'
C0805 = 'Capacitor_SMD:C_0805_2012Metric'


def lcsc(c, mpn, mfr):
    return {'LCSC': c, 'MPN': mpn, 'Manufacturer': mfr}


def R(ref, val, x, y, n1, n2, desc, part, rot=0, fp=R0402, **kw):
    place('Device:R_Small', ref, val, x, y, rot, nets={'1': n1, '2': n2}, fields={'Footprint': fp, 'Description': desc, **part}, **kw)


def C(ref, val, x, y, n1, n2, desc, part, rot=0, fp=C0402, **kw):
    place('Device:C_Small', ref, val, x, y, rot, nets={'1': n1, '2': n2}, fields={'Footprint': fp, 'Description': desc, **part}, **kw)


P100N = lcsc('C1525', 'CL05B104KO5NNNC', 'Samsung Electro-Mechanics')
P4U7 = lcsc('C23733', 'CL05A475MP5NRNC', 'Samsung Electro-Mechanics')
P10U = lcsc('C15850', 'CL21A106KAYNNNE', 'Samsung Electro-Mechanics')
P15P = lcsc('C1548', '0402CG150J500NT', 'FH')
P2N2 = lcsc('C84703', 'CL05B222KB5NNNC', 'Samsung Electro-Mechanics')
P27R = lcsc('C25100', '0402WGF270JTCE', 'UNI-ROYAL')
P33R = lcsc('C25105', '0402WGF330JTCE', 'UNI-ROYAL')
P470R = lcsc('C25117', '0402WGF4700TCE', 'UNI-ROYAL')
P1K = lcsc('C11702', '0402WGF1001TCE', 'UNI-ROYAL')
P5K1 = lcsc('C25905', '0402WGF5101TCE', 'UNI-ROYAL')
P10K = lcsc('C25744', '0402WGF1002TCE', 'UNI-ROYAL')
P100K = lcsc('C25741', '0402WGF1003TCE', 'UNI-ROYAL')

# =============================================================================================
# USB-C input, protection, 3.3V LDO, switched A4 supply                       (top left)
# =============================================================================================
text('USB-C (power + USB 2.0 FS)', 25.4, 33.02, 2, True)
place('easyeda:TYPE-C16PLTH6.8', 'J1', 'USB-C vertical', 45.72, 60.96, 0, refpos=(27.94, 40.64), valpos=(27.94, 43.18), just=None,
      nets={'A4': 'VBUS', 'A9': 'VBUS', 'B4': 'VBUS', 'B9': 'VBUS', 'A5': 'CC1', 'B5': 'CC2',
            'A6': 'USB_D+', 'B6': 'USB_D+', 'A7': 'USB_D-', 'B7': 'USB_D-', 'A8': None, 'B8': None,
            'A1': 'GND', 'A12': ('GND', 10.16), 'B1': ('GND', 10.16), 'B12': 'GND', '1': 'GND', '2': 'GND', '3': 'GND', '4': 'GND'},
      fields={'Footprint': 'easyeda:USB-C-SMD_TYPE-C-16P-LTH6.8',
              'Datasheet': 'https://wmsc.lcsc.com/wmsc/upload/file/pdf/v2/lcsc/2209291730_SHOU-HAN-TYPE-C-16P-LTH6-8_C5187468.pdf',
              'Description': 'USB-C receptacle, vertical, 6.8mm tall, USB 2.0. Points away from the A4 card', **lcsc('C5187468', 'TYPE-C 16P LTH6.8', 'SHOU HAN')})
R('R10', '5.1k', 68.58, 81.28, 'CC1', 'GND', 'CC1 Rd: USB-C sink', P5K1)
R('R11', '5.1k', 81.28, 81.28, 'CC2', 'GND', 'CC2 Rd', P5K1)
place('Power_Protection:USBLC6-2SC6', 'U4', 'USBLC6-2SC6', 91.44, 50.8, 0, refpos=(95.25, 41.91), valpos=(95.25, 44.45), just='left',
      nets={'1': 'USB_D+', '6': 'USB_D+', '3': 'USB_D-', '4': 'USB_D-', '5': 'VBUS', '2': 'GND'},
      fields={'Footprint': 'Package_TO_SOT_SMD:SOT-23-6', 'Description': 'USB data line ESD', **lcsc('C7519', 'USBLC6-2SC6', 'STMicroelectronics')})
place('Device:D_Zener_Small', 'D1', 'SMAJ5.0A', 96.52, 73.66, 270, nets={'1': 'VBUS', '2': 'GND'}, refpos=(99.06, 72.39), valpos=(99.06, 74.93),
      fields={'Footprint': 'Diode_SMD:D_SMA', 'Description': '5V TVS on VBUS', **lcsc('C2925443', 'SMAJ5.0A', 'Liown')})
place('Device:Fuse_Small', 'F1', '3A', 106.68, 60.96, 0, refpos=(106.68, 58.42), valpos=(106.68, 64.77), just=None, nets={'1': 'VBUS', '2': '~'},
      fields={'Footprint': 'Fuse:Fuse_1206_3216Metric', 'Description': '3A fuse on USB VBUS',
              **lcsc('C182445', '12H1300C', 'Shenzhen lanson Elec')})
P4U7_25 = lcsc('C1779', 'CL21A475KAQNNNE', 'Samsung Electro-Mechanics')
C('C30', '4.7uF', 111.76, 73.66, '~', 'GND', '+5V bulk. USB-C sink: C30 + C1 must stay <=10uF (cSnkBulk); 3V3 side charges through the LDO', P4U7_25, fp=C0805)
place('Regulator_Linear:AMS1117-3.3', 'U2', 'AP2114H-3.3TRG1', 147.32, 63.5, 0, refpos=(147.32, 55.88), valpos=(147.32, 58.42), just=None,
      nets={'3': '~', '2': '~', '1': 'GND'},
      fields={'Footprint': 'Package_TO_SOT_SMD:SOT-223-3_TabPin2', 'Datasheet': 'https://www.diodes.com/assets/Datasheets/AP2114.pdf',
              'Description': '3.3V 1A LDO, ~150mV dropout at 300mA (H variant: 1 GND, 2/tab VOUT, 3 VIN; NOT the HA variant). Load: RP2354B + RM2 (271mA TX peak)',
              **lcsc('C150716', 'AP2114H-3.3TRG1', 'Diodes Incorporated')})
C('C1', '4.7uF', 127.0, 68.58, '~', 'GND', 'LDO input (counts toward the 10uF VBUS limit)', P4U7_25, fp=C0805)
# diode-OR into the LDO only: USB +5V or the A4J1 5V (counter), neither can back-feed the other
PSCH = lcsc('C8598', 'B5819W SL', 'Changjiang Electronics Tech (CJ)')
place('Device:D_Schottky_Small', 'D5', 'B5819W', 132.08, 53.34, 180, nets={'2': ('+5V', 5.08), '1': '~'}, refpos=(130.81, 50.8), valpos=(130.81, 55.88), just='right',
      fields={'Footprint': 'Diode_SMD:D_SOD-123', 'Description': 'LDO OR-ing: USB 5V', **PSCH})
place('Device:D_Schottky_Small', 'D6', 'B5819W', 132.08, 43.18, 180, nets={'2': ('+5V_A4', 5.08), '1': '~'}, refpos=(130.81, 40.64), valpos=(130.81, 45.72), just='right',
      fields={'Footprint': 'Diode_SMD:D_SOD-123', 'Description': 'LDO OR-ing: 5V from A4J1 (counter mode, or our own A4 rail)', **PSCH})
C('C5', '10uF', 160.02, 68.58, '~', 'GND', 'LDO output', P10U, fp=C0805)
# VIN node: D5/D6 cathodes and C1 wired to U2 pin 3, +5V_LDO named at the left end
route(('D6', '1'), ('D5', '1'), (134.62, 63.5)); junction(*PIN[('D5', '1')])
route(('U2', '3'), (134.62, 63.5), (127.0, 63.5), (121.92, 63.5)); junction(134.62, 63.5); junction(127.0, 63.5)
route((127.0, 63.5), ('C1', '1')); label('+5V_LDO', 121.92, 63.5, 180)
route(('F1', '2'), (111.76, 60.96), ('C30', '1')); power_sym('+5V', 111.76, 60.96); junction(111.76, 60.96)
# VOUT node: C5 wired to U2 pin 2 (C19, the RPi minimal design's second 10uF here, sits at the RM2 instead)
route(('U2', '2'), (160.02, 63.5), (170.18, 63.5)); junction(160.02, 63.5)
route((160.02, 63.5), ('C5', '1')); power_sym('+3V3', 170.18, 63.5)

text('A4 supply: firmware-switched, ~4ms soft start', 25.4, 96.52, 2, True)
place('easyeda:TPS22965DSGR', 'U3', 'TPS22965DSGR', 60.96, 119.38, 0, refpos=(60.96, 106.68), valpos=(60.96, 109.22), just=None,
      nets={'1': ('+5V', 12.7), '2': '~', '4': '~', '3': '~', '6': '~', '5': 'GND', '9': 'GND', '7': '~', '8': '~'},
      fields={'Footprint': 'easyeda:UDFN-8_L2.0-W2.0-P0.50-TL-EP', 'Datasheet': 'https://www.ti.com/lit/ds/symlink/tps22965.pdf',
              'Description': '6A 16mOhm load switch with QOD: A4 card + HV boost power.',
              **lcsc('C122837', 'TPS22965DSGR', 'Texas Instruments')})
link(('U3', '1'), ('U3', '2')); link(('U3', '8'), ('U3', '7'))
route(('U3', '4'), (45.72, 124.46), (45.72, 129.54), (43.18, 129.54)); power_sym('+5V', 43.18, 129.54)   # VBIAS
route(('U3', '3'), (33.02, 121.92), (27.94, 121.92)); junction(33.02, 121.92); label('A4_EN', 27.94, 121.92, 180)
route(('U3', '6'), (81.28, 121.92), (81.28, 124.46))
route(('U3', '7'), (91.44, 119.38)); label('+5V_SW', 80.01, 119.38, 0)
C('C32', '2.2nF', 81.28, 127.0, '~', 'GND', 'TPS22965 CT: tR ~4ms at 5V (datasheet table 1)', P2N2)
R('R12', '100k', 33.02, 127.0, '~', 'GND', 'Keeps the A4 off until firmware enables it', P100K)
route((33.02, 121.92), ('R12', '1'))
place('Jumper:SolderJumper_2_Bridged', 'JP1', 'DISPLAY/COUNTER', 96.52, 119.38, 0, nets={'1': '~', '2': '~'},
      refpos=(96.52, 113.03), valpos=(96.52, 115.57), just=None,
      fields={'Footprint': 'Jumper:SolderJumper-2_P1.3mm_Bridged2Bar_RoundedPad1.0x1.5mm',
              'Description': 'Bridged = display mode (board powers the A4 via U3). CUT for use inside a counter (counter supplies 5V on A4J1).'},
      in_bom=False)
C('C35', '10uF', 106.68, 127.0, '~', 'GND', '+5V_A4 local bulk', P10U, fp=C0805)
route(('JP1', '2'), (106.68, 119.38), ('C35', '1')); junction(106.68, 119.38)
route((106.68, 119.38), (114.3, 119.38)); label('+5V_A4', 114.3, 119.38, 180)   # user's placement
place('Connector_Generic:Conn_01x02', 'J4', 'BACKUP 5V', 60.96, 142.24, 0, refpos=(60.96, 137.16), valpos=(60.96, 139.7), just=None,
      nets={'1': '+5V_A4', '2': 'GND'},
      fields={'Footprint': 'Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical',
              'Description': 'Unpopulated. Backup wire to the power board if the A4 card traces cannot carry the boost current'}, in_bom=False)
def pair(top, bot, net, x, cap=None):
    # wire top.2 -> bot pin straight down, one label on the wire; a filter cap is wired to the midpoint
    (x1, y1), (x2, y2) = PIN[(top, '2')], PIN[bot]
    ym = round((y1 + y2) / 2, 2)
    if cap is None:
        link((top, '2'), bot)
        label(net, x1, ym, 180)
        return
    route((top, '2'), (x1, ym), bot); junction(x1, ym)
    route((x1, ym), (PIN[(cap, '1')][0], ym), (cap, '1'))
    label(net, x1, ym, 0)

R('R13', '10k', 116.84, 116.84, '+5V', '~', 'USB 5V sense divider (ADC2), next to the +5V source', P10K)
R('R14', '10k', 116.84, 129.54, '~', 'GND', '', P10K)
C('C56', '100nF', 127.0, 129.54, '~', 'GND', 'ADC2 filter: place at the U1 pin', P100N)
pair('R13', ('R14', '1'), 'VBUS_SNS', 116.84, 'C56')
R('R15', '10k', 139.7, 116.84, '+5V_A4', '~', 'A4 5V sense divider (ADC3), next to the A4 rail', P10K)
R('R16', '10k', 139.7, 129.54, '~', 'GND', '', P10K)
C('C57', '100nF', 149.86, 129.54, '~', 'GND', 'ADC3 filter: place at the U1 pin', P100N)
pair('R15', ('R16', '1'), 'A4_SNS', 139.7, 'C57')
P2K2 = lcsc('C25879', '0402WGF2201TCE', 'UNI-ROYAL')
R('R33', '2.2k', 162.56, 116.84, '+5V', '~', 'USB 5V present LED (~1mA)', P2K2)
place('Device:LED_Small', 'D3', 'Green', 162.56, 127.0, 90, nets={'2': '~', '1': 'GND'}, refpos=(166.37, 125.73), valpos=(166.37, 128.27),
      fields={'Footprint': 'LED_SMD:LED_0603_1608Metric', 'Description': '5V (USB) present', **lcsc('C12624', 'KT-0603G', 'Hubei KENTO')})
pair('R33', ('D3', '2'), 'LED5V_A', 162.56)
R('R34', '2.2k', 175.26, 116.84, '+5V_A4', '~', 'A4J1 5V present LED (ours or the counter), ~1mA', P2K2)
place('Device:LED_Small', 'D4', 'Red', 175.26, 127.0, 90, nets={'2': '~', '1': 'GND'}, refpos=(179.07, 125.73), valpos=(179.07, 128.27),
      fields={'Footprint': 'LED_SMD:LED_0603_1608Metric', 'Description': '5V on A4J1 (A4 card powered)', **lcsc('C2286', 'KT-0603R', 'Hubei KENTO')})
pair('R34', ('D4', '2'), 'LEDA4_A', 175.26)

# =============================================================================================
# RP2354B core -- copied from Raspberry Pi RP2350B Minimal design (RP-010329-CA-1)    (centre)
# =============================================================================================
MX, MY = 228.6, 152.4
text('RP2354B (2MB flash in package). Core copied from RPi RP2350B Minimal design', 180.34, 73.66, 2, True)
GP = {4: 1, 5: 2, 6: 3, 7: 4, 8: 6, 9: 7, 10: 8, 11: 9, 12: 11, 13: 12, 14: 13, 15: 14, 16: 16, 17: 17, 18: 18, 19: 19,
      20: 20, 21: 21, 22: 22, 23: 23, 24: 25, 25: 26, 26: 27, 27: 28, 28: 36, 29: 37, 30: 38, 31: 39, 32: 40,
      33: 42, 34: 43, 35: 44, 36: 45, 37: 46, 38: 47, 39: 48, 40: 49, 41: 52, 42: 53, 43: 54, 44: 55, 45: 56, 46: 57, 47: 58,
      0: 77, 1: 78, 2: 79, 3: 80}
un = {}
gpio_net = {g: None for g in GP}
for ch, g in A['ch2gpio'].items():
    pass
sig_of_ch = {tuple(v): k for k, v in A['sig2ch'].items()}           # (IC, k) -> 'IO1_D'
for ch, g in A['ch2gpio'].items():
    ic, k = ch.split(':')
    gpio_net[g] = sig_of_ch[(ic, int(k))] + '_3V'
gpio_net[A['oe_gpio']] = '~{OE}'
gpio_net[2] = 'A4_EN'
# GPIO order follows the copper: IC1 <- GPIO4-11 and IC2 <- GPIO12-19 (top row), IC3 <- GPIO20-27 (top-left corner
# + upper left column), all in pin order so each bus runs without crossings. The radio sits below them on the
# left column (GPIO28-31, ordered to match the RM2 pads); firmware sets the CYW43 pins (not the Pico W defaults).
gpio_net[28] = 'WL_ON'
gpio_net[29] = 'WL_CS'
gpio_net[30] = 'WL_DATA'
gpio_net[31] = 'WL_CLK'
gpio_net[1] = 'LED'        # right column, next to ~OE / A4_EN: the LED is top right
gpio_net[42] = 'VBUS_SNS'
gpio_net[43] = 'A4_SNS'
u1 = {str(GP[g]): n for g, n in gpio_net.items()}
for p in ('5', '15', '24', '29', '41', '50', '60', '76', '59', '64', '68', '69'):
    u1[p] = '+3V3'                    # IOVDD x8, ADC_AVDD, VREG_VIN, USB_OTP_VDD, QSPI_IOVDD
for p in ('10', '32', '51', '65'):
    u1[p] = '+1V1'                    # DVDD x3, VREG_FB
u1.update({'59': '~', '5': '~', '64': ('+3V3', 12.7), '65': '~'})
u1.update({'61': 'VREG_AVDD', '62': 'GND', '63': 'VREG_LX', '81': '~', '66': 'USB_DM', '67': 'USB_DP',
           '30': 'XIN', '31': 'XOUT', '33': 'SWCLK', '34': 'SWDIO', '35': 'RUN', '75': 'QSPI_SS',
           '70': None, '71': None, '72': None, '73': None, '74': None})
place('MCU_RaspberryPi:RP2354B', 'U1', 'RP2354B', MX, MY, 0, nets=u1, refpos=(MX + 17.78, MY - 60.96), valpos=(MX + 17.78, MY - 58.42),
      fields={'Footprint': 'alvarop:RPi_RP2350B_QFN-80_Vias', 'Datasheet': 'https://datasheets.raspberrypi.com/rp2350/rp2350-datasheet.pdf',
              'Description': 'RP2354B: RP2350B + 2MB stacked flash, QFN-80. Footprint and core layout from RPi RP2350B Minimal (RP-010329)',
              **lcsc('C39843328', 'RP2354B', 'Raspberry Pi')})
link(('U1', '68'), ('U1', '59')); link(('U1', '69'), ('U1', '5')); link(('U1', '62'), ('U1', '81')); link(('U1', '65'), ('U1', '10'))

# regulator: L1 polarity matters -- pad 1 (dot) = +1V1, pad 2 = VREG_LX, placed exactly as RPi reference
cx, cy = 129.54, 190.5
text('Core regulator: copy RPi layout EXACTLY.', 93.98, 170.18, 1.27, True)
text('L1 dot (pad 1) on the +1V1 side.', 93.98, 172.72, 1.27, True)
place('Device:L_Small', 'L1', '3.3uH', cx, cy, 0, nets={'2': 'VREG_LX', '1': '+1V1'},
      fields={'Footprint': 'alvarop:Abracon_AOTA-B201610S3R3_RPi', 'Datasheet': 'https://abracon.com/Magnetics/power/AOTA-B201610S.pdf',
              'Description': '3.3uH polarity-marked inductor (RPi-specified). Dot/pad 1 -> +1V1, pad 2 -> VREG_LX. Orientation as RPi layout.',
              **lcsc('C42411119', 'AOTA-B201610S3R3-101-T', 'Abracon')})
C('C7', '4.7uF', cx + 10.16, cy, '+1V1', 'GND', 'VREG output', P4U7, fp='alvarop:RPi_C_0402_Wide')
C('C6', '4.7uF', cx + 20.32, cy, '+3V3', 'GND', 'VREG_VIN input', P4U7, fp='alvarop:RPi_C_0402_Wide')
R('R3', '33', cx - 20.32, cy - 5.08, '+3V3', '~', 'VREG_AVDD RC filter', P33R, rot=90, refpos=(cx - 20.32, cy - 8.89), valpos=(cx - 20.32, cy - 1.27), just=None)
C('C9', '4.7uF', cx - 10.16, cy, '~', 'GND', 'VREG_AVDD RC filter', P4U7)
route(('R3', '2'), (cx - 10.16, cy - 5.08), ('C9', '1')); label('VREG_AVDD', cx - 15.24, cy - 5.08, 0)
for i, ref in enumerate(['C8', 'C10', 'C11']):
    C(ref, '100nF', cx + 30.48 + 10.16 * i, cy, '+1V1', 'GND', 'DVDD decoupling', P100N)
for i, ref in enumerate(['C12', 'C13', 'C14', 'C15', 'C16', 'C17', 'C18', 'C20', 'C21']):
    C(ref, '100nF', 160.02 + 10.16 * i, 228.6, '+3V3', 'GND', 'IOVDD / ADC_AVDD / QSPI_IOVDD decoupling', P100N)
# crystal
place('Device:Crystal_GND24', 'X1', '12MHz ABM8-272-T3', 259.08, 241.3, 0, nets={'1': '~', '3': '~', '2': 'GND', '4': 'GND'},
      refpos=(264.16, 228.6), valpos=(264.16, 231.14), just=None,
      fields={'Footprint': 'alvarop:RPi_Crystal_3225_ABM8', 'Datasheet': 'https://abracon.com/Resonators/ABM8-272-T3.pdf',
              'Description': '12MHz crystal recommended by Raspberry Pi (10pF, 50R ESR)', **lcsc('C20625731', 'ABM8-272-T3', 'Abracon')})
C('C3', '15pF', 246.38, 251.46, '~', 'GND', 'Crystal load', P15P)
C('C4', '15pF', 271.78, 251.46, '~', 'GND', 'Crystal load', P15P)
R('R2', '1k', 274.32, 241.3, 'XOUT', '~', 'Crystal drive limit (RPi value for 3.3V IOVDD)', P1K, rot=270,
  refpos=(274.32, 237.49), valpos=(274.32, 245.11), just=None)
link(('X1', '3'), ('R2', '2'))
route(('R2', '2'), ('C4', '1')); junction(*PIN[('R2', '2')])
route(('X1', '1'), (246.38, 241.3), (241.3, 241.3)); junction(246.38, 241.3); label('XIN', 241.3, 241.3, 180)
route((246.38, 241.3), ('C3', '1'))
# USB series R
R('R7', '27', 106.68, 35.56, 'USB_D+', 'USB_DP', 'USB termination, close to U1', P27R, rot=90)
R('R8', '27', 106.68, 27.94, 'USB_D-', 'USB_DM', 'USB termination, close to U1', P27R, rot=90)
# boot / run / SWD
SW = {'Footprint': 'easyeda:KEY-SMD_4P-L4.2-W3.2-P2.20-LS4.6', **lcsc('C139797', 'SKRPACE010', 'ALPSALPINE')}
place('easyeda:SKRPACE010', 'SW1', 'BOOTSEL', 175.26, 144.78, 0, nets={'1': '~', '2': '~{USB_BOOT}', '3': 'GND', '4': 'GND'},
      refpos=(175.26, 139.7), valpos=(175.26, 152.4), just=None, fields={**SW, 'Description': 'BOOTSEL button'})
x1, y1 = PIN[('SW1', '1')]
R('R6', '1k', x1 - 15.24, y1, 'QSPI_SS', '~', 'BOOTSEL: pulls QSPI_SS low through 1k. Place at the U1 pin', P1K, rot=90,
  refpos=(x1 - 15.24, y1 + 3.81), valpos=(x1 - 15.24, y1 + 6.35), just=None)
link(('R6', '2'), ('SW1', '1')); label('~{USB_BOOT}', x1 - 12.7, y1, 0)
place('easyeda:SKRPACE010', 'SW2', 'RESET', 175.26, 162.56, 0, nets={'1': 'RUN', '2': 'RUN', '3': '~', '4': 'RUN_SW'},
      refpos=(175.26, 157.48), valpos=(175.26, 170.18), just=None, fields={**SW, 'Description': 'RUN (reset) button'})
x3, y3 = PIN[('SW2', '3')]
R('R4', '1k', x3 - 15.24, y3, '~', 'GND', 'RUN button series R (as RPi reference)', P1K, rot=270,
  refpos=(x3 - 15.24, y3 - 3.81), valpos=(x3 - 15.24, y3 + 3.81), just=None)
link(('R4', '1'), ('SW2', '3')); label('RUN_SW', x3 - 12.7, y3, 0)
place('Connector:Conn_ARM_SWD_TagConnect_TC2030-NL', 'J3', 'SWD TC2030-NL', 35.56, 167.64, 0, refpos=(48.26, 154.94), valpos=(48.26, 157.48), just=None,
      nets={'1': '+3V3', '2': 'SWDIO', '3': 'RUN', '4': 'SWCLK', '5': 'GND', '6': None},
      fields={'Footprint': 'Connector:Tag-Connect_TC2030-IDC-NL_2x03_P1.27mm_Vertical', 'Description': 'Tag-Connect TC2030-CTX-NL (no legs) SWD pads: footprint only, nothing assembled'}, in_bom=False)

# =============================================================================================
# Radio Module 2                                                              (bottom left)
# =============================================================================================
text('Radio Module 2 (hand-placed, not JLC)', 25.4, 195.58, 2, True)
text('Radio pins (not the Pico W defaults): GPIO28 WL_ON, 29 CS, 30 DATA, 31 CLK', 25.4, 200.66)
place('quesadillon:RMC20452T', 'U5', 'RMC20452T', 73.66, 238.76, 0, refpos=(73.66, 215.9), valpos=(73.66, 218.44), just=None,
      nets={'1': ('GND', 15.24), '4': ('GND', 15.24), '7': ('GND', 15.24), '11': ('GND', 10.16), '15': ('GND', 7.62), '21': ('GND', 7.62), '2': None, '19': None, '20': None,
            '3': 'WL_CLK', '5': 'WL_DATA', '6': 'WL_DO', '10': 'WL_IRQ', '9': 'WL_CS', '12': 'WL_ON', '13': '~',
            '14': '+3V3', '16': ('+3V3', 7.62), '8': None, '17': None, '18': None},
      fields={'Footprint': 'alvarop:RaspberryPi_RMC20452T', 'Datasheet': 'https://datasheets.raspberrypi.com/rm2/rm2-datasheet.pdf',
              'Description': 'Raspberry Pi Radio Module 2 (CYW43439). Not assembled by JLC: Digi-Key SC1169, reflow by hand. Antenna at board edge, keep-out on all layers',
              **lcsc('C49451547', 'RMC20452T', 'Raspberry Pi')})
link(('U5', '12'), ('U5', '13'))
R('R30', '470', 111.76, 228.6, 'WL_DO', 'WL_DATA', 'gSPI DO -> shared data GPIO (Pico W topology)', P470R)
R('R31', '10k', 121.92, 228.6, 'WL_IRQ', 'WL_DATA', 'gSPI host-wake -> shared data GPIO', P10K)
C('C40', '10uF', 111.76, 254.0, '+3V3', 'GND', 'RM2 VIN bulk', P10U, fp=C0805)
C('C41', '100nF', 121.92, 254.0, '+3V3', 'GND', 'RM2 VIN', P100N)
C('C42', '100nF', 132.08, 254.0, '+3V3', 'GND', 'RM2 VDDIO', P100N)
C('C19', '10uF', 142.24, 254.0, '+3V3', 'GND', 'RM2 VIN bulk, second 10uF (radio TX current steps); next to C40', P10U, fp=C0805)
R('R32', '1k', 30.48, 254.0, 'LED', '~', 'Status LED on GPIO1 (works without the radio module)', P1K)
place('Device:LED_Small', 'D2', 'Red', 30.48, 264.16, 90, nets={'2': '~', '1': 'GND'}, refpos=(34.29, 262.89), valpos=(34.29, 265.43),
      fields={'Footprint': 'LED_SMD:LED_0603_1608Metric', 'Description': 'Status LED', **lcsc('C2286', 'KT-0603R', 'Hubei KENTO')})
pair('R32', ('D2', '2'), 'LED_A', 30.48)

# =============================================================================================
# Level shifters + A4J1                                                         (right)
# =============================================================================================
text('3.3V -> 5V: 74LVC4245A, B (3V) -> A (5V), DIR tied low', 312.42, 33.02, 2, True)
for i, ic in enumerate(['IC1', 'IC2', 'IC3']):
    x, y = 365.76, 45.72 + 73.66 * i
    nets = {'1': '+5V_A4', '2': ('GND', 12.7), '11': ('GND', 12.7), '12': '~', '13': ('GND', 12.7), '22': '~{OE}', '23': '~', '24': ('+3V3', 7.62)}
    for k in range(8):
        s = sig_of_ch[(ic, k)]
        nets[str(3 + k)] = s
        nets[str(21 - k)] = s + '_3V'
    place('samacsys:74LVC4245APW,118', ic, '74LVC4245APW,118', x, y, 0, nets=nets, refpos=(x, y - 6.35), valpos=(x, y - 3.81), just=None,
          fields={'Footprint': 'Package_SO:TSSOP-24_4.4x7.8mm_P0.65mm', 'Datasheet': 'https://assets.nexperia.com/documents/data-sheet/74LVC4245A.pdf',
                  'Description': 'Octal 3.3V->5V translator, B->A (DIR low). VCC(A) from the A4 rail: no card power, no drive', **lcsc('C6091', '74LVC4245APW,118', 'Nexperia')})
    link((ic, '11'), (ic, '12')); link((ic, '23'), (ic, '24'))
    C(f'C{50 + 2 * i}', '100nF', x - 5.08, y + 43.18, '+5V_A4', 'GND', f'{ic} VCC(A) 5V (A4 rail: unpowered card = unpowered shifter)', P100N)
    C(f'C{51 + 2 * i}', '100nF', x + 7.62, y + 43.18, '+3V3', 'GND', f'{ic} VCC(B) 3.3V', P100N)
R('R17', '10k', 299.72, 25.4, '+3V3', '~{OE}', 'Shifter outputs disabled until firmware drives ~OE low', P10K)

J2 = {'1': ('GND', 12.7), 'A': ('GND', 12.7), '3': '+5V_A4', 'C': '+5V_A4'}
for p in ('2', '4', 'B', 'D', 'S', 'T', 'U', 'V'):
    J2[p] = None
for p, s in {'5': 'IO1_D', '6': 'IO1_A', '7': 'IO1_B', '8': 'IO1_C', '9': 'IO4_B', '10': 'IO4_C', '11': 'IO5_A', '12': 'IO5_D',
             '13': 'IO5_B', '14': 'IO5_C', '15': 'IO0_C', '16': 'IO0_B', '17': 'IO0_A', '18': 'IO0_D', 'E': 'IO2_D', 'F': 'IO2_A',
             'H': 'IO2_B', 'J': 'IO2_C', 'K': 'IO4_D', 'L': 'IO4_A', 'M': 'IO3_C', 'N': 'IO3_B', 'P': 'IO3_D', 'R': 'IO3_A'}.items():
    J2[p] = s
place('quesadillon:HP5x21_A4J1', 'J2', '305-036-520-202', 307.34, 220.98, 0, nets=J2, refpos=(307.34, 193.04), valpos=(307.34, 195.58), just=None,
      fields={'Footprint': 'alvarop:305-036-520-202',
              'Datasheet': 'https://files.edac.net/edac/content/series/og/English/EDAC%20305%20315%20355%20Series%20Card%20Edge%20Connectors%20English%20Ordering%20Guide.pdf',
              'Description': 'Mates with the A4 card rear DIGITAL RECORDER edge (A4J1). +5V in on 3+C, GND on 1+A. Hand-soldered.',
              'MPN': '305-036-520-202', 'Manufacturer': 'EDAC'})

# =============================================================================================
# test points, power flags, notes
# =============================================================================================
TPF = 'TestPoint:TestPoint_Pad_D1.0mm'
for i, (ref, net) in enumerate([('TP1', '+5V'), ('TP2', '+5V_A4'), ('TP3', '+3V3'), ('TP5', 'GND')]):
    # value = net name (goes to the board silk); hidden here because the power symbol / label already shows it.
    # Supply TPs point up (circle below): ref under the circle. GND TP points down (circle above): ref beside it.
    x, up = 289.56 + 10.16 * i, net != 'GND'
    rp = (x, 106.68 + 6.35) if up else (x + 2.54, 106.68 - 3.81)
    place('Connector:TestPoint', ref, net, x, 106.68, 180 if up else 0, nets={'1': net}, fields={'Footprint': TPF}, in_bom=False,
          refpos=rp, valpos=rp, just=None if up else 'left', hide_value=True)
flag('VBUS', 180.34, 33.02)
flag('+5V', 190.5, 33.02)
flag('GND', 200.66, 33.02)
flag('+5V_A4', 210.82, 33.02)
flag('+1V1', 220.98, 33.02)
flag('+5V_LDO', 241.3, 33.02)
flag('VREG_AVDD', 231.14, 33.02)

text('HP 5x21 interface v2: drives the six nixie digits of an HP 5x21 A4 display board through its rear A4J1 edge', 25.4, 22.86, 2.5, True)
text('Standalone: USB-C 5V -> F1 -> +5V (board) -> U3 -> +5V_A4 -> A4J1 3/C -> A4 card -> XA4 B -> power board (NCH8200HV).', 45.72, 273.05)
text('In a counter: CUT JP1. The counter supplies 5V on A4J1 3/C; it powers the shifters and (via D6) the LDO. U3 stays off.', 45.72, 276.23)
text('Firmware: ~OE high, digits blank (0xF). If ADC3 (A4 rail) already reads ~5V -> counter, never set A4_EN. Else A4_EN high, wait for ADC3 ~5V. Then ~OE low.', 45.72, 282.58)
text('Standalone needs a USB-C source of >=1.5A for the A4 (default USB 500mA is not enough).', 45.72, 279.4)

# ---- assemble -------------------------------------------------------------------
hdr = (f'(kicad_sch\n\t(version 20260306)\n\t(generator "eeschema")\n\t(generator_version "10.0")\n'
       f'\t(uuid "{SCH_UUID}")\n\t(paper "A3")\n' + (TITLE_BLOCK or '\t(title_block\n\t\t(title "HP 5x21 Interface v2 (RP2354B + RM2 + USB-C)")\n'
       '\t\t(date "2026-12-06")\n\t\t(rev "2.0")\n\t\t(company "alvarop.com")\n\t)\n') + '\t(lib_symbols\n')
libs = ''.join('\t\t' + b.replace('\n', '\n\t') + '\n' for b in LIBS.values())
doc = hdr + libs + '\t)\n' + ''.join(items) + '\t(sheet_instances\n\t\t(path "/"\n\t\t\t(page "1")\n\t\t)\n\t)\n\t(embedded_fonts no)\n)\n'
open(OUT, 'w').write(doc)
print('wrote', OUT, len(items), 'items')
