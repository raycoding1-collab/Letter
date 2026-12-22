"""Fetch the recorded instruments the score is played on: VSCO 2 Community Edition by Versilian Studios (CC0), about 560 MB.
   python get_samples.py DIR"""
import glob, os, re, sys, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
BASE = 'https://raw.githubusercontent.com/sgossner/VSCO-2-CE/SFZ/'
SFZ = ('UprightPiano', 'CelloEnsSusVib', 'ViolinEnsSusVib', 'ViolaEnsSusVib', 'SViolinVib', 'Harp', 'Glockenspiel', 'FluteSusVib')
def get(path):
    if os.path.exists(path) and os.path.getsize(path) > 0: return
    os.makedirs(os.path.dirname(path) or '.', exist_ok=True); data = urllib.request.urlopen(BASE + urllib.parse.quote(path), timeout=60).read(); open(path, 'wb').write(data)
if __name__ == '__main__':
    d = sys.argv[1] if len(sys.argv) > 1 else 'vsco'; os.makedirs(d, exist_ok=True); os.chdir(d); want = set()
    for n in SFZ: get(n + '.sfz')
    for n in SFZ:
        t = open(n + '.sfz', errors='ignore').read(); m = re.search(r'default_path=(.*)', t); dp = m[1].strip() if m else ''
        want |= {(dp + s).replace('\\', '/') for s in re.findall(r'sample=(.*?\.wav)', t)}
    with ThreadPoolExecutor(12) as ex: list(ex.map(get, sorted(want)))
    print(len(want), 'samples in', os.path.abspath('.'))
