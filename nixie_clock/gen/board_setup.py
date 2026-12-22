#!/usr/bin/env python3
"""Add the board section to nixie_clock.kicad_pro and write nixie_clock.kicad_dru (OpenDFX rules + our HV exception)."""
import json, os
H = os.path.dirname(os.path.abspath(__file__)); pro = H + '/../nixie_clock.kicad_pro'
d = json.load(open(pro)); src = json.load(open(H + '/../../hp5x21_interface_v2/hp5x21_interface_v2.kicad_pro'))
bd = d['board'] = src['board']; ds = bd['design_settings']
ds['drc_exclusions'] = []; bd.pop('ipc2581', None)
ds['rules'].update(min_clearance=0.15, min_copper_edge_clearance=0.5, min_hole_clearance=0.2, min_hole_to_hole=0.25, min_track_width=0.15,
                   min_via_annular_width=0.15, min_via_diameter=0.55, min_through_hole_diameter=0.25, min_text_height=0.8, min_text_thickness=0.15,
                   solder_mask_min_width=0.1)
ds['track_widths'] = [0.0, 0.15, 0.2, 0.25, 0.6, 0.8]; ds['via_dimensions'] = [{'diameter': 0.0, 'drill': 0.0}, {'diameter': 0.6, 'drill': 0.3}]
json.dump(d, open(pro, 'w'), indent=2)
dru = open('/home/alvaro/claude/Guides/opendfx-pcb-design/opendfx.kicad_dru').read()
assert dru.count('silk_clearance (min 0.1mm)') >= 1
dru = dru.replace('silk_clearance (min 0.1mm)', 'silk_clearance (min 0.099mm)')     # stock footprints draw 0.099999
dru += '''
# ---- nixie clock -----------------------------------------------------------------------------------
# The HV net class keeps 1 mm. SOT-23 leaves 0.53 mm between the collector and the other two pads of the same
# transistor: accepted by the user 2026-12-22 for the MMBTA42 cathode switches only (300 V parts).
(rule "HV: pads of one SOT-23 cathode switch"
  (constraint clearance (min 0.5mm))
  (condition "A.Type == 'Pad' && B.Type == 'Pad' && A.memberOfFootprint('Q*') && B.memberOfFootprint('Q*') && A.Parent == B.Parent"))
# SW1, SW2 and U3 come with their silk 0.05 mm from their own pads (vendor footprints, shared with other boards).
(rule "Vendor footprints: silk to their own pads"
  (constraint silk_clearance (min 0.049mm))
  (condition "A.Parent == B.Parent && (A.memberOfFootprint('SW*') || A.memberOfFootprint('U3'))"))
# USB4105 as drawn by its maker: locating pegs 0.194 mm from the outer contact pads.
(rule "J1: locating pegs to its own pads"
  (constraint hole_clearance (min 0.19mm))
  (condition "A.memberOfFootprint('J1') && B.memberOfFootprint('J1')"))
(rule "J1: locating pegs to its own pads, physical"
  (constraint physical_hole_clearance (min 0.19mm))
  (condition "A.memberOfFootprint('J1') && B.memberOfFootprint('J1')"))
'''
open(H + '/../nixie_clock.kicad_dru', 'w').write(dru)
