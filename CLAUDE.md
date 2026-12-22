# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a hardware mod for the HP 5x21 series frequency counters (specifically the HP 5321B). It consists of:
- Two KiCad PCB designs for interface/rerouter boards
- MicroPython firmware for a Raspberry Pi Pico W that drives the display

## MicroPython Firmware

The Python files run on a Raspberry Pi Pico W via MicroPython — they cannot be run locally.

**Deploy and run on device:**
```bash
# Set the RTC (for clock use)
mpremote connect port:/dev/ttyACM0 rtc --set

# Run a script directly (one-shot)
mpremote connect port:/dev/ttyACM0 run example.py

# Copy main.py to device (runs on boot)
mpremote connect port:/dev/ttyACM0 cp main.py :main.py
```

### Firmware Architecture

Each Python file is self-contained and shares the same pin layout:

- **`main.py`**: Starts a WiFi access point (`hp5321b` / `password`) and serves a web UI on port 80 that accepts a 6-digit string and writes it to the display.
- **`example.py`**: Reads the RTC and displays `HHMMSS` as a clock, updating every 0.5s.
- **`test.py`**: Initializes the display and sets all digits to `000000`.

### Pin Mapping

Six digits (IO0–IO5) are driven via 4-bit BCD over GPIO. Each digit has pins A/B/C/D mapping to bits 0–3 of the BCD value. `0xF` means blank/off. The output enable (active-low) is on GPIO 27.

| Digit | A  | B  | C  | D  |
|-------|----|----|----|----|
| IO0   | 17 | 18 | 19 | 16 |
| IO1   | 2  | 5  | 7  | 0  |
| IO2   | 3  | 4  | 6  | 1  |
| IO3   | 15 | 11 | 10 | 13 |
| IO4   | 22 | 8  | 26 | 9  |
| IO5   | 21 | 12 | 14 | 20 |

## KiCad PCB Designs

Two KiCad projects live in separate directories:
- `hp5x21_interface/` — interface board connecting the Pico W to the HP display bus
- `hp5x21_rerouter/` — rerouter board for the display connector

### JLCPCB Fabrication

Each project has a `jlcpcb/` subdirectory (gitignored) for fabrication output. Use the KiCad JLCPCB plugin to regenerate:
- `jlcpcb/gerber/` — Gerber files
- `jlcpcb/production_files/GERBER-*.zip` — upload to JLCPCB
- `jlcpcb/production_files/BOM-*.csv` and `CPL-*.csv` — for PCBA orders

### Gitignored Files

Backup files (`*-backups/`), lock files (`*.lck`), Gerber zips, CSVs, PDFs, and generated outputs are excluded. Only source `.kicad_sch` and `.kicad_pcb` files are tracked.

## HP Service Manuals

Original HP Operating and Service Manuals (with counter schematics) are in `docs/` (gitignored, ~40 MB each, text-searchable PDFs from archive.org — links in README.md):
- `docs/HP 5221B and 5321B ... prefix 744 and 812 ... June 1968.pdf` — B series (the target counter)
- `docs/HP 5221A and 5321A ... prefix 740 and 809 ... Apr 1968.pdf` — A series
