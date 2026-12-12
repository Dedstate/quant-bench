"""Acceptance checks for the seven-page QuantBench edition."""
import json
import statistics
import pymupdf as pdf
from build import Path, fmt, read, require, run, sha, validate, windows

raw = validate()
common = raw[0]['common']
metrics = json.loads(Path('metrics.json').read_text())
doc = pdf.open('QuantBench.pdf')
require(len(doc) == 7, 'Pagination')
fonts = {}
lengths = []
links = []
pages = []
for p in doc:
    require(abs(p.rect.width-595.276)<.01 and abs(p.rect.height-841.89)<.01, 'A4')
    require(not p.get_images(), 'Unexpected raster')
    require(p.get_pixmap().width > 0, 'Render')
    for ref, _, _, name, *_ in p.get_fonts():
        fonts[ref] = name.split('+')[-1]
    links.extend(p.get_links())
    text = p.get_text()
    require('�' not in text and 'QuantBench' in text, 'Encoding')
    pages.append(''.join(text.split()))
    for block in p.get_text('dict')['blocks']:
        for line in block['lines']:
            r = pdf.Rect(line['bbox'])
            require(p.rect.contains(r), str(r))
            if r.width > 430 and line['spans'][0]['size'] == 11:
                lengths.append(sum(len(s['text']) for s in line['spans']))
require(set(fonts.values()) == {'Inter-SemiBold','Inter-Regular','STIXTwoTextRoman-Regular',
    'STIXTwoMath-Regular','JetBrainsMonoRoman-Regular'}, 'Unexpected fonts')
require(all(doc.extract_font(i)[3] for i in fonts), 'Font not embedded')
require(all(l.get('uri') or 0 <= l.get('page',-1) < len(doc) for l in links), 'Link target')

def contains(page, *values):
    for value in values:
        require(''.join(str(value).split()) in pages[page-1], f'p.{page}: {value}')

for group in ('memory','quality'):
    for row in zip(*(m[group] for m in metrics)):
        contains(4, ''.join(row))
for m in metrics:
    contains(5, round(m['load']), round(m['peak']), m['signed'])
n = common['tokens']
w = list(windows(n))
start, first, end = w[-1]
contains(2, n, common['python'], common['driver'])
contains(3, len(w), len(w)-2, n-1, end-first, end-start)
contains(7, *(common[k] for k in ('model_sha','data_sha','token_sha256','code')),
         (run.parent/'source.txt').read_text().splitlines()[1])
smoke = read('smoke-FP16.json')
err = smoke['eager_probe']['numerical_error']
require(err['nll']=='nan' and 'layers.0.self_attn.o_proj' in err['replay'], 'Diagnostic')
contains(7, fmt(smoke['warmup']['nll'],3), err['targets'], 'NaN')
a,b,c = [m['peak'] for m in metrics]
x,y,z = [m['load'] for m in metrics]
u,v,t = [m['ppl'] for m in metrics]
h,j,k = [r['nll']/(n-1) for r in raw]
contains(1, fmt(b-c), fmt(100*(t/v-1)), n-1, *(fmt(m['ppl'],4) for m in metrics))
for m in metrics[1:]:
    contains(1, m['memory'][1], m['memory'][3])
    contains(6, m['memory'][3], fmt(m['delta']))
contains(4, fmt(x-y), fmt(a-b), fmt(x-z), fmt(a-c), fmt(j-h,6), fmt(k-j,6),
         fmt(u/t,4), fmt(100*(1-u/t)), fmt(100*(1-u/v)))
contains(5, fmt(100*(1-z/x)), fmt(100*(1-c/a)), fmt(x), fmt(a))
contains(6, fmt(a-b), fmt(b-c), fmt(v-u,4), fmt(t-v,4), fmt(100*(1-c/b)),
         fmt(100*(t/v-1)), fmt(100*(a-b)/(a-c)), fmt(100*(j-h)/(k-h)),
         fmt(100*(c/a-z/x)), fmt(k-h,6), round(a-x))
print('OK: 7 A4, 5 embedded fonts,',len(links),'links, median full line',
      statistics.median(lengths),'characters,', n-1,'targets per run')
print(sha('QuantBench.pdf'), 'QuantBench.pdf')
