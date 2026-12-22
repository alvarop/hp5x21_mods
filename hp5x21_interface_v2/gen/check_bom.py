#!/usr/bin/env python3
"""Pre-order check: is JLC being asked for the parts the schematic asks for?

2026-12: the v2 boards came with RP2350B (no flash) instead of RP2354B. The schematic was right, but a field hidden in the
Raspberry Pi footprint ("lcsc_pn") won in the JLCPCB plugin, which takes the first lcsc*/jlc* field on the board, and then keeps
its own copy in jlcpcb/project.db. DRC, ERC and parity don't look at any of this.

For every schematic part with an LCSC number (not DNP), these must all agree with it:
  every lcsc*/jlc* field on the board, jlcpcb/project.db, and the generated BOM csv.
The schematic's own number is checked too: its part in the plugin's parts database must carry the schematic's MPN.
Usage: check_bom.py <project dir>      (run after generating the fab files; exit 1 = do not order)"""
import csv, glob, os, re, sqlite3, sys, pcbnew

d = sys.argv[1].rstrip('/')
board = [f for f in glob.glob(d + '/*.kicad_pcb') if not os.path.basename(f).startswith(('~', '_'))][0]
err = []

sch = {}
for blk in re.split(r'\n\t\(symbol\n', open(board[:-3] + 'sch').read())[1:]:
    p = dict(re.findall(r'\n\t\t\(property "([^"]*)" "([^"]*)"', blk))
    if 'Reference' in p and not p['Reference'].startswith('#'):
        # a multi-unit part (resistor pack) has one symbol per unit; its footprint links to any one of them
        p['_uuid'] = sch.get(p['Reference'], {}).get('_uuid', ()) + (re.search(r'\n\t\t\(uuid "([^"]+)"', blk).group(1),)
        p['_skip'] = bool(re.search(r'\n\t\t\((dnp yes|in_bom no)\)', blk))
        sch[p['Reference']] = p
want = {r: p['LCSC'] for r, p in sch.items() if p.get('LCSC') and not p['_skip']}

b = pcbnew.LoadBoard(board)
refs = [f.GetReference() for f in b.GetFootprints()]
for r in sorted(set(want) - set(refs)):
    err.append(f'{r}: in the schematic but not on the board')
for r, p in sorted(sch.items()):
    if not p['_skip'] and not p.get('LCSC'):
        print(f'note: {r} ({p.get("Value")}) has no LCSC number and is not DNP: JLC will not fit it')
for r in sorted({r for r in refs if refs.count(r) > 1}):
    err.append(f'{r}: {refs.count(r)} copies on the board')
for f in b.GetFootprints():
    r = f.GetReference()
    # a stale link makes "Update PCB from Schematic" add a second copy (TP1-3 and JP1, 2026-12); parity doesn't check it
    if r in sch and not f.GetPath().AsString().endswith(sch[r]['_uuid']):
        err.append(f'{r}: board footprint is not linked to its schematic symbol')
    for x in f.GetFields():
        if re.match(r'lcsc|jlc', x.GetName(), re.I) and re.match(r'^C\d+$', x.GetText()) and r in want and x.GetText() != want[r]:
            err.append(f'{r}: board field "{x.GetName()}" = {x.GetText()}, schematic says {want[r]}')

db = d + '/jlcpcb/project.db'
if os.path.exists(db):
    for r, c in sqlite3.connect(f'file:{db}?mode=ro', uri=True).execute('select reference, lcsc from part_info'):
        if r in want and c != want[r]:
            err.append(f'{r}: jlcpcb/project.db has {c or "nothing"}, schematic says {want[r]}')

boms = glob.glob(d + '/jlcpcb/production_files/BOM-*.csv')
for bom in boms:
    got = {}
    for row in csv.DictReader(open(bom, encoding='utf-8-sig')):
        num = next((v for v in row.values() if v and re.match(r'^C\d+$', v.strip()) and v not in sch), '')
        for r in row['Designator'].split(','):
            got[r.strip()] = num
    for r in want:
        if got.get(r) != want[r]:
            err.append(f'{r}: BOM csv has {got.get(r) or "nothing"}, schematic says {want[r]}')
    if os.path.getmtime(bom) < os.path.getmtime(board) - 120:   # the plugin saves the board as it exports
        err.append('BOM csv is older than the board: regenerate the fab files')

parts = glob.glob(os.path.expanduser('~/.local/share/kicad/*/3rdparty/plugins/com_github_bouni_kicad-jlcpcb-tools/jlcpcb/current-parts-fts5.db'))
if parts:
    con = sqlite3.connect(f'file:{parts[0]}?mode=ro', uri=True)
    seen = {}
    for r, c in sorted(want.items()):
        mpn = sch[r].get('MPN', '')
        if c not in seen:
            row = con.execute('select "MFR.Part" from parts where parts match ?', (f'"LCSC Part":{c}',)).fetchone()
            seen[c] = row[0] if row else None
        if seen[c] is None:
            print(f'note: {r} {c} is not in the parts database, MPN not checked')
        elif mpn and re.sub(r'\W', '', mpn).lower() != re.sub(r'\W', '', seen[c]).lower():
            err.append(f'{r}: {c} is "{seen[c]}", schematic MPN is "{mpn}"')
        elif not mpn:
            print(f'note: {r} {c} = {seen[c]}, schematic has no MPN ({sch[r].get("Value")})')

print(f'{len(want)} parts checked, {len(boms)} BOM file(s)')
for e in err:
    print('ERROR', e)
sys.exit(bool(err))
