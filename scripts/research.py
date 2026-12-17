"""Run from repository root. --preview uses deterministic sample data."""
import json, math, os, random, sys
from collections import Counter
from html import escape
from pathlib import Path
from urllib.request import Request, urlopen

preview = '--preview' in sys.argv
purple, cyan, red, ink, grid = '#bc8cff','#58a6ff','#ff7b72','#9198a1','#30363d'
rng = random.Random(12)
def start(title, tag, height):
    global parts
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="900" height="{height}" viewBox="0 0 900 {height}" font-family="JetBrains Mono,monospace" font-size="16">']
    label(30,38,title,ink,20)
    label(870,38,tag,cyan,14,'end')
def label(x,y,t,c=ink,size=16,align='start'):
    parts.append(f'<text x="{x}" y="{y}" text-anchor="{align}" fill="{c}" font-size="{size}">{escape(str(t))}</text>')
def line(x,y,a,b,c=grid,w=1):
    parts.append(f'<path d="M{x} {y} L{a} {b}" stroke="{c}" stroke-width="{w}"/>')
def save(name):
    Path(f'assets/{name}.svg').write_text(''.join(parts)+'</svg>')

start('01   Engineering effort vs. predictive power','ILLUSTRATIVE',330)
for y in range(90,291,40):
    line(34,y,866,y)
for i,(c,t) in enumerate([(purple,'Infrastructure'),(cyan,'Compute cost'),(red,'Predictive power')]):
    x = 36+i*275
    line(x,67,x+22,67,c,4)
    label(x+32,72,t,c)
    pts = []
    for j in range(161):
        u = j/160
        y = 250 + rng.uniform(-8,8) if i==2 else 247-(150-48*i)*u**(2+i)-10*math.sin(13*u+i)*u
        pts.append(f'{35+830*u:.1f},{y:.1f}')
    parts.append(f'<polyline points="{" ".join(pts)}" fill="none" stroke="{c}" stroke-width="3" pathLength="1" stroke-dasharray="1 1"><animate attributeName="stroke-dashoffset" values="1;0;0" keyTimes="0;0.68;1" dur="6s" repeatCount="indefinite"/></polyline>')
label(35,312,'Prototype',cyan,14)
label(865,312,'Third rewrite →',cyan,14,'end')
save('complexity')

start('03   Estimated edge · 95% confidence interval','ILLUSTRATIVE',155)
line(90,87,810,87)
line(450,54,450,112,red,2)
line(306,87,666,87,purple,6)
for x in [306,666]:
    line(x,76,x,98,purple,3)
parts.append(f'<circle cx="486" cy="87" r="8" fill="{cyan}"/>')
for x,t in [(306,'−0.4 bp'),(450,'0'),(666,'+0.6 bp')]:
    label(x,134,t,ink,15,'middle')
save('interval')

if preview:
    langs = Counter({'Rust':696,'Python':298,'Shell':2,'Lua':4,'Jupyter Notebook':1300,'HTML':15})
    tag = 'SAMPLE DATA'
else:
    query = """{user(login:"flowdrivenml"){
      repositories(first:100,ownerAffiliations:[OWNER],privacy:PUBLIC,isFork:false,orderBy:{field:PUSHED_AT,direction:DESC}){
        nodes{languages(first:50,orderBy:{field:SIZE,direction:DESC}){edges{size node{name}}}}}
    }}"""
    req = Request('https://api.github.com/graphql',json.dumps({'query':query}).encode(),
                  {'Authorization':'Bearer '+os.environ['GH_TOKEN'],'Content-Type':'application/json'})
    with urlopen(req, timeout=30) as response:
        result = json.load(response)
    if result.get('errors'):
        raise RuntimeError([e['message'] for e in result['errors']])
    user = result['data']['user']
    langs = Counter()
    for repo in user['repositories']['nodes']:
        for edge in repo['languages']['edges']:
            langs[edge['node']['name']] += edge['size']
    tag = 'PUBLIC REPOSITORIES'

for excluded in ('Jupyter Notebook', 'HTML'):
    langs.pop(excluded, None)
total = sum(langs.values())
if not total:
    raise ValueError('No eligible language bytes returned')
names = ['Rust', 'Python', 'Shell']
counts = [langs[name] for name in names]
counts.append(total - sum(counts))
start('02   Language mix by bytes', tag, 125)
x = 30
for i, (name, count, color) in enumerate(zip(names + ['Others'], counts,
                                           [purple, cyan, '#3fb950', '#9198a1'])):
    width = 840 * count / total
    if count:
        line(x, 65, x + width, 65, color, 12)
    x += width
    pos = 30 + 215*i
    line(pos, 100, pos+12, 100, color, 12)
    pct = 100 * count / total
    value = '<0.1%' if 0 < pct < 0.1 else f'{pct:.1f}%'
    label(pos+22, 106, f'{name} {value}', ink, 18)
save('observations')

if not preview:
    readme = Path('README.md')
    left, tail = readme.read_text().split('<!-- live:start -->')
    _, right = tail.split('<!-- live:end -->')
    body = """![Language mix by bytes for Rust, Python, Shell and Others](assets/observations.svg)

*Fig. 2. Up to 100 recently pushed public, non-fork repositories. Notebook and HTML bytes excluded.*

The null hypothesis remains in excellent health."""
    right = right.replace('Fig. 4. We increased', 'Fig. 3. We increased')
    readme.write_text(left + '<!-- live:start -->\n' + body + '\n<!-- live:end -->' + right)
