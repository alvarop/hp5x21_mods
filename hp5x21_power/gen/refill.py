#!/usr/bin/env python3
"""Refill the zones of a saved board, so the fill sees the net classes of its .kicad_pro (HV: 1 mm)."""
import pcbnew, sys
b = pcbnew.LoadBoard(sys.argv[1])
b.BuildConnectivity()
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(sys.argv[1], b)
