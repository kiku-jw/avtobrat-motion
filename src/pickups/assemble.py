from pathlib import Path
import sys
files={'auto':'garage alpine paint varnish asphalt floor','ice':'north rubber gem lake coldground','opto':'garage alpine paint varnish asphalt instrument floor'}
def part(n):
 path=Path('src/pickups')/(n+'.inc')
 return path if path.exists() else Path('src')/(n+'.inc')
for name in sys.argv[1:]:
 src=['shared']+files[name].split()+['capture']
 Path('builds/'+name+'.metal').write_text('\n'.join(part(n).read_text() for n in src))
