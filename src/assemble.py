from pathlib import Path
import sys
files={'auto':'garage paint floor','ice':'north rubber gem lake coldground','opto':'garage paint instrument floor'}
for name in sys.argv[1:]:
 src=['shared']+files[name].split()+['capture']
 Path('builds/'+name+'.metal').write_text('\n'.join(Path('src/'+n+'.inc').read_text() for n in src))
