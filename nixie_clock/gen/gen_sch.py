#!/usr/bin/env python3
import sys
import os
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, 'schfw.py')).read())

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
place('Connector:USB_C_Receptacle_USB2.0_16P', 'J1', 'USB4105-GF-A-120', 40.64, 60.96, 0, refpos=(27.94, 38.1), valpos=(27.94, 40.64), just=None,
      nets={'A4': 'VBUS', 'A9': 'VBUS', 'B4': 'VBUS', 'B9': 'VBUS', 'A5': 'CC1', 'B5': 'CC2',
            'A6': 'USB_D+', 'B6': 'USB_D+', 'A7': 'USB_D-', 'B7': 'USB_D-', 'A8': None, 'B8': None,
            'A1': 'GND', 'A12': 'GND', 'B1': 'GND', 'B12': 'GND', 'SH': 'GND'},
      fields={'Footprint': 'Connector_USB:USB_C_Receptacle_GCT_USB4105-xx-A_16P_TopMnt_Horizontal', 'Datasheet': 'https://gct.co/files/drawings/usb4105.pdf',
              'Description': 'USB-C receptacle, horizontal, USB 2.0, for the back edge. Long shell stakes for a 1.6mm board',
              **lcsc('C5184243', 'USB4105-GF-A-120', 'Global Connector Technology')})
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
C('C5', '10uF', 160.02, 68.58, '~', 'GND', 'LDO output', P10U, fp=C0805)
route(('U2', '3'), (127.0, 63.5)); route((127.0, 63.5), ('C1', '1')); power_sym('+5V', 127.0, 63.5)
route(('F1', '2'), (111.76, 60.96), ('C30', '1')); power_sym('+5V', 111.76, 60.96); junction(111.76, 60.96)
# VOUT node: C5 wired to U2 pin 2 (the RPi minimal design's second 10uF here, C19, is dropped: C40 sits at the RM2)
route(('U2', '2'), (160.02, 63.5), (170.18, 63.5)); junction(160.02, 63.5)
route((160.02, 63.5), ('C5', '1')); power_sym('+3V3', 170.18, 63.5)

text('170V supply: firmware-switched through its 5V input (the module has no enable pin)', 25.4, 96.52, 2, True)
place('easyeda:TPS22965DSGR', 'U3', 'TPS22965DSGR', 60.96, 119.38, 0, refpos=(60.96, 106.68), valpos=(60.96, 109.22), just=None,
      nets={'1': ('+5V', 12.7), '2': '~', '4': '~', '3': '~', '6': '~', '5': 'GND', '9': 'GND', '7': '~', '8': '~'},
      fields={'Footprint': 'easyeda:UDFN-8_L2.0-W2.0-P0.50-TL-EP', 'Datasheet': 'https://www.ti.com/lit/ds/symlink/tps22965.pdf',
              'Description': 'Load switch with output discharge: turns the 170V module on and off',
              **lcsc('C122837', 'TPS22965DSGR', 'Texas Instruments')})
link(('U3', '1'), ('U3', '2')); link(('U3', '8'), ('U3', '7'))
route(('U3', '4'), (45.72, 124.46), (45.72, 129.54), (43.18, 129.54)); power_sym('+5V', 43.18, 129.54)   # VBIAS
route(('U3', '3'), (33.02, 121.92), (27.94, 121.92)); junction(33.02, 121.92); label('HV_EN', 27.94, 121.92, 180)
route(('U3', '6'), (81.28, 121.92), (81.28, 124.46))
C('C32', '2.2nF', 81.28, 127.0, '~', 'GND', 'TPS22965 CT: tR ~4ms at 5V (datasheet table 1)', P2N2)
R('R12', '100k', 33.02, 127.0, '~', 'GND', 'Keeps the 170V off until firmware enables it', P100K)
route((33.02, 121.92), ('R12', '1'))
HVX = 127.0
place('quesadillon:NCH8200HV', 'U7', 'NCH8200HV', HVX, 121.92, 0, nets={'1': '~', '2': 'GND', '3': '~', '4': 'GND'}, refpos=(HVX, 111.76), valpos=(HVX, 114.3), just=None,
      fields={'Footprint': 'alvarop:Omnixie_NCH8200HV_SMD', 'Datasheet': 'https://docs.omnixie.cn/nch8200hv/',
              'Description': '5V to 170V boost module, 30mA max. Hand-soldered on its castellated edges', 'MPN': 'NCH8200HV', 'Manufacturer': 'Omnixie'})
C('C35', '22uF', 93.98, 124.46, '~', 'GND', '170V module input bulk: at U7 pin 1. Behind the soft start, so not part of the USB 10uF limit', lcsc('C45783', 'CL21A226MAQNNNE', 'Samsung Electro-Mechanics'), fp=C0805)
C('C36', '100nF', 104.14, 124.46, '~', 'GND', '170V module input, at U7 pin 1', P100N)
route(('U3', '7'), (93.98, 119.38), (104.14, 119.38), ('U7', '1')); label('+5V_HV', 80.01, 119.38, 0)
for c_, x_ in (('C35', 93.98), ('C36', 104.14)):
    route((x_, 119.38), (c_, '1')); junction(x_, 119.38)
P470K = lcsc('C137273', 'RC1206FR-07470KL', 'YAGEO')
R('R45', '470k', 149.86, 124.46, '~', '~', 'Bleeder with R46: discharges +170V after power-off. 1206 for voltage rating and spacing', P470K, fp='Resistor_SMD:R_1206_3216Metric')
R('R46', '470k', 149.86, 132.08, '~', 'GND', 'Bleeder', P470K, fp='Resistor_SMD:R_1206_3216Metric')
route(('U7', '3'), (149.86, 119.38), ('R45', '1')); power_sym('+170V', 149.86, 119.38)
route(('R45', '2'), ('R46', '1')); label('HV_BLEED', 149.86, 128.27, 0)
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

P22K = lcsc('C25768', '0402WGF2202TCE', 'UNI-ROYAL')
R('R33', '22k', 170.18, 116.84, '+5V', '~', 'USB 5V present LED (~0.1mA: dim on purpose)', P22K)
place('Device:LED_Small', 'D3', 'Green', 170.18, 127.0, 90, nets={'2': '~', '1': 'GND'}, refpos=(173.99, 125.73), valpos=(173.99, 128.27), just='right',
      fields={'Footprint': 'LED_SMD:LED_0603_1608Metric', 'Description': '5V (USB) present', **lcsc('C12624', 'KT-0603G', 'Hubei KENTO')})
pair('R33', ('D3', '2'), 'LED5V_A', 170.18)

# =============================================================================================
# RP2354A core -- copied from Raspberry Pi RP2350A Minimal design (RP-010328-CA-1)    (centre)
# =============================================================================================
MX, MY = 228.6, 152.4
text('RP2354A (2MB flash in package). Core copied from RPi RP2350A Minimal design', 180.34, 73.66, 2, True)
GP = {0: 2, 1: 3, 2: 4, 3: 5, 4: 7, 5: 8, 6: 9, 7: 10, 8: 12, 9: 13, 10: 14, 11: 15, 12: 16, 13: 17, 14: 18, 15: 19, 16: 27, 17: 28,
      18: 29, 19: 31, 20: 32, 21: 33, 22: 34, 23: 35, 24: 36, 25: 37, 26: 40, 27: 41, 28: 42, 29: 43}
gpio_net = {g: None for g in GP}
gpio_net.update({0: '~{OE}', 1: 'SR_RCLK', 2: 'SR_SCLK', 3: 'SR_SER',        # SPI0 SCK / TX
                 4: 'HV_EN', 8: 'RTC_SDA', 9: 'RTC_SCL', 10: 'RTC_INT', 15: 'LED',   # I2C0
                 23: 'WL_ON', 24: 'WL_DATA', 25: 'WL_CS', 29: 'WL_CLK'})        # same radio pins as the Pico 2 W
u1 = {str(GP[g]): n for g, n in gpio_net.items()}
for p in ('1', '11', '20', '30', '38', '45', '44', '53', '54'):
    u1[p] = '+3V3'
for p in ('6', '23', '39', '50'):
    u1[p] = '+1V1'
u1.update({'44': '~', '1': '~', '11': '~', '20': '~', '30': '~', '38': '~', '45': '~', '49': ('+3V3', 12.7), '50': '~'})
u1.update({'46': 'VREG_AVDD', '47': 'GND', '48': 'VREG_LX', '61': '~', '51': 'USB_DM', '52': 'USB_DP',
           '21': 'XIN', '22': 'XOUT', '24': 'SWCLK', '25': 'SWDIO', '26': 'RUN', '60': 'QSPI_SS',
           '55': None, '56': None, '57': None, '58': None, '59': None})
place('MCU_RaspberryPi:RP2354A', 'U1', 'RP2354A', MX, MY, 0, nets=u1, refpos=(MX + 17.78, MY - 50.8), valpos=(MX + 17.78, MY - 48.26),
      fields={'Footprint': 'alvarop:RPi_RP2350A_QFN-60_Vias', 'Datasheet': 'https://datasheets.raspberrypi.com/rp2350/rp2350-datasheet.pdf',
              'Description': 'RP2354A: RP2350A + 2MB stacked flash, QFN-60. Footprint and core layout from RPi RP2350A Minimal (RP-010328)',
              **lcsc('C41378174', 'RP2354A', 'Raspberry Pi')})
link(('U1', '53'), ('U1', '44')); link(('U1', '54'), ('U1', '1')); link(('U1', '47'), ('U1', '61')); link(('U1', '50'), ('U1', '6'))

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
for i, ref in enumerate(['C12', 'C13', 'C14', 'C15', 'C16', 'C17', 'C18']):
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
R('R7', '27', 106.68, 35.56, 'USB_D+', 'USB_DP', 'USB termination, close to U1', P27R, rot=90, refpos=(106.68, 33.02), valpos=(106.68, 38.1), just=None)
R('R8', '27', 106.68, 27.94, 'USB_D-', 'USB_DM', 'USB termination, close to U1', P27R, rot=90, refpos=(106.68, 25.4), valpos=(106.68, 30.48), just=None)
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
text('Radio Module 2 (Wi-Fi)', 25.4, 195.58, 2, True)
text('Radio pins as on the Pico 2 W: GPIO23 WL_ON, 24 DATA, 25 CS, 29 CLK', 25.4, 200.66)
place('quesadillon:RMC20452T', 'U5', 'RMC20452T', 73.66, 238.76, 0, refpos=(73.66, 215.9), valpos=(73.66, 218.44), just=None,
      nets={'1': ('GND', 15.24), '4': ('GND', 15.24), '7': ('GND', 15.24), '11': ('GND', 10.16), '15': ('GND', 7.62), '21': ('GND', 7.62), '2': None, '19': None, '20': None,
            '3': 'WL_CLK', '5': 'WL_DATA', '6': 'WL_DO', '10': 'WL_IRQ', '9': 'WL_CS', '12': 'WL_ON', '13': '~',
            '14': '+3V3', '16': ('+3V3', 7.62), '8': None, '17': None, '18': None},
      fields={'Footprint': 'alvarop:RaspberryPi_RMC20452T', 'Datasheet': 'https://datasheets.raspberrypi.com/rm2/rm2-datasheet.pdf',
              'Description': 'Raspberry Pi Radio Module 2 (CYW43439). Antenna at board edge, keep-out on all layers',
              **lcsc('C49451547', 'RMC20452T', 'Raspberry Pi')})
link(('U5', '12'), ('U5', '13'))
R('R30', '470', 111.76, 228.6, 'WL_DO', 'WL_DATA', 'gSPI DO -> shared data GPIO (Pico W topology)', P470R)
R('R31', '10k', 121.92, 228.6, 'WL_IRQ', 'WL_DATA', 'gSPI host-wake -> shared data GPIO', P10K)
C('C40', '10uF', 111.76, 254.0, '+3V3', 'GND', 'RM2 VIN bulk', P10U, fp=C0805)
C('C41', '100nF', 121.92, 254.0, '+3V3', 'GND', 'RM2 VIN', P100N)
C('C42', '100nF', 132.08, 254.0, '+3V3', 'GND', 'RM2 VDDIO', P100N)
R('R32', '10k', 30.48, 254.0, 'LED', '~', 'Status LED (dim on purpose)', P10K)
place('Device:LED_Small', 'D2', 'Red', 30.48, 264.16, 90, nets={'2': '~', '1': 'GND'}, refpos=(34.29, 262.89), valpos=(34.29, 265.43), just='right',
      fields={'Footprint': 'LED_SMD:LED_0603_1608Metric', 'Description': 'Status LED', **lcsc('C2286', 'KT-0603R', 'Hubei KENTO')})
pair('R32', ('D2', '2'), 'LED_A', 30.48)

# =============================================================================================
# Tubes: 74HC595 chain -> 10k packs -> MMBTA42 -> cathodes                         (right)
# =============================================================================================
text('Nixie tubes. Digit order as read from the front: V1 V2 : V3 V4 = HH MM. Pin name K0..K9 = the digit that lights', 312.42, 27.94, 2, True)
text('Free to swap for routing: any 595 output <-> any cathode, any resistor-pack element, and the order of the 595s in the chain. Firmware maps it.', 312.42, 33.02)
PHV = lcsc('C94389', 'MMBTA42LT1G', 'onsemi')
PRN = lcsc('C29718', '4D03WGJ0103T5E', 'UNI-ROYAL')
P22KHV = lcsc('C114942', 'RC1206FR-0722KL', 'YAGEO')
CPIN = {0: '11', 1: '10', 2: '9', 3: '8', 4: '7', 5: '5', 6: '4', 7: '3', 8: '2', 9: '1'}
for t in range(4):
    cx, yq = (378.46, 518.16)[t % 2], (88.9, 175.26)[t // 2]
    n, ty = t + 1, yq - 22.86
    place('quesadillon:Nixie_B-5560', f'V{n}', 'B-5560', cx, ty, 0, nets={**{p: '~' for p in CPIN.values()}, '6': '~'},
          refpos=(cx - 60.96, ty - 6.35), valpos=(cx - 53.34, ty - 6.35),
          fields={'Footprint': 'alvarop:Nixie_B-5560_HP1970-0025_MillMax0552', 'Datasheet': 'https://www.tube-tester.com/sites/nixie/data/B-5560/b-5560.htm',
                  'Description': 'Nixie tube B-5560 / NL-918 / HP 1970-0025, hangs below the board. 11x Mill-Max 0552-2-15-15-21-27-10-0 (Digi-Key ED11345-ND) hand-soldered',
                  'MPN': '0552-2-15-15-21-27-10-0', 'Manufacturer': 'Mill-Max'})
    ax, ay = PIN[(f'V{n}', '6')]
    R(f'R{40 + n}', '22k', ax, ay - 7.62, '+170V', '~', 'Anode resistor, about 2mA (HP used 20k and measured 2.2mA). 1206 for voltage rating and spacing', P22KHV, fp='Resistor_SMD:R_1206_3216Metric')
    link((f'R{40 + n}', '2'), (f'V{n}', '6')); label(f'ANODE{n}', ax, ay - 1.27, 0)
    for d in range(10):
        k = 10 * t + d; q = f'Q{k + 1}'
        px, py = PIN[(f'V{n}', CPIN[d])]
        place('Transistor_BJT:Q_NPN_BEC', q, 'MMBTA42', px - 2.54, yq, 0, nets={'1': '~', '2': 'GND', '3': '~'}, refpos=(px + 1.27, yq + 1.27), hide_value=True,
              fields={'Footprint': 'Package_TO_SOT_SMD:SOT-23', 'Datasheet': 'https://www.onsemi.com/pdf/datasheet/mmbta42lt1-d.pdf',
                      'Description': f'300V NPN cathode switch: tube {n} digit {d}', **PHV})
        link((f'V{n}', CPIN[d]), (q, '3')); label(f'T{n}_K{d}', px, PIN[(q, '3')][1], 90)
        rn, u = f'RN{k // 4 + 1}', k % 4 + 1
        bx, by = PIN[(q, '1')]
        a, b = str(u), str(9 - u)
        symbol('Device:R_Pack04_Split', rn, '10k', bx, by + 17.78, 0, refpos=(bx + 1.905, by + 16.51), valpos=(bx + 1.905, by + 19.05), unit=u,
               fields={'Footprint': 'Resistor_SMD:R_Array_Convex_4x0603', 'Description': 'Base resistors, 4x 10k: about 0.27mA each from 3.3V', **PRN})
        wire((bx, by), (bx, round(by + 13.97, 4)))
        wire((bx, round(by + 21.59, 4)), (bx, round(by + 24.13, 4))); label(f'T{n}_D{d}', bx, round(by + 24.13, 4), 270)
P595 = lcsc('C5947', '74HC595D,118', 'Nexperia')
for i in range(5):
    x, y, u = 340.36 + 53.34 * i, 254.0, f'U{11 + i}'
    outs = ['15', '1', '2', '3', '4', '5', '6', '7']
    nets = {p: f'T{(8 * i + j) // 10 + 1}_D{(8 * i + j) % 10}' for j, p in enumerate(outs)}
    nets.update({'14': 'SR_SER' if i == 0 else f'SR_Q{i}', '9': f'SR_Q{i + 1}' if i < 4 else None, '11': 'SR_SCLK', '12': 'SR_RCLK', '13': '~{OE}', '10': '~', '8': 'GND', '16': '~'})
    place('74xx:74HC595', u, '74HC595D', x, y, 0, nets=nets, refpos=(x - 7.62, y - 13.97), valpos=(x + 2.54, y + 17.78),
          fields={'Footprint': 'Package_SO:SO-16_3.9x9.9mm_P1.27mm' if False else 'Package_SO:SOIC-16_3.9x9.9mm_P1.27mm', 'Datasheet': 'https://assets.nexperia.com/documents/data-sheet/74HC_HCT595.pdf',
                  'Description': 'Shift register at 3.3V, drives the cathode transistors', **P595})
    C(f'C{50 + i}', '100nF', x + 12.7, y - 25.4, '~', 'GND', f'{u} VCC decoupling, at pin 16', P100N)
    vx, vy = PIN[(u, '16')]
    route((u, '16'), (x, y - 27.94), (x + 12.7, y - 27.94)); power_sym('+3V3', x, y - 27.94)
    mx, my = PIN[(u, '10')]
    route((u, '10'), (x - 22.86, my)); wire((x - 22.86, my), (x - 22.86, y - 27.94)); wire((x - 22.86, y - 27.94), (x, y - 27.94)); junction(x, y - 27.94)
R('R17', '10k', 320.04, 287.02, '+3V3', '~{OE}', 'Keeps every tube dark until firmware has loaded the registers and drives ~OE low', P10K)
text('~OE high = all tubes dark. PWM on ~OE sets the brightness. Power-up order: load the registers, ~OE low, then HV_EN high.', 330.2, 287.02)

# =============================================================================================
# RTC with coin cell                                                              (bottom left)
# =============================================================================================
X, Y = 73.66, 330.2
text('RTC: keeps time without power or Wi-Fi', 25.4, 299.72, 2, True)
place('quesadillon:RV-3032-C7', 'U6', 'RV-3032-C7', X, Y, 0, refpos=(X - 10.16, Y - 8.89), valpos=(X + 1.27, Y - 8.89),
      nets={'1': '~', '2': '~', '3': '~', '4': 'GND', '5': 'GND', '6': '~', '7': None, '8': '~'},
      fields={'Footprint': 'Package_SON:MicroCrystal_C7_SON-8_1.5x3.2mm_P0.9mm', 'Datasheet': 'https://www.microcrystal.com/fileadmin/Media/Products/RTC/App.Manual/RV-3032-C7_App-Manual.pdf',
              'Description': 'I2C RTC, +-2.5ppm temperature compensated, 160nA on battery', **lcsc('C5366550', 'RV-3032-C7-32.768KHZ-2.5PPM-TA-QA', 'Micro Crystal')})
C('C58', '100nF', X + 7.62, Y - 21.59, '~', 'GND', 'U6 VDD decoupling, at pin 6', P100N)
route(('U6', '6'), (X, Y - 24.13), ('C58', '1')); power_sym('+3V3', X, Y - 24.13)
for ref, x, pin, net in (('R35', X - 15.24, '2', 'RTC_SDA'), ('R36', X - 25.4, '8', 'RTC_SCL')):
    py = PIN[('U6', pin)][1]
    R(ref, '5.1k', x, Y - 12.7, '+3V3', '~', f'{net} pull-up', P5K1)
    route((ref, '2'), (x, py)); junction(x, py)
    route(('U6', pin), (x, py), (X - 30.48, py)); label(net, X - 30.48, py, 180)
route(('U6', '3'), (X - 30.48, PIN[('U6', '3')][1])); label('RTC_INT', X - 30.48, PIN[('U6', '3')][1], 180)
by = PIN[('U6', '1')][1]
C('C59', '100nF', X + 20.32, by + 2.54, '~', 'GND', 'U6 VBACKUP decoupling, at pin 1', P100N)
R('R37', '1k', X + 33.02, by, '~', '~', 'Limits battery current if U6 is shorted (manual: 100-1000 ohm)', P1K, rot=90, refpos=(X + 33.02, by - 4.45), valpos=(X + 33.02, by - 2.2), just=None)
place('Device:Battery_Cell', 'BT1', 'CR1220', X + 45.72, by + 5.08, 0, nets={'1': '~', '2': 'GND'}, refpos=(X + 49.53, by + 3.81), valpos=(X + 49.53, by + 6.35),
      fields={'Footprint': 'Battery:BatteryHolder_Keystone_3000_1x12mm', 'Datasheet': 'https://www.keyelco.com/userAssets/file/K75p11.pdf',
              'Description': 'CR1220 holder, hand-soldered (Digi-Key 36-3000-ND). Tabs +, centre pad -', 'MPN': '3000', 'Manufacturer': 'Keystone Electronics'})
route(('U6', '1'), ('C59', '1')); r37 = sorted((PIN[('R37', '1')], PIN[('R37', '2')]))
route(('C59', '1'), r37[0]); junction(*PIN[('C59', '1')]); route(r37[1], PIN[('BT1', '1')]); label('VBACKUP', X + 13.97, by, 0); label('VBAT', X + 36.83, by, 0)
text('Firmware: write EEPROM C0h = 0x60 once: battery switchover on (LSM), CLKOUT off,', 25.4, 350.52)
text('trickle charger OFF (CR1220 is not rechargeable: never enable TCM).', 25.4, 353.06)

for i in range(4):
    place('Mechanical:MountingHole', f'H{i + 1}', 'M3', 154.94 + 12.7 * i, 325.12, 0, in_bom=False, just=None, refpos=(154.94 + 12.7 * i, 320.04), valpos=(154.94 + 12.7 * i, 330.2),
          fields={'Footprint': 'MountingHole:MountingHole_3.2mm_M3', 'Description': 'Legs or enclosure'})
for i, net in enumerate(('VBUS', '+5V', 'GND', '+1V1', 'VREG_AVDD', '+5V_HV', 'VBACKUP')):
    flag(net, 154.94 + 12.7 * i, 345.44)
text('Nixie clock: four HP 1970-0025 (B-5560) tubes, USB-C 5V, Wi-Fi, battery-backed RTC', 25.4, 22.86, 2.5, True)
text('Expected current: +170V 8mA (2mA per tube). +5V 0.45A typical, 0.8A peak while the radio transmits. +5V_HV 0.35A.', 25.4, 368.3)
text('DANGER 170V: +170V, ANODEn, Tn_Kn and HV_BLEED keep 1mm from everything else. Only exception: SOT-23 pads of the same transistor (0.53mm).', 25.4, 372.11, 1.27, True)
text('Hand-soldered: tube receptacles (V1-V4), 170V module (U7), battery holder (BT1). DNP here means JLC does not fit it.', 25.4, 375.92)

hdr = (f'(kicad_sch\n\t(version 20260306)\n\t(generator "eeschema")\n\t(generator_version "10.0")\n\t(uuid "{SCH_UUID}")\n\t(paper "A2")\n'
       '\t(title_block\n\t\t(title "Nixie Clock")\n\t\t(date "2026-12-22")\n\t\t(rev "1.0")\n\t\t(company "alvarop.com")\n\t)\n\t(lib_symbols\n')
libs = ''.join('\t\t' + b.replace('\n', '\n\t') + '\n' for b in LIBS.values())
open(OUT, 'w').write(hdr + libs + '\t)\n' + ''.join(items) + '\t(sheet_instances\n\t\t(path "/"\n\t\t\t(page "1")\n\t\t)\n\t)\n\t(embedded_fonts no)\n)\n')
print('wrote', OUT, len(items), 'items')
