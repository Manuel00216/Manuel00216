"""Builds the animated GitHub activity card shown in the profile README.

Usage: GITHUB_TOKEN=... python card.py <github-user> <output.svg>
"""
import base64
import datetime as dt
import json
import os
import sys
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
Y, G, W, T = '#eeff1f', '#a3a3a3', '#fafafa', 10


def fetch(user):
    query = ('query($u:String!){user(login:$u){contributionsCollection{contributionCalendar'
             '{weeks{contributionDays{date contributionCount}}}}}}')
    req = urllib.request.Request(
        'https://api.github.com/graphql',
        json.dumps({'query': query, 'variables': {'u': user}}).encode(),
        {'Authorization': 'bearer ' + os.environ['GITHUB_TOKEN']})
    with urllib.request.urlopen(req, timeout=30) as res:
        weeks = json.load(res)['data']['user']['contributionsCollection']['contributionCalendar']['weeks']
    return {d['date']: d['contributionCount'] for w in weeks for d in w['contributionDays']}


source, out = sys.argv[1], sys.argv[2]
D = json.load(open(source)) if source.endswith('.json') else fetch(source)
D = dict(sorted(D.items()))
tot, act = sum(D.values()), sum(v > 0 for v in D.values())
if not tot:
    sys.exit('No contributions returned, keeping the current card.')
best = run = 0
end = None
for k, v in D.items():
    run = run + 1 if v else 0
    if run > best:
        best, end = run, k
F = ''.join(
    f"@font-face{{font-family:G;font-weight:{n};src:url(data:font/woff2;base64,"
    f"{base64.b64encode(open(f'{HERE}/{f}.woff2', 'rb').read()).decode()}) format('woff2')}}"
    for n, f in ((700, 'Bold'), (600, 'SemiBold')))


class C:
    def __init__(s): s.css=[F+'text{font-family:G,"Segoe UI",Helvetica,Arial,sans-serif}'];s.o=[];s.n=0
    def t(s,x,y,t,z,c=W,w=600,a='start',cls='',st=''): s.o.append(f'<text class="{cls}" style="{st}" x="{x}" y="{y}" font-size="{z}" font-weight="{w}" fill="{c}" text-anchor="{a}">{t}</text>')
    def num(s,x,y,text,size,color,mid=False):
        cell=size*.6;lh=size*1.2;w=sum(cell if c.isdigit() else size*.26 for c in text);cx=x-w/2 if mid else x
        for i,ch in enumerate(text):
            if not ch.isdigit(): s.t(cx+size*.13,y,ch,size,color,700,'middle');cx+=size*.26;continue
            s.n+=1;c=f'd{s.n}';st=10+int(ch)
            s.css.append(f'.{c}{{transform:translateY({-st*lh:.1f}px);animation:{c} {T}s infinite cubic-bezier(.2,.7,.2,1)}}@keyframes {c}{{0%{{transform:translateY(0)}}{16+i*2}%,100%{{transform:translateY({-st*lh:.1f}px)}}}}')
            s.o.append(f'<clipPath id="{c}"><rect x="{cx-4:.1f}" y="{y-size*.86:.1f}" width="{cell+8:.1f}" height="{size*1.02:.1f}"/></clipPath><g clip-path="url(#{c})"><g class="{c}" font-size="{size}" font-weight="700" fill="{color}" text-anchor="middle">'+''.join(f'<text x="{cx+cell/2:.1f}" y="{y+j*lh:.1f}">{j%10}</text>' for j in range(st+1))+'</g></g>');cx+=cell
    def save(s,f,h): open(f,'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1600 {h}" role="img" aria-labelledby="t"><title id="t">GitHub activity: {tot:,} contributions in the last year, {act} active days, longest streak {best} days</title><style>{"".join(s.css)}@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style><rect width="1600" height="{h}" rx="24" fill="#111"/>{"".join(s.o)}</svg>')

c=C();R=[(40,480),(560,480),(1080,480)]
for x,w in R: c.o.append(f'<rect x="{x}" y="40" width="{w}" height="380" rx="20" fill="#181818" stroke="#2c2c2c" stroke-width="2"/>')
mon={}
for k,v in D.items(): mon[k[:7]]=mon.get(k[:7],0)+v
bm=max(mon,key=mon.get);bl=dt.date.fromisoformat(bm+'-01').strftime('%B')
c.num(280,212,f'{tot:,}',112,W,True);c.t(280,268,'contributions',30,W,600,'middle');c.t(280,308,'in the last year',25,G,600,'middle');c.t(280,376,f'Best month: {bl}, {mon[bm]}',25,Y,600,'middle')
r=108;L=2*3.14159265*r;pc=act/len(D);cx,cy=800,190
c.css.append(f'.g{{stroke-dashoffset:{L*(1-pc):.1f};animation:g {T}s infinite cubic-bezier(.3,.7,.2,1)}}@keyframes g{{0%{{stroke-dashoffset:{L:.1f}}}22%,100%{{stroke-dashoffset:{L*(1-pc):.1f}}}}}')
c.o.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="#333" stroke-width="18"/><circle class="g" cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{Y}" stroke-width="18" stroke-linecap="round" stroke-dasharray="{L:.1f}" transform="rotate(-90 {cx} {cy})"/>')
c.num(cx,cy+24,str(act),72,W,True);c.t(cx,350,'active days',30,W,600,'middle');c.t(cx,388,f'{pc*100:.0f}% of the last year',25,G,600,'middle')
c.num(1320,154,str(best),112,Y,True);c.t(1320,206,'day longest streak',30,W,600,'middle')
c.css.append(f'.s{{animation:s {T}s infinite both}}@keyframes s{{0%{{fill:#333}}4%,100%{{fill:{Y}}}}}')
cols=13 if best<=26 else 20;sz,gp=(24,8) if best<=26 else (15,5);w=cols*(sz+gp)-gp
for j in range(min(best,80)): c.o.append(f'<rect class="s" style="animation-delay:{.3+j*.07:.2f}s" x="{1320-w/2+(j%cols)*(sz+gp):.0f}" y="{250+(j//cols)*(sz+gp)}" width="{sz}" height="{sz}" rx="6" fill="{Y}"/>')
e=dt.date.fromisoformat(end);b0=e-dt.timedelta(best-1);c.t(1320,376,f'{b0:%b} {b0.day} to {e:%b} {e.day}',25,G,600,'middle')
c.save(out,460)
print(tot,act,best)
