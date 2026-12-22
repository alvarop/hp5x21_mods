#!/usr/bin/env python3
"""First-time project file: net classes only. The layout owns it after that."""
import json, os
H = os.path.dirname(os.path.abspath(__file__)); out = H + '/../nixie_clock.kicad_pro'
assert not os.path.exists(out)
d = json.load(open(H + '/../../hp5x21_interface_v2/hp5x21_interface_v2.kicad_pro'))
for k in ('board', 'boards', 'pcbnew', 'component_class_settings', 'tuning_profiles'): d.pop(k, None)
d['meta']['filename'] = 'nixie_clock.kicad_pro'; d['sheets'] = [['5f0c2b7e-8a41-4d36-b9d2-71c4e0a5f318', 'nixie_clock']]; d['text_variables'] = {}
d['schematic'].pop('top_level_sheets', None); d['schematic'].pop('used_designators', None)
base = d['net_settings']['classes'][0]
def c(name, pr, clr, w, **k): return {**base, 'name': name, 'priority': pr, 'clearance': clr, 'track_width': w, 'via_diameter': 0.6, 'via_drill': 0.3, **k}
d['net_settings'].update(classes=[c('Default', 2147483647, 0.15, 0.15), c('HV', 0, 1.0, 0.25), c('Power', 1, 0.15, 0.6), c('USB', 2, 0.15, 0.2)],
    netclass_assignments={}, netclass_patterns=[{'netclass': a, 'pattern': p} for a, p in
        [('HV', '+170V'), ('HV', '/ANODE*'), ('HV', '/T*_K*'), ('HV', '/HV_BLEED'), ('Power', '+5V'), ('Power', '/+5V_HV'), ('Power', '/VBUS'), ('USB', '/USB_D*')]])
json.dump(d, open(out, 'w'), indent=2)
