#!/usr/bin/env python3
"""Two-tube mechanical fit check for the Mill-Max 0552-2 receptacles, for OSH Park (2 layers, 1.6 mm). Not connected to anything.

Left tube: 1.02 mm holes = the tightest JLC should deliver for a 1.10 mm hole (+0.13/-0.08). Right tube: 1.10 mm, as on the clock.
Tubes go on the bottom, 18 mm apart, pin 6 toward the front edge, at the clock's distance from it.
Usage: gen_fit_check.py   (writes nixie_fit_check.kicad_pcb and gerbers/ + zip next to this file)"""
import os, subprocess, zipfile, glob
import pcbnew
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = HERE + '/nixie_fit_check.kicad_pcb'
LIB = os.path.expanduser('~/code/kicad6/footprints/alvarop.pretty')
M = pcbnew.FromMM; V = lambda x, y: pcbnew.VECTOR2I(M(x), M(y))
W, H, X0, Y0, PITCH, FRONT = 36.0, 20.0, 100.0, 100.0, 18.0, 9.5

b = pcbnew.NewBoard(OUT); b.SetCopperLayerCount(2); b.GetDesignSettings().SetBoardThickness(M(1.6))
tb = b.GetTitleBlock(); tb.SetTitle('Nixie Fit Check'); tb.SetRevision('1.0'); tb.SetDate('2026-12-22'); tb.SetCompany('alvarop.com')
r = pcbnew.PCB_SHAPE(b, pcbnew.SHAPE_T_RECT); r.SetStart(V(X0, Y0)); r.SetEnd(V(X0 + W, Y0 + H)); r.SetLayer(pcbnew.Edge_Cuts); r.SetWidth(M(0.1)); b.Add(r)

def text(s, x, y, size, layer=pcbnew.F_SilkS):
    t = pcbnew.PCB_TEXT(b); t.SetText(s); t.SetPosition(V(x, y)); t.SetLayer(layer); t.SetTextSize(V(size, size)); t.SetTextThickness(M(size * 0.15))
    t.SetMirrored(layer == pcbnew.B_SilkS); b.Add(t)

for i, d in enumerate((1.02, 1.10)):
    x, y = X0 + W / 2 + (i - 0.5) * PITCH, Y0 + H - FRONT
    f = pcbnew.FootprintLoad(LIB, 'Nixie_B-5560_HP1970-0025_MillMax0552')
    f.SetFPIDAsString('alvarop:Nixie_B-5560_HP1970-0025_MillMax0552'); f.SetReference(f'V{i + 1}'); f.Reference().SetVisible(False); f.Value().SetVisible(False)
    b.Add(f); f.SetPosition(V(x, y)); f.Flip(V(x, y), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
    for p in f.Pads():
        p.SetDrillSize(V(d, d))
    text(f'{d:.2f}', x, y, 1.5); text(f'{d:.2f}', x, y, 1.5, pcbnew.B_SilkS)
text('${TITLE} v${REVISION}', X0 + W / 2, Y0 + 1.5, 1.2)
text('FRONT', X0 + W / 2, Y0 + H - 1.4, 1.0)
pcbnew.SaveBoard(OUT, b)

g = HERE + '/gerbers'; os.makedirs(g, exist_ok=True)
for f in glob.glob(g + '/nixie_fit_check*'):
    os.remove(f)
subprocess.run(['kicad-cli', 'pcb', 'export', 'gerbers', '-l', 'F.Cu,B.Cu,F.Mask,B.Mask,F.SilkS,B.SilkS,Edge.Cuts', '-o', g + '/', OUT], check=True, stdout=subprocess.DEVNULL)
subprocess.run(['kicad-cli', 'pcb', 'export', 'drill', '-o', g + '/', OUT], check=True, stdout=subprocess.DEVNULL)
with zipfile.ZipFile(HERE + '/nixie_fit_check_oshpark.zip', 'w', zipfile.ZIP_DEFLATED) as z:
    for f in sorted(glob.glob(g + '/*')):
        if not f.endswith('.gbrjob'):
            z.write(f, os.path.basename(f))
