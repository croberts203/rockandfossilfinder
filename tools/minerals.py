#!/usr/bin/env python3
"""Adds worked-out, useful facts to every A to Z page in minerals/ and builds browse pages.
On each page, between <!--EXTRA--> marks after the facts: what the hardness means in practice, care notes
for lead, arsenic, mercury and uranium minerals, and a table that says how it differs from similar minerals.
Also builds minerals/browse/group-<group>/ and minerals/browse/<element>/, and links them.
Everything is computed from the facts already on the pages. Run: python3 tools/minerals.py . Safe to run twice."""
import re,os,html,shutil,collections
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));D='https://rockandfossilfinder.com/'
e=lambda s:html.escape(s,False)
slug=lambda s:re.sub(r'[^a-z0-9]+','-',s.lower().translate(str.maketrans('äöüåéèáíóø','aouaeeaioo'))).strip('-')
EL=dict(Ag='Silver',Al='Aluminum',As='Arsenic',Au='Gold',B='Boron',Ba='Barium',Be='Beryllium',Bi='Bismuth',C='Carbon',Ca='Calcium',Cd='Cadmium',Ce='Cerium',Cl='Chlorine',Co='Cobalt',Cr='Chromium',Cs='Cesium',Cu='Copper',F='Fluorine',Fe='Iron',Hg='Mercury',K='Potassium',La='Lanthanum',Li='Lithium',Mg='Magnesium',Mn='Manganese',Mo='Molybdenum',N='Nitrogen',Na='Sodium',Nb='Niobium',Nd='Neodymium',Ni='Nickel',P='Phosphorus',Pb='Lead',Pd='Palladium',Pt='Platinum',S='Sulfur',Sb='Antimony',Se='Selenium',Sn='Tin',Sr='Strontium',Ta='Tantalum',Te='Tellurium',Th='Thorium',Ti='Titanium',Tl='Thallium',U='Uranium',V='Vanadium',W='Tungsten',Y='Yttrium',Zn='Zinc',Zr='Zirconium',H='Hydrogen',O='Oxygen',Si='Silicon',Ge='Germanium',Ga='Gallium',In='Indium',Re='Rhenium',Rb='Rubidium',Sc='Scandium',Hf='Hafnium',Yb='Ytterbium',Gd='Gadolinium',Sm='Samarium',Dy='Dysprosium',Er='Erbium',Os='Osmium',Ir='Iridium',Ru='Ruthenium',Rh='Rhodium',Br='Bromine',I='Iodine')
CARE={'U':'uranium, so it is radioactive. Keep it in a labeled box away from living areas and food, wash your hands after touching it, and never cut or crush it','Th':'thorium, so it is radioactive. Keep it in a labeled box away from living areas and food, wash your hands after touching it, and never cut or crush it','Hg':'mercury. Keep it away from heat, children and food, and wash your hands after touching it','Tl':'thallium, which is very poisonous. Do not handle it with bare hands','As':'arsenic. Wash your hands after touching it, and never cut, heat or crush it','Pb':'lead. Wash your hands after touching it, keep it from children and food, and never cut or heat it','Cd':'cadmium. Wash your hands after touching it, and never cut, heat or crush it'}
MEMBERS={'Tourmaline group':['schorl','dravite','elbaite'],'Garnet group':['almandine','pyrope','spessartine','grossular','andradite','uvarovite'],
 'Feldspar':['orthoclase','microcline','albite','anorthite'],'Pyrite group':['pyrite'],'Epidote group':['epidote'],'Sphalerite group':['sphalerite'],'Zeolite':['stilbite', 'natrolite', 'analcime', 'scolecite', 'mesolite', 'laumontite'],'Mica':['muscovite', 'biotite', 'lepidolite', 'phlogopite'],'Apatite group':['apatite'],'Olivine group':['olivine', 'fayalite'],'Oxyspinel group':['magnetite', 'spinel'],'Hematite group':['hematite']}
def strip(s): return re.sub(r'\n?<!--EXTRA-->.*?<!--/EXTRA-->','',s,flags=re.S)
def load(base):
    M={}
    for d in sorted(os.listdir(f'{R}/{base}')):
        p=f'{R}/{base}/{d}/index.html'
        if not os.path.isfile(p): continue
        raw=open(p,encoding='utf-8').read()
        if 'http-equiv="refresh"' in raw: continue
        s=strip(raw);m=re.search(r'<h1>(.*?)</h1>',s);fm=re.search(r'<dt>Formula</dt><dd>(.*?)</dd>',s)
        if not m or not fm: continue
        dl={html.unescape(a):html.unescape(re.sub('<[^>]+>','',b)) for a,b in re.findall(r'<dt>(.*?)</dt><dd>(.*?)</dd>',s)}
        f=html.unescape(re.sub('<[^>]+>','',fm[1]))
        h=re.match(r'([\d.]+)(?: to ([\d.]+))?$',dl.get('Mohs hardness',''))
        col=dl.get('Colors','')
        M[f'{base}/{d}']=dict(path=f'{base}/{d}',name=html.unescape(m[1]),dl=dl,fh=fm[1],el={x for x in re.findall(r'[A-Z][a-z]?',f) if x in EL},
            h=(float(h[1]),float(h[2] or h[1])) if h else None,col=col,base=colors(col),sys=dl.get('Crystal system',''),lus=dl.get('Luster',''),cls=dl.get('Chemical class',''),
            links=[f'{a}/{b}' for a,b in re.findall(r'href="\.\./\.\./(guide|minerals)/([^/"]+)/"',s)],src=s,raw=raw,img='<div class="gal">' in s or '<figure' in s)
    return M
BASE='white colorless gray black brown red orange yellow green blue purple violet pink silver gold bronze'.split()
def colors(c):
    c=c.lower();r=set()
    for b in BASE:
        if re.search(rf'\b{b}\b|\b{b}ish\b',c): r.add({'violet':'purple'}.get(b,b))
    return r
def sect(s,pat): # links inside a heading's list
    m=re.search(pat+r'</h2><ul class="near">(.*?)</ul>',s,re.S)
    return [f'{a}/{b}' for a,b in re.findall(r'href="\.\./\.\./(guide|minerals)/([^/"]+)/"',m[1])] if m else []
def hnote(m):
    if not m['h']: return ''
    lo,hi=m['h'];n=e(m['name']);a=(lo+hi)/2
    if hi<=2.5: t='A fingernail can scratch it or come close, so wrap it in soft paper and never brush it hard.'
    elif hi<=3.5: t='A copper coin is about as hard, and a steel knife scratches it easily.'
    elif hi<5.5: t='A steel knife scratches it, and it will not scratch window glass.'
    elif lo<6: t='It is close to window glass and a steel knife, so a scratch test against either can go both ways.'
    elif hi<7: t='It can scratch window glass, and quartz can scratch it.'
    else: t='It scratches window glass with ease, and a steel knife will not mark it.'
    return t
def heavy(m):
    g=m['dl'].get('Specific gravity','');x=re.match(r'([\d.]+)',g)
    if not x: return ''
    g=float(x[1]);r=g/2.65
    return 'It feels light beside quartz of the same size.' if r<.87 else '' if r<1.15 else f'A piece weighs about {r:.1f} times as much as quartz of the same size.'
def differs(a,b):
    o=[]
    if a['h'] and b['h']:
        d=sum(b['h'])/2-sum(a['h'])/2
        if abs(d)>=.75: o.append(('much ' if abs(d)>=2 else '')+('harder' if d>0 else 'softer'))
    if a['base'] and b['base']:
        x=b['base']-a['base'];common=a['base']&b['base']
        if not common: o.append('a different color')
        elif x: o.append('can also be '+' or '.join(sorted(x)[:2]))
    if a['lus'] and b['lus'] and ('Metallic' in a['lus'])!=('Metallic' in b['lus']): o.append('metallic shine' if 'Metallic' in b['lus'] else 'no metallic shine')
    if a['sys'] and b['sys'] and a['sys'].split()[0]!=b['sys'].split()[0] and len(o)<3: o.append(b['sys'].split(' (')[0].lower()+' crystals')
    s=', '.join(o[:3]);return s[0].upper()+s[1:] if s else 'Very close. A lab test is the sure way'
CSS='<style>.cmp{border-collapse:collapse;width:100%;min-width:560px}.cmp th,.cmp td{text-align:left;vertical-align:top;padding:8px 10px;border-bottom:1px solid var(--line)}</style>'
W='<div style="overflow-x:auto">'
def main():
    M=load('minerals');A=dict(M);A.update({k:v for k,v in load('guide').items() if v['dl'].get('Crystal system') or v['h']})
    GR=collections.defaultdict(set)
    for k,m in M.items():
        g=m['dl'].get('Mineral group')
        if g:
            GR[g].add(k);GR[g].update(x for x in sect(m['src'],r'<h2>Others in the [^<]*') if x in A)
    for g,names in MEMBERS.items():
        for x in names:
            if 'guide/'+x in A: GR[g].add('guide/'+x)
            else: print('no formula on guide page, left out of',g+':',x)
    gof=collections.defaultdict(list)
    for g,x in GR.items():
        for k in x: gof[k].append(g)
    GP={g:GR[g] for g in sorted(GR) if len(GR[g])>=6}
    ELM=collections.defaultdict(set)
    for k,m in A.items():
        for x in m['el']: ELM[x].add(k)
    EP={x:ELM[x] for x in sorted(ELM) for v in [ELM[x]] if 20<=len(v)<=900 and x not in('O','H','Si')}
    gs={g:slug(g) for g in GP};assert len(set(gs.values()))==len(gs)
    n=t=c=0
    for k,m in M.items():
        out=''
        hn=' '.join(x for x in(hnote(m),heavy(m)) if x)
        if hn: out+=f'<h2>What the numbers mean in your hand</h2><p>{hn}</p>'
        care=[CARE[x] for x in('U','Th','Hg','Tl','As','Pb','Cd') if x in m['el']][:2]
        if care and 'class="warn"' not in m['src']: c+=1;out+='<p class="warn"><b>Care:</b> '+' '.join(f'It {"also " if i else ""}contains {x}.' for i,x in enumerate(care))+'</p>'
        # similar minerals: same group first, then same elements, best matches by color and hardness
        cand=set()
        for g in gof.get(k,[]): cand|=GR[g]
        same=sect(m['src'],r'<h2>Made of the same elements')
        cand=(cand|{x for x in same if x in A})-{k}
        if m['h'] or m['base']:
            if len(cand)<4 and m['el']:
                cand|={x for x in set.intersection(*[ELM[y] for y in m['el']]) if x!=k and len(A[x]['el']-m['el'])<=1 and A[x]['cls']==m['cls']}
            def score(x):
                b=A[x];s=3*(x.startswith('guide/'))+2*(bool(set(gof.get(x,[]))&set(gof.get(k,[]))))+(x in same)
                s+=len(m['base']&b['base'])+(1.5 if b['h'] else 0)+(1 if b['base'] else 0)
                return (-s,b['name'])
            pick=[x for x in sorted(cand,key=score) if A[x]['h'] or A[x]['base']][:5]
            if len(pick)>=2:
                t+=1
                row=lambda b,nm,last:f'<tr><td>{nm}</td><td>{last}</td><td>{e(b["dl"].get("Mohs hardness","Not recorded"))}</td><td>{e(b["col"] or "Not recorded")}</td></tr>'
                out+=CSS+f'<h2>{e(m["name"])} beside similar minerals</h2>{W}<table class="cmp"><thead><tr><th>Mineral</th><th>How it differs</th><th>Mohs hardness</th><th>Colors</th></tr></thead><tbody>'+row(m,f'<b>{e(m["name"])}</b>','')
                out+=''.join(row(A[x],f'<a href="../../{x}/">{e(A[x]["name"])}</a>',e(differs(m,A[x]))) for x in pick)+'</tbody></table></div>'
        links=[f'<li><a href="../browse/group-{gs[g]}/">{e(g)}</a></li>' for g in gof.get(k,[]) if g in gs]+[f'<li><a href="../browse/{EL[x].lower()}/">{EL[x]} minerals</a></li>' for x in sorted(m['el'],key=lambda x:(len(ELM[x]),x)) if x in EP][:5]
        if links: out+='<h2>Browse more like it</h2><ul class="near">'+''.join(links)+'</ul>'
        s=m['src']
        if out: n+=1;i=s.index('</dl>')+5;s=s[:i]+'<!--EXTRA-->'+out+'<!--/EXTRA-->'+s[i:]
        if s!=m['raw']: open(f'{R}/{k}/index.html','w',encoding='utf-8').write(s)
    # browse pages
    shutil.rmtree(f'{R}/minerals/browse',ignore_errors=True)
    T=open(R+'/minerals/index.html',encoding='utf-8').read();up=lambda s,k:s.replace('="../','="'+'../'*k)
    HDR=up(re.search(r'<header>.*?</header>',T,re.S)[0],3);FT=up(re.search(r'<footer>.*?</footer>',T,re.S)[0],3);HD=up(T[T.index('<link rel="icon"'):T.index('</head>')],3);HD=re.sub(r'<script type="application/ld\+json">.*?</script>','',HD,flags=re.S)
    urls=[]
    def page(d,s,ti,h1,lead,keys,extra,lst):
        urls.append(f'minerals/{d}/{s}/')
        ks=sorted(keys,key=lambda x:A[x]['name'].lower());rows=''
        for x in ks:
            b=A[x];rows+=f'<tr><td><a href="../../../{x}/">{e(b["name"])}</a></td><td>{b["fh"]}</td><td>{e(b["dl"].get("Mohs hardness",""))}</td><td>{e(b["col"])}</td></tr>'
        desc=e(html.unescape(re.sub('<[^>]+>','',lead))).replace('"','&quot;')
        body=f'<p class="small"><a href="../../">All minerals A to Z</a></p><h1>{h1}</h1><p class="lead">{lead}</p>{extra}{CSS}<h2>All {len(ks)}</h2>{W}<table class="cmp"><thead><tr><th>Mineral</th><th>Formula</th><th>Mohs hardness</th><th>Colors</th></tr></thead><tbody>{rows}</tbody></table></div><p class="small mute">A blank means the property is not recorded in our sources.</p>{lst}'
        os.makedirs(f'{R}/minerals/{d}/{s}',exist_ok=True)
        open(f'{R}/minerals/{d}/{s}/index.html','w',encoding='utf-8').write(f'<!DOCTYPE html>\n<html lang="en"><head><meta charset="utf-8"><title>{ti} | Rock and Fossil Finder</title><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="description" content="{desc}"><link rel="canonical" href="{D}minerals/{d}/{s}/"><meta property="og:title" content="{ti}"><meta property="og:description" content="{desc}"><meta property="og:url" content="{D}minerals/{d}/{s}/">{HD}</head><body>{HDR}<main>{body}</main>{FT}</body></html>')
    def facts(keys):
        keys=sorted(keys)
        H=[A[x] for x in keys if A[x]['h']];C=collections.Counter(y for x in keys for y in sorted(A[x]['base']));o=[]
        if len(H)>=3:
            a=min(H,key=lambda b:(b['h'][0],b['name']));z=max(H,key=lambda b:(b['h'][1],b['name']))
            if a['h'][0]<z['h'][1] and a is z: o.append(f'Recorded hardness runs from {a["h"][0]:g} to {z["h"][1]:g}.')
            elif a['h'][0]<z['h'][1]: o.append(f'Recorded hardness runs from {a["h"][0]:g} ({e(a["name"])}) to {z["h"][1]:g} ({e(z["name"])}).')
        if sum(C.values())>=6: o.append(f'The colors recorded most often are {C.most_common(3)[0][0]}, {C.most_common(3)[1][0]}'+(f' and {C.most_common(3)[2][0]}.' if len(C)>2 else '.'))
        return ' '.join(o)
    def best(keys):
        k=[x for x in sorted(keys,key=lambda x:A[x]['name']) if x.startswith('guide/')]
        return '<h2>With full guide pages</h2><p>These pages have photos and more on how to identify each one.</p><ul class="near">'+''.join(f'<li><a href="../../../{x}/">{e(A[x]["name"])}</a></li>' for x in k)+'</ul>' if k else ''
    for g,x in GP.items():
        nm=g if 'group' in g else g+' family';cl=collections.Counter(A[y]['cls'] for y in sorted(x) if A[y]['cls']).most_common(1)
        page('browse','group-'+gs[g],f'{e(nm)}: list of minerals and properties',e(nm),f'{len(x)} related minerals in the {e(nm[0].lower()+nm[1:])}, with their formulas, hardness and colors. {facts(x)}',x,best(x)+(f'<p>Most are in the {cl[0][0].lower()} class.</p>' if cl else ''),'')
    for x,v in EP.items():
        nm=EL[x];cl=collections.Counter(A[y]['cls'] for y in sorted(v) if A[y]['cls']).most_common(3)
        w=f'<p class="warn"><b>Care:</b> These contain {CARE[x]}.</p>'.replace('so it is radioactive. Keep it','so they are radioactive. Keep them').replace('touching it','touching them').replace('crush it','crush them').replace('Keep it','Keep them').replace('keep it','keep them').replace('heat it','heat them').replace('handle it','handle them') if x in CARE else ''
        page('browse',nm.lower(),f'{nm} minerals: list of {len(v)} with formulas',f'{nm} minerals',f'{len(v)} minerals with {nm.lower()} ({x}) in their formula. {facts(v)}',v,best(v)+w+'<p>The largest classes here are '+', '.join(f'{a.lower()} ({b})' for a,b in cl)+'.</p>','')
    # links on minerals/index.html and sitemap
    s=re.sub(r'<!--BROWSE-->.*?<!--/BROWSE-->','',T,flags=re.S);i=s.index('<h2>By chemical class</h2>')
    b='<h2>By element</h2><ul class="near">'+''.join(f'<li><a href="browse/{EL[x].lower()}/">{EL[x]} ({len(EP[x])})</a></li>' for x in sorted(EP,key=lambda x:EL[x]))+'</ul><h2>By group</h2><ul class="az">'+''.join(f'<li><a href="browse/group-{gs[g]}/">{e(g)} ({len(GP[g])})</a></li>' for g in sorted(GP))+'</ul>'
    open(R+'/minerals/index.html','w',encoding='utf-8').write(s[:i]+'<!--BROWSE-->'+b+'<!--/BROWSE-->'+s[i:])
    sm=open(R+'/sitemap.xml').read();sm=re.sub(rf'<url><loc>{re.escape(D)}minerals/(?:browse|group|element)/[^<]*</loc></url>\n?','',sm)
    open(R+'/sitemap.xml','w').write(sm.replace('</urlset>',''.join(f'<url><loc>{D}{u}</loc></url>\n' for u in urls)+'</urlset>'))
    print(len(M),'pages,',n,'enriched,',t,'tables,',c,'care notes,',len(GP),'groups,',len(EP),'elements')
main()
