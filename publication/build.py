"""Build with the project validator, without importing GPU libraries."""
import hashlib
import json
import math
import os
from pathlib import Path
import sys
import typst

HERE = Path(__file__).resolve().parent
os.chdir(HERE)
sys.path.insert(0,str(HERE.parent))
from report import compare, MODES
from bench import windows

run=Path('../results/colab-iqkkvjv3/results')
def read(name):
    return json.loads((run/name).read_text())

def require(ok, message):
    if not ok: raise ValueError(message)

def fmt(x, digits=2, sign=False):
    return ('+' if sign and x>0 else '')+f'{x:,.{digits}f}'.replace(',',' ').replace('.',',')

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def validate():
    for line in Path('fonts/SHA256SUMS').read_text().splitlines():
        digest,name=line.split()
        require(sha(Path('fonts')/name)==digest,name)
    raw=[read(f'full-{mode}.json') for mode in MODES]
    rows=compare(raw)
    common=raw[0]['common']
    require(common['code']==sha('../bench.py'),'Code mismatch')
    require(read('manifest.json').items()<=common.items(),'Manifest mismatch')
    require(common['software']==(run/'packages.txt').read_text().splitlines(),'Software mismatch')
    n=common['tokens']
    require([j for _,f,t in windows(n) for j in range(f,t)]==list(range(1,n)),'Coverage')
    metrics=[]
    for r,(mode,load,saved,peak,ps,ppl,change,delta) in zip(raw,rows):
        require(math.isclose(math.exp(r['nll']/(n-1)),ppl),'PPL')
        metrics.append(dict(mode=mode,load=load,peak=peak,ppl=ppl,delta=delta,signed=fmt(delta,sign=True),
            memory=[fmt(x) for x in (load,saved,peak,ps,peak-load)],
            quality=[fmt(r['nll'],4),fmt(r['nll']/(n-1),6),fmt(ppl,4),fmt(change,4,True),fmt(delta,2,True)]))
    Path('metrics.json').write_text(json.dumps(metrics,ensure_ascii=False,indent=2)+'\n')
    return raw

def compile_doc(src,target,fmt):
    output,warnings=typst.compile_with_warnings(src,root='..',format=fmt,font_paths=['fonts'],ignore_system_fonts=True,ppi=360)
    if warnings: raise RuntimeError([str(w) for w in warnings])
    Path(target).write_bytes(output)

if __name__=='__main__':
    validate()
    for ext in ['pdf','svg','png']:
        compile_doc('artwork.typ','figures/quantbench.'+ext,ext)
    compile_doc('main.typ','QuantBench.pdf','pdf')
