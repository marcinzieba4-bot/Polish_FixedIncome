"""Write wk_<mon>.py (Poland digests, verbatim) and the AB/GLOB part of wk_<mon>_global.py from the agents' outputs.
usage: gen_wk.py dec  (US/EZ/UK/CZ short labels are hand-written in pricing_<mon>.py next to this script)"""
import json, pathlib, re, sys, importlib.util
SP = pathlib.Path('/tmp/claude-0/s/811493317670/scratchpad')
M = sys.argv[1]
P = {}
for part in ('plfacts1', 'plfacts2'):
    P.update(json.load(open(SP / f'agent_{M}_{part}/facts.json'))['digest'])
G, GL = {}, {}
for part in ('global1', 'global2'):
    g = json.load(open(SP / f'agent_{M}_{part}/facts.json'))
    G.update(g['digest']); GL.update(g['glob'])
spec = importlib.util.spec_from_file_location('pr', SP / M / 'tools' / f'pricing_{M}.py'); pr = importlib.util.module_from_spec(spec); spec.loader.exec_module(pr)
key = lambda R: R[8:]
def dump(name, d):
    return name + ' = {\n' + ''.join(f' {key(R)!r}: {v!r},\n' for R, v in sorted(d.items())) + '}\n'
def dumpk(name, d):
    return name + ' = {\n' + ''.join(f' {k!r}: {v!r},\n' for k, v in d.items()) + '}\n'
strip = lambda s: re.sub(r'^\d{1,2}(?: [A-Z][a-z]{2})?(?:-\d{1,2})? [A-Z][a-z]{2}(?:-\d{1,2} [A-Z][a-z]{2})?: ', '', s)
AB = {R: strip(v) for R, v in G.items()}
GLOB = {R: v.strip() for R, v in GL.items()}
out = SP / M / 'tools'
mon = {'oct': 'October', 'nov': 'November', 'dec': 'December'}[M]
(out / f'wk_{M}_global.py').write_text(f'# Abroad part (agent_{M}_global1/2 digests, window prefix removed; dates = publication, Warsaw time)\n'
                                    + dump('AB', AB) + dumpk('US', pr.US) + dumpk('EZ', pr.EZ) + dumpk('UK', pr.UK) + dump('GLOB', GLOB) + 'CZ = ' + repr(pr.CZ) + '\n')
(out / f'wk_{M}.py').write_text(f'"""Poland part of the per-window backdrop for the {mon} 2026 reports (agent_{M}_plfacts1/2 digests; dates = publication)."""\n'
                             f'from wk_{M}_global import AB, US, EZ, UK, GLOB, CZ  # noqa: F401\n' + dump('WK_PL', P))
print(M, len(P), 'PL digests,', len(AB), 'abroad,', len(GLOB), 'glob; unstripped:', [R for R in AB if AB[R] == G[R]])
