"""Run from repository root. --preview uses deterministic sample data."""
import json, math, os, random, sys
from collections import Counter
from html import escape
from pathlib import Path
from urllib.request import Request, urlopen

preview = '--preview' in sys.argv
purple, cyan, red, ink, grid = '#bb9af7','#7dcfff','#ff879e','#dbe4ff','#34425e'
rng = random.Random(12)
def start(title, tag, height):
    global parts
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="900" height="{height}" viewBox="0 0 900 {height}" font-family="JetBrains Mono,monospace" font-size="16"><rect width="900" height="100%" rx="14" fill="#171c2c"/>']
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

start('04   Estimated edge · 95% confidence interval','ILLUSTRATIVE',155)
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
    langs = Counter(Rust=51,Python=29,Lua=12,Other=8)
    days = [rng.randrange(25) for _ in range(84)]
    tag = 'SAMPLE DATA'
else:
    query = """{user(login:"flowdrivenml"){
      repositories(first:100,ownerAffiliations:[OWNER],privacy:PUBLIC,isFork:false,orderBy:{field:PUSHED_AT,direction:DESC}){
        nodes{languages(first:50,orderBy:{field:SIZE,direction:DESC}){edges{size node{name}}}}}
      contributionsCollection{contributionCalendar{weeks{contributionDays{date contributionCount}}}}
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
    calendar = user['contributionsCollection']['contributionCalendar']
    history = [d for w in calendar['weeks'] for d in w['contributionDays']]
    days = [d['contributionCount'] for d in history[-85:-1]]
    tag = history[-2]['date']
    if not langs or len(days)!=84:
        raise ValueError('Incomplete GitHub data')

start('02   Language mix by bytes',tag,470)
rows = langs.most_common(4)
rest = sum(langs.values())-sum(n for _,n in rows)
if rest:
    rows.append(('Other',rest))
for i,(name,count) in enumerate(rows):
    y = 74+i*32
    pct = count/sum(langs.values())
    label(30,y+5,name[:18])
    line(228,y,765,y,grid,10)
    line(228,y,228+537*pct,y,[purple,cyan,'#9ece6a','#e0af68',red][i],10)
    label(868,y+5,f'{pct:.1%}',ink,16,'end')
label(30,267,'03   Research intensity',ink,20)
label(870,267,'Daily contributions · 12 weeks',cyan,15,'end')
scale = 110/max(1,max(days))
line(30,406,870,406)
for i in range(12):
    week = days[i*7:i*7+7]
    x = 65+i*70
    c = cyan if week[-1]>=week[0] else purple
    line(x,406-max(week)*scale,x,406-min(week)*scale,c,2)
    a,b = sorted([406-week[0]*scale,406-week[-1]*scale])
    line(x,a,x,max(a+2,b),c,17)
    label(x,436,sum(week),ink,14,'middle')
label(450,457,'Weekly totals · oldest to newest',ink,13,'middle')
save('observations')
if not preview:
    readme = Path('README.md')
    s = readme.read_text()
    left,tail = s.split('<!-- live:start -->')
    _,right = tail.split('<!-- live:end -->')
    body = f"""![Language distribution and weekly contribution candles](assets/observations.svg)

*Figs. 2–3. Public non-fork repositories, up to 100 most recently pushed. Each candle spans the weekly low and high daily contribution counts. The body connects the first and last day. Cyan indicates a flat or rising count.*

**{sum(days):,} contributions in 12 weeks.** The null hypothesis remains in excellent health."""
    readme.write_text(left+'<!-- live:start -->\n'+body+'\n<!-- live:end -->'+right)
