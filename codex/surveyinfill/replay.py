from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json,sys,subprocess
from pathlib import Path
def run(script):
    text=subprocess.check_output([sys.executable,'-B',script+'.py'], text=True)
    fn=Path('results/'+script+'.txt')
    if sys.argv[1:]==['--record']:fn.write_text(text)
    elif fn.read_text()!=text:raise AssertionError(f'mismatch {script}')
    return script+' checked'
if __name__=='__main__':
    assert sys.flags.optimize==0 and sys.argv[1:] in ([],['--record'])
    assert {x.name for x in Path('data').iterdir()}==set(json.loads(Path('sources.json').read_text()))
    if not sys.argv[1:]:
        for line in Path('SHA256SUMS').read_text().splitlines():
            digest,name=line.split('  ')
            assert sha256(Path(name).read_bytes()).hexdigest()==digest,name
    subprocess.run([sys.executable,'-B','geom.py'],check=True)
    with ThreadPoolExecutor(4) as ex:
        for status in ex.map(run,['rawmap','report','layers','motion','audit','four','review']):print(status)
