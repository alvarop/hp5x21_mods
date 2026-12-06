"""Shared placement constants for hp5x21_interface_v2 (planner + PCB generator)."""
import math

X0, Y0, W, H = 100.0, 100.0, 95.0, 39.0

TSSOP = 'Package_SO:TSSOP-24_4.4x7.8mm_P0.65mm'
J2_POS = (147.5, 105.35, 180, True)          # (x, y, rot, back side) -- same as v1
SHIFTER_Y = 115.1
U1_POS = (141.0, 129.4)                       # RP2354B centre
CLUSTER_ROT = -90                             # whole RPi reference cluster rotated 90 deg clockwise (rigid)

# RP2350B Minimal (RP-010329-CA-1) placement relative to U1, rotation 0, front side.
# (dx, dy, rot) copied verbatim from RPI-RP2350B-MINIMAL_R4-S1.kicad_pcb
REF_CLUSTER = {
    'U1': (0.000, 0.000, 0),
    'L1': (3.000, -8.650, 0),      # 3.3uH AOTA, pad 1 (dot) = +1V1, pad 2 = VREG_LX
    'C6': (3.000, -6.060, 0),      # VREG_VIN 4.7u
    'C7': (3.000, -7.000, 0),      # +1V1 out 4.7u
    'C9': (5.200, -6.500, -90),    # VREG_AVDD 4.7u
    'R3': (5.200, -8.350, -90),    # VREG_AVDD 33R
    'C8': (-8.000, -0.200, 180),
    'C10': (1.400, 8.300, -90),
    'C11': (8.000, -0.500, 0),
    'C12': (-1.000, -8.800, 90),
    'C13': (-1.300, 8.300, -90),
    'C14': (-5.800, -8.100, 180),
    'C15': (-8.000, -2.900, 180),
    'C16': (8.005, 0.500, 0),
    'C17': (-8.000, 2.200, 180),
    'C18': (7.500, 4.500, 0),
    'C20': (7.500, -4.300, 0),
    'C21': (-4.700, 6.700, 180),
    'R7': (0.000, -8.800, -90),    # USB_DP 27R
    'R8': (1.000, -8.800, -90),    # USB_DM 27R
    'R2': (0.200, 8.305, -90),     # XOUT 1k
    'X1': (0.000, 14.000, 0),
    'C3': (-1.375, 10.420, 180),
    'C4': (1.595, 10.420, 0),
}


def cluster_positions():
    """Absolute (x, y, rot) of the rigidly rotated reference cluster."""
    cx, cy = U1_POS
    a = math.radians(-CLUSTER_ROT)            # screen y-down: clockwise visual = (dx,dy)->(-dy,dx) for -90
    out = {}
    for ref, (dx, dy, r) in REF_CLUSTER.items():
        # KiCad orientation is CCW-positive; a CCW-positive rotation by CLUSTER_ROT maps (dx,dy) in y-down coords:
        th = math.radians(CLUSTER_ROT)
        x = dx * math.cos(th) + dy * math.sin(th)
        y = -dx * math.sin(th) + dy * math.cos(th)
        out[ref] = (round(cx + x, 4), round(cy + y, 4), (r + CLUSTER_ROT + 180) % 360 - 180)
    return out
