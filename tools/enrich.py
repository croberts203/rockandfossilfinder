#!/usr/bin/env python3
"""Adds two blocks to guide/<slug>/index.html, between the EXTRA comments, above "Open in the app":
1. a side-by-side test table with the minerals under "Compare with" (numbers from data/guide.json)
2. hand-written home tests and questions for the most searched entries (MORE below)
Run again after guide.json or MORE changes: python3 tools/enrich.py . Safe to run twice."""
import json,re,os,html
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
G=json.load(open(R+'/data/guide.json')); N={x['name'].lower():x for x in G}
e=lambda s:html.escape(str(s),False)
def hard(x):
    h=x.get('h')
    if not h: return ''
    f=lambda v:f'{v:g}'
    return f(h[0]) if h[0]==h[1] else f'{f(h[0])} to {f(h[1])}'
# slug: (tests, [(question, answer)])
MORE={
'quartz':(['Try to scratch ordinary glass with a sharp edge. Quartz does it easily.','Look for curved, shell-like breaks. Quartz has no flat cleavage faces.','Put a drop of vinegar on it. Quartz does nothing, while powdered calcite fizzes.'],
 [('Are amethyst and citrine quartz?','Yes. Amethyst is purple quartz and citrine is yellow quartz. Much of the citrine sold in shops is amethyst that has been heated.'),('Is my clear stone quartz or glass?','Glass often has round bubbles and is softer. Quartz will scratch it, and a natural crystal has flat faces with fine lines running across them.')]),
'pyrite':(['Rub it on unglazed white tile. Pyrite leaves a greenish black streak, and gold leaves a yellow one.','Press a small edge with a steel pin. Pyrite chips or powders, and gold dents.','Try it on glass. Pyrite can scratch glass, and gold cannot.'],
 [('How do I tell pyrite from gold?','Pyrite is hard, brittle and often forms cubes with fine lines on the faces. Gold is soft, much heavier for its size, and bends instead of breaking.'),('Is pyrite worth anything?','Most pieces are inexpensive. Sharp, undamaged crystals and clusters on matrix are what collectors pay more for.'),('Why is my pyrite crumbling?','Some pyrite reacts with moisture in the air. Keep it dry, and keep a crumbling piece away from your other specimens and labels.')]),
'gold':(['Rub it on unglazed white tile. Gold leaves a yellow streak.','Press it gently with a steel pin. Gold dents and bends, while lookalikes crumble or flake.','Tilt it in and out of the sun. Gold keeps the same color, while mica and pyrite flash on and off.'],
 [('What is most often mistaken for gold?','Pyrite, chalcopyrite and weathered mica. The first two leave a dark streak, and mica is light enough to swirl in a pan.'),('Can I keep gold that I find?','It depends on who owns the land and the mineral rights. Ask first, and check for mining claims on public land.')]),
'calcite':(['Scrape a little powder and add a drop of vinegar. Calcite fizzes.','Scratch it with a copper coin or a steel nail. Calcite is soft enough for the nail to mark easily.','Lay a clear piece over printed words. You will see them doubled.'],
 [('How do I tell calcite from quartz?','Calcite is much softer, fizzes in weak acid and breaks into leaning boxes. Quartz scratches glass and breaks in curves.'),('Does calcite glow under ultraviolet light?','Some does, often in red, orange or pink. It depends on traces of other elements, so plenty of calcite does not glow.')]),
'obsidian':(['Look at a broken edge. Obsidian shows smooth, curved ripples.','Hold a thin edge up to a bright light. Many pieces look smoky and let some light through.','Search for round bubbles. Lots of them point to slag or man-made glass.'],
 [('Is obsidian a mineral?','No. It is natural volcanic glass, with no crystal structure, so it is classed as a rock.'),('Is it safe to handle?','Handle broken pieces with care, because the edges can be extremely sharp. Wear eye protection if you ever strike it.')]),
'opal':(['Feel the weight. Opal is light for its size compared with quartz.','Turn it under a lamp. Precious opal flashes different colors as it moves.','Look at the edge of a set stone. A straight line between layers can mean a doublet, a thin opal glued to a backing.'],
 [('Does opal need water?','Opal holds some water inside. Sudden heat or very dry storage can crack some stones, so keep it away from both.'),('What is common opal?','Opal with no flashes of color. It is much more plentiful than precious opal.')]),
'turquoise':(['Look closely at the dark lines. In dyed stones they often hold extra color.','Check a chip or drill hole. Dyed howlite is white inside.','Feel the surface. Plastic imitations are light and warm to the touch.'],
 [('Why is some turquoise green?','Iron tends to shift it toward green, while copper gives the blue.'),('What does stabilized mean?','Soft turquoise has been filled with resin to harden it. This is common, and a seller should tell you.')]),
'fluorite':(['Scratch it with a steel nail. Fluorite marks, and quartz does not.','Try it on glass. Fluorite will not scratch it.','Look for flat, angled breaks. Fluorite splits in four directions and can leave eight-sided pieces.'],
 [('Does fluorite always glow?','No. Many pieces glow blue or violet under ultraviolet light, but some do not. The word fluorescence comes from this mineral.'),('Can I wear it as jewelry?','It is soft and splits easily, so it suits earrings or pendants better than rings.')]),
'galena':(['Lift it. Galena feels surprisingly heavy, close to three times the weight of the same size piece of quartz.','Look for bright silver cubes and stair-step breaks.','Rub it on unglazed tile for a lead-gray streak.'],
 [('Is galena safe to keep?','It is a lead ore. Keep it away from children and food, wash your hands after handling it, and never cut, grind or heat it.'),('Does galena contain silver?','Some does, and it has long been mined as a silver ore. You cannot tell by looking.')]),
'hematite':(['Rub it on unglazed white tile. A red-brown streak is the best single clue.','Hold a magnet near it. Hematite is weakly magnetic at most.','Compare the weight. It is about twice as heavy as most ordinary rocks of the same size.'],
 [('Why can hematite be silver or red?','Shiny crystals look silver to black, and fine-grained hematite looks earthy red. Both leave the same red-brown streak.'),('Are magnetic hematite beads real hematite?','Strongly magnetic beads sold as hematite are usually a man-made magnetic material.')]),
'magnetite':(['Hold a magnet on a string beside it. Magnetite pulls it strongly.','Rub it on unglazed tile. The streak is black, while hematite leaves red-brown.','Drag a wrapped magnet through dark beach sand. The black grains that stick are often magnetite.'],
 [('What is lodestone?','Magnetite that is naturally magnetized, so it picks up small bits of iron by itself.'),('Could it be a meteorite?','Most black magnetic stones are magnetite or slag. Magnetite leaves a black streak, and a fresh stony meteorite usually leaves little or none.')]),
'malachite':(['Look for bands in light and dark green. Dyed or plastic copies often have bands that are too even.','Check the weight. Real malachite is heavy and cool to the touch.','Look for blue patches. Malachite and blue azurite often grow together.'],
 [('Can I clean malachite with vinegar?','No. Acid eats into it. Use a soft cloth, with plain water and mild soap if needed, and dry it well.'),('Is malachite dangerous?','Handling a polished piece is fine. Dust from cutting or sanding contains copper and should not be breathed.')]),
'copper':(['Scratch a hidden spot. Fresh copper shows a bright orange-red metal.','Bend a thin edge. Native copper bends without snapping.','Look for a green or brown coating, which forms as copper weathers.'],
 [('Is it natural copper or scrap?','Native copper often has branching shapes, bits of host rock attached or crystal faces. Smooth drips, wire and sheet point to melted scrap.'),('Where is native copper found in the United States?','Michigan’s Keweenaw Peninsula is the best-known source.')]),
'topaz':(['Scratch quartz with it. Topaz is harder and leaves a mark.','Look for one perfectly flat break across the crystal.','Compare the weight. Topaz feels heavier than a quartz of the same size.'],
 [('Is blue topaz natural?','Natural blue topaz is rare and pale. Most of the blue topaz in shops is colorless topaz that has been treated.'),('What is smoky topaz?','Usually smoky quartz sold under an old trade name.')]),
'labradorite':(['Tilt it slowly under one light. The blue, green or gold flash appears and vanishes at certain angles.','Look for fine, straight parallel lines on a flat face.','Check for two flat breaks that meet at close to a right angle.'],
 [('What makes it flash?','Very thin layers inside the stone bend and split the light. The effect is called labradorescence.'),('Is it the same as rainbow moonstone?','Rainbow moonstone is usually a pale variety of labradorite, and not true moonstone.')]),
'amber':(['Feel it. Amber is light and warm, while glass and stone feel cold.','Stir plenty of salt into warm water. Amber floats in very salty water, and many plastics sink. Rinse it afterward.','Rub it on wool. Amber picks up bits of paper.'],
 [('What is copal?','Tree resin that is much younger than amber. It gets sticky sooner with heat or solvents.'),('Are insects in amber always real?','No. A large, perfect insect sitting in the middle of a cheap piece is a common sign of a fake.')]),
'geode':(['Look for a rounded, bumpy rock that differs from the rock around it.','Lift it. A hollow geode feels light for its size.','Shake it beside your ear. Loose crystals sometimes rattle.'],
 [('How do I open a geode safely?','Wear eye protection and gloves, and keep other people back. Score a line around the middle with a chisel, tapping lightly and turning it, until it splits. A rock shop can saw it for you.'),('What is the difference between a geode and a nodule?','A geode has a hollow space, usually lined with crystals. A nodule is solid all the way through.')]),
'petrified-wood':(['Try it on glass. Most petrified wood has turned to quartz and will scratch it.','Look for growth rings, bark texture or long grain.','Lift it. It is far heavier than any modern wood.'],
 [('Can I collect petrified wood?','Not in national parks. Some other federal land allows small amounts for personal use, with daily and yearly limits. Check with the land office first, and ask on private land.'),('How old is it?','That depends on the rock layer it came from. Many well-known pieces are more than 200 million years old.')]),
'megalodon-tooth':(['Look for fine, even saw-like edges along both sides.','Find the dark, V-shaped band between the root and the blade. It is called the bourlette.','Check the thickness. Megalodon teeth are broad and heavy for their length.'],
 [('How do I tell it from a great white tooth?','A great white tooth is thinner, has coarser serrations and lacks the wide V-shaped band.'),('Why are some teeth black and others tan?','The color comes from minerals in the sediment that buried the tooth, and not from its age.'),('How old are megalodon teeth?','Megalodon lived from about 23 million to 3.6 million years ago.')]),
'trilobite':(['Count three lengthwise lobes: a raised middle with one on each side.','Look for a head, a body of many segments, and a tail.','Check for air bubbles or paint with a magnifier. Both suggest a cast or heavy repair.'],
 [('When did trilobites live?','From about 521 million to 252 million years ago. They died out before the first dinosaurs.'),('Why are so many curled up?','Many trilobites could roll into a ball to protect their softer undersides.')]),
'ammonite':(['Look for inner walls that divide the coil into chambers. A snail shell has none.','Find the wavy or leafy lines where those walls meet the shell.','Check the coil. Most ammonites are flat, with both sides alike.'],
 [('How is an ammonite different from a nautilus?','Nautilus walls meet the shell in simple curves, while ammonite lines are wavy or finely folded.'),('When did ammonites die out?','About 66 million years ago, around the same time as the last non-bird dinosaurs.')]),
'meteorite':(['Hold a magnet to it. Most meteorites attract one at least a little.','Look for a thin, dark outer crust, and thumbprint-like dents.','Rub it on unglazed tile. A black or red-brown streak suggests magnetite or hematite instead.','Look for bubbles. A bubbly rock is almost always slag or lava.'],
 [('Who owns a meteorite I find?','In the United States it generally belongs to the landowner. Public land has its own rules, so check before you remove one.'),('Should I cut it to check?','No. Take clear photos and ask a university or museum first. Most will look at photos before the rock.')]),
}
import sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from more2 import MORE2;MORE.update(MORE2)
def table(x,slugs):
    rows=[]
    for s,n in [(None,x['name'])]+slugs:
        y=N.get(n.lower())
        if not y or not y.get('h') or not y.get('streak'): continue
        nm=f'<b>{e(n)}</b>' if s is None else f'<a href="../{s}/">{e(n)}</a>'
        sg=f"{y['sg']:g}" if y.get('sg') else 'Not recorded'
        rows.append(f'<tr><td>{nm}</td><td>{hard(y)}</td><td>{e(str(y["streak"]).capitalize())}</td><td>{sg}</td><td>{e(str(y.get("luster") or "Not recorded").capitalize())}</td></tr>')
    if len(rows)<3 or not x.get('h') or not x.get('streak'): return ''
    return f'<h2>{e(x["name"])} beside its lookalikes</h2><p>Test the hardness and streak first. They are the quickest way to rule one out.</p><div style="overflow-x:auto"><table class="cmp"><thead><tr><th>Mineral</th><th>Mohs hardness</th><th>Streak</th><th>Specific gravity</th><th>Luster</th></tr></thead><tbody>'+''.join(rows)+'</tbody></table></div>'
CSS='<style>.cmp{border-collapse:collapse;width:100%;min-width:480px}.cmp th,.cmp td{text-align:left;padding:8px 10px;border-bottom:1px solid #cfc8ba}</style>'
nt=nq=0; used=set()
for d in sorted(os.listdir(R+'/guide')):
    p=f'{R}/guide/{d}/index.html'
    if not os.path.isfile(p): continue
    s=open(p,encoding='utf-8').read(); s=re.sub(r'<!--EXTRA-->.*?<!--/EXTRA-->','',s,flags=re.S)
    m=re.search(r'<h1>(.*?)</h1>',s); x=N.get(html.unescape(m[1]).lower()) if m else None
    c=re.search(r'<h2>Compare with</h2><ul class="near">(.*?)</ul>',s,re.S)
    sl=[(a,html.unescape(b)) for a,b in re.findall(r'href="\.\./([^"/]+)/">([^<]+)<',c[1])] if c else []
    t=table(x,sl[:5]) if x and sl else ''; out=''
    if d in MORE:
        used.add(d); te,qa=MORE[d]; nq+=1
        out+=f'<h2>Test it at home</h2><ol>'+''.join(f'<li>{e(i)}</li>' for i in te)+'</ol>'
    if t: out+=CSS+t; nt+=1
    if d in MORE: out+='<h2>Common questions</h2>'+''.join(f'<h3>{e(q)}</h3><p>{e(a)}</p>' for q,a in qa)
    a='<p style="margin-top:26px"><a class="btn"'
    if out:
        assert s.count(a)==1,(d,s.count(a)); s=s.replace(a,f'<!--EXTRA-->{out}<!--/EXTRA-->'+a)
    open(p,'w',encoding='utf-8').write(s)
assert not set(MORE)-used,set(MORE)-used
print('tables',nt,'written guides',nq)
