#!/usr/bin/env python3
"""Builds full guide pages for popular gem and stone names that are not entries in data/guide.json
(amethyst, agate, ruby and so on), lists them on guide/index.html, links them from the parent
mineral and adds them to sitemap.xml. Edit V below, then run: python3 tools/varieties.py . Safe to run twice.
Facts checked against GIA, Smithsonian, USGS, university geology pages and the Florida Museum, Dec 2026."""
import json,re,os,html,hashlib,urllib.parse as U
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D='https://rockandfossilfinder.com/'
G={x['name']:x for x in json.load(open(R+'/data/guide.json'))}
P=json.load(open(R+'/data/photos.json'))
e=lambda s:html.escape(str(s),False)
slug=lambda s:re.sub(r'[^a-z0-9]+','-',s.lower().replace('’','').replace("'",'')).strip('-')
STATES={x for x in os.listdir(R+'/places') if os.path.isdir(f'{R}/places/{x}')}
# name: dict(tell, parent=(slug,name), facts=[(k,v)], photos=[(file,artist,licence)], tests, rows=[(name,slug or '',hardness,sg,clue)], where, states, kinds, qa, warn, near)
Q=[('Made of','Silicon dioxide (quartz)'),('Mohs hardness','7'),('Specific gravity','About 2.65'),('Streak','White'),('Breaks with','Curved, shell-like surfaces and no flat cleavage')]
C=[('Made of','Silicon dioxide (fine-grained quartz)'),('Mohs hardness','6.5 to 7'),('Specific gravity','About 2.6'),('Streak','White'),('Luster','Waxy to glassy')]
V={
'Amethyst':dict(tell='Purple quartz. It scratches glass, has no flat breaks, and the color is usually strongest near the crystal tips.',parent=('quartz','Quartz'),facts=Q+[('Color comes from','Traces of iron and natural radiation')],
 photos=[('Amatista Laye 2.jpg','Gonzalo Devia','CC BY-SA 4.0')],
 tests=['Scratch ordinary glass with an edge. Amethyst does it easily, and purple fluorite does not.','Look at the color with a magnifier. Natural amethyst often has angular zones of light and dark purple. Dyed stones hold color in the cracks.','Look for flat, shiny breaks. Amethyst breaks in curves. Fluorite splits into flat faces.'],
 rows=[('Fluorite','fluorite','4','3.18','Softer, with flat breaks in four directions'),('Lepidolite','lepidolite','2.5 to 3.5','2.8','Flakes like mica'),('Purple glass','','About 5.5','2.5','May hold round bubbles')],
 where='Hollows in old lava flows, and veins. Brazil and Uruguay supply most of the market. In the United States, Arizona, Georgia and North Carolina are well-known sources.',states=['arizona','georgia','north-carolina'],
 qa=[('Does amethyst fade?','It can. Long, strong sunlight lightens some stones, so keep display pieces off a sunny windowsill.'),('Is a darker stone worth more?','Usually. Strong, even purple is the most wanted color, and pale stones are common and inexpensive.'),('What happens if amethyst is heated?','Much of it turns yellow to orange. Most citrine on the market starts out this way.')],near=['citrine','smoky-quartz','rose-quartz','fluorite']),
'Citrine':dict(tell='Yellow to orange quartz. Natural citrine is rare and usually pale. Most stones sold as citrine are heated amethyst.',parent=('quartz','Quartz'),facts=Q+[('Color comes from','Traces of iron')],
 photos=[('Pile of pale yellow quartz crystal points, King Citrine Mine.jpg','Adam Kelliher','CC BY-SA 4.0'),('Citrine taillee.jpg','Didier Descouens','CC BY-SA 4.0')],
 tests=['Scratch glass. Citrine does it easily.','Check a cluster’s base. Burnt-orange tips on a chalky white base point to heated amethyst.','Look for one perfectly flat break. That suggests topaz, which also feels heavier.'],
 rows=[('Topaz','topaz','8','3.5','Harder, heavier, one flat cleavage'),('Calcite','calcite','3','2.71','Soft, and fizzes in weak acid'),('Yellow glass','','About 5.5','2.5','May hold round bubbles')],
 where='Veins and pegmatite. Brazil, Bolivia, Madagascar and Zambia are known sources.',states=[],
 qa=[('Is heated citrine fake?','It is real quartz with a changed color. A seller should say that it was heated.'),('How do I spot natural citrine?','Look for even, pale to smoky yellow through the whole crystal. A test by a gem lab is the only way to be sure.'),('Is citrine the same as topaz?','No. They were often confused in the past, but topaz is a different and harder mineral.')],near=['amethyst','smoky-quartz','topaz']),
'Rose quartz':dict(tell='Cloudy pink quartz in solid lumps, nearly always without crystal faces. It scratches glass.',parent=('quartz','Quartz'),facts=Q+[('Usual form','Massive lumps, and rarely crystals')],
 photos=[('Rose quartz 12.jpg','James St. John','CC BY 2.0')],
 tests=['Scratch glass with it. Pink calcite and pink marble cannot.','Look for flat, stair-step breaks. Those suggest pink feldspar.','Look for even, strong pink gathered in cracks, which is a sign of dye.'],
 rows=[('Pink feldspar','orthoclase','6','2.56','Flat breaks at about right angles'),('Pink calcite','calcite','3','2.71','Soft, and fizzes in weak acid'),('Rhodonite','rhodonite','5.5 to 6.5','3.6','Heavier, often with black veins')],
 where='The cores of granite pegmatites. Brazil, Madagascar and South Dakota are well-known sources.',states=['south-dakota'],
 qa=[('Why does some rose quartz show a star?','Tiny fibers inside scatter light. Cut as a dome, some stones show a six-rayed star under one lamp.'),('Does rose quartz fade?','Some can lighten in strong sunlight, so shade is safer for display.')],near=['amethyst','rhodonite','orthoclase']),
'Smoky quartz':dict(tell='Gray, brown or nearly black quartz that is still see-through at the edges. Six-sided crystals with lines across the faces.',parent=('quartz','Quartz'),facts=Q+[('Color comes from','Natural radiation acting on traces of aluminum')],
 photos=[('Smoky-quartz-TUCQTZ09-03-arkenstone-irocks.png','Rob Lavinsky','CC BY 3.0')],
 tests=['Hold it to a strong light. Smoky quartz lets brown light through at thin edges.','Look for fine lines running across the crystal faces. Tourmaline’s lines run along its length.','Scratch glass with it.'],
 rows=[('Black tourmaline','schorl','7 to 7.5','3.2','Lines run lengthwise, and the outline is a rounded triangle'),('Obsidian','obsidian','5 to 5.5','2.4','Glass, with no crystal faces'),('Brown topaz','topaz','8','3.5','Heavier, with one flat cleavage')],
 where='Granite pockets and pegmatite. Colorado and New Hampshire are well known in the United States, and the Swiss Alps in Europe.',states=['colorado','new-hampshire'],
 qa=[('What is smoky topaz?','Nearly always smoky quartz under an old trade name.'),('Is jet-black smoky quartz natural?','Some is. A lot of very dark quartz has been treated with radiation to deepen it. Solid black crystals on snow-white quartz deserve a question to the seller.')],near=['amethyst','citrine','schorl','obsidian']),
'Tiger’s eye':dict(tell='Golden brown stone with a silky band of light that slides across it as you tilt it.',parent=('quartz','Quartz'),facts=[('Made of','Quartz with altered fibers of crocidolite'),('Mohs hardness','6.5 to 7'),('Specific gravity','About 2.65'),('Streak','White to yellow-brown'),('Luster','Silky')],
 photos=[("Tiger's eye.jpg",'Marek Novotnak','CC BY-SA 4.0')],
 tests=['Tilt it under one lamp. The bright band should glide smoothly.','Look at the side. Fibers run straight across in parallel layers.','Be wary of one razor-sharp line on a perfectly even stone. Fiber-optic glass looks like that.'],
 rows=[('Fiber-optic glass','','About 5.5 to 6','Varies','One very sharp line and even, bright color'),('Bronzite','enstatite','5 to 6','3.3','Brown, heavier, with a metallic shimmer')],
 where='Banded iron rock. Most comes from South Africa, and some from Western Australia.',states=[],warn='The stone began as a form of asbestos. Finished pieces are fine to handle. Never cut, drill or sand it without water and proper breathing protection.',
 kinds='Hawk’s eye is the blue-gray form. Red tiger’s eye has usually been heated. Tiger iron has bands of tiger’s eye, red jasper and dark hematite.',
 qa=[('Is tiger’s eye safe to wear?','Yes. The fibers are locked in solid quartz. The risk is in breathing the dust from cutting it.'),('What makes it shine like that?','Light bounces off thousands of parallel fibers. The effect is called chatoyancy.')],near=['chalcedony','jasper','hematite']),
'Agate':dict(tell='Banded chalcedony that lets light through a thin edge. Waxy to glassy, and hard enough to scratch glass.',parent=('chalcedony','Chalcedony'),facts=C,
 photos=[('Malawi Agate (Malawi, southeastern Africa) (32734668126).jpg','James St. John','CC BY 2.0')],
 tests=['Shine a flashlight through a thin edge. Agate glows, and jasper blocks the light.','Scratch glass with a broken edge. Agate does it.','Look for curved, waxy breaks and bands that follow one another like tree rings.','Check the outside of a rough lump. Many agates have a pitted skin from the lava hollow they grew in.'],
 rows=[('Jasper','jasper','6.5 to 7','2.6','Blocks light completely'),('Chert and flint','chert-and-flint','7','2.6','Dull and even, seldom banded in color'),('Banded calcite','travertine','3','2.7','Soft, and fizzes in weak acid')],
 where='Hollows in old lava flows, and the gravel worn out of them. Look on gravel bars, beaches and plowed fields. Good states include Minnesota, Michigan, Montana, South Dakota and Oregon.',states=['minnesota','michigan','montana','south-dakota','oregon'],
 kinds='Lake Superior agate has red and orange bands. Fairburn agate has tight zigzag bands. Moss agate has green or black growths inside that are minerals, not plants. Fire agate shows rainbow colors.',
 qa=[('How can I tell if an agate is dyed?','Hot pink, bright blue and vivid purple are almost always dyed. Look for color gathered along cracks.'),('What is the best time to look for agates?','After a rain or a low tide, with the sun low in front of you. Wet agates glow when light comes through them.'),('Are agates worth money?','Most are worth a few dollars. Sharp bands, strong natural color, no cracks and a known location raise the price.')],near=['jasper','carnelian','onyx','geode','chert-and-flint']),
'Jasper':dict(tell='Solid-colored or patterned stone in red, yellow, brown or green. It blocks light, takes a polish and scratches glass.',parent=('chalcedony','Chalcedony'),facts=C+[('Color comes from','Iron oxides and fine sediment trapped in the quartz')],
 photos=[('Jasper outcrop in the Bucegi Mountains.jpg','Tommy from Arad','CC BY 2.0')],
 tests=['Shine a light through a thin edge. Jasper stays dark.','Scratch glass with it. Jasper does, while red shale and brick do not.','Wet it. Jasper shows a smooth, waxy surface on fresh breaks, with no sandy grains.'],
 rows=[('Agate','agate','6.5 to 7','2.6','Lets light through thin edges'),('Chert and flint','chert-and-flint','7','2.6','Usually gray, tan or black'),('Rhyolite','rhyolite','6 to 7','2.5','Shows small crystals or flow bands')],
 where='Volcanic areas, iron-rich rock and river gravel. Oregon, Idaho and California are known for patterned jasper.',states=['oregon','idaho','california'],
 kinds='Picture jasper shows scenes, ocean jasper has round eyes, and poppy jasper has red flower shapes. Some trade names, such as leopard skin jasper, are really rhyolite.',
 qa=[('Is jasper a rock or a mineral?','It is fine-grained quartz with enough impurities that many geologists treat it as a rock.'),('Can one stone be agate and jasper?','Yes. Collectors call the mix jasp-agate.')],near=['agate','chert-and-flint','rhyolite','bloodstone']),
'Carnelian':dict(tell='Clear orange to red chalcedony that glows when light comes through it. Waxy, with no flat breaks.',parent=('chalcedony','Chalcedony'),facts=C+[('Color comes from','Iron oxide')],
 photos=[('Carnelian sard (mineral specimen).jpg','Hyperdeath','CC BY-SA 4.0')],
 tests=['Hold it up to the sun. Carnelian glows orange, and jasper stays dark.','Look at how the color sits. Natural stones are cloudy and uneven. Dyed agate often shows bands.','Scratch glass with an edge.'],
 rows=[('Jasper','jasper','6.5 to 7','2.6','Blocks light'),('Orange calcite','calcite','3','2.71','Soft, and fizzes in weak acid'),('Amber','amber','2 to 2.5','1.1','Very light and warm to the touch')],
 where='River gravel and lava flows. India and Brazil are large sources, and Washington and Oregon have good hunting.',states=['washington','oregon'],
 qa=[('What is sard?','The same material in a darker brown-red. There is no exact line between the two.'),('Is carnelian dyed or heated?','Often. Heating pale chalcedony that contains iron deepens the orange, and some stones are dyed agate.')],near=['agate','jasper','amber']),
'Onyx':dict(tell='Chalcedony with straight, parallel bands, classically black and white. It scratches glass.',parent=('chalcedony','Chalcedony'),facts=C,
 photos=[('Agate-Quartz-49959.jpg','Robert M. Lavinsky','CC BY-SA 3.0')],
 tests=['Scratch glass with it. Banded calcite sold as onyx cannot.','Put a drop of vinegar on a hidden spot and scrape it. Calcite fizzes, and true onyx does nothing. Skip this on polished pieces you care about.','Look at the bands. Onyx bands are straight, and agate bands curve.'],
 rows=[('Banded calcite (Mexican onyx)','travertine','3','2.7','Soft, and fizzes in weak acid'),('Obsidian','obsidian','5 to 5.5','2.4','Glass with no bands of chalcedony'),('Black tourmaline','schorl','7 to 7.5','3.2','Grooved crystals')],
 where='Lava hollows, with agate. India, Brazil and Uruguay supply much of the trade.',states=[],
 kinds='Sardonyx has bands of brown-red and white. Mexican onyx and cave onyx are banded calcite, a different and much softer mineral.',
 qa=[('Is solid black onyx natural?','Seldom. Most has been dyed, a practice thousands of years old.'),('Why does my onyx bowl scratch so easily?','Large bowls, lamps and tiles are usually banded calcite. Keep lemon juice and vinegar off them.')],near=['agate','travertine','obsidian']),
'Bloodstone':dict(tell='Dark green chalcedony with scattered red to orange spots. Also called heliotrope.',parent=('chalcedony','Chalcedony'),facts=C+[('Red spots are','Iron oxide, usually hematite')],
 photos=[('Quarz - Heliotrop (Blutjaspis).JPG','Ra’ike','CC BY-SA 3.0')],
 tests=['Scratch glass with it. Serpentine cannot.','Look at the red. It should be scattered in natural spots and streaks, not painted on the surface.','Check for a waxy, grain-free break.'],
 rows=[('Serpentine','serpentine','2.5 to 5','2.6','Softer, with a greasy feel'),('Epidote rock','epidote','6 to 7','3.4','Heavier, and yellow-green'),('Green jasper','jasper','6.5 to 7','2.6','No red spots')],
 where='Altered volcanic rock. India is the main source.',states=[],
 qa=[('Is bloodstone a jasper?','It is often called one. Pieces that let a little light through are closer to chalcedony, and opaque ones to jasper.'),('Is it a birthstone?','Yes. Bloodstone is a traditional March stone, along with aquamarine.')],near=['jasper','agate','serpentine']),
'Garnet':dict(tell='Rounded crystals with many flat sides, often dark red, set in sparkly rock. Hard, glassy and with no cleavage.',parent=('almandine','Almandine'),facts=[('What it is','A family of related minerals'),('Mohs hardness','6.5 to 7.5'),('Specific gravity','3.5 to 4.3'),('Streak','White or none'),('Luster','Glassy'),('Crystal system','Isometric, often with 12 or 24 faces')],
 photos=[('Almandine garnet (Late Cretaceous; Garnet Ledge, Alaska, USA) (31914805843).jpg','James St. John','CC BY 2.0'),('Garnet Andradite20.jpg','Moha112100','CC BY-SA 3.0')],
 tests=['Count the sides. A ball-like crystal with diamond-shaped faces is a strong clue.','Scratch glass with it.','Hold a strong neodymium magnet to a loose stone. Many red garnets respond slightly, while ruby and glass do not.','Look for flat breaks. Garnet has none.'],
 rows=[('Ruby','ruby','9','4','Much harder, in six-sided barrels or plates'),('Red spinel','spinel','7.5 to 8','3.6','Eight-sided crystals'),('Staurolite','staurolite','7 to 7.5','3.7','Long brown crystals, often crossed'),('Red glass','','About 5.5','2.5','Lighter, and may hold bubbles')],
 where='Mica schist and gneiss, and the sand and gravel below them. Idaho, New York, Connecticut, North Carolina and Alaska are well known.',states=['idaho','new-york','connecticut','north-carolina','alaska'],
 kinds='Almandine is dark red and the most common. Pyrope is deep red. Spessartine is orange. Grossular is often green to cinnamon. Andradite runs from black to green. Uvarovite is bright green.',
 qa=[('Is garnet valuable?','Most red garnet is inexpensive. Green tsavorite and demantoid, and bright orange spessartine, can be costly.'),('What is pink or purple beach sand?','Often tiny grains of garnet that waves have sorted by weight.'),('Is garnet always red?','No. It comes in nearly every color, and blue is extremely rare.')],near=['almandine','pyrope','spessartine','grossular','andradite','ruby']),
'Tourmaline':dict(tell='Long crystals with grooves running lengthwise and a rounded triangle outline at the end. Black is by far the most common.',parent=('schorl','Schorl'),facts=[('What it is','A family of related minerals'),('Mohs hardness','7 to 7.5'),('Specific gravity','3.0 to 3.3'),('Streak','White'),('Luster','Glassy'),('Cleavage','None that is easy to see')],
 photos=[('Tourmaline-121240.jpg','Robert M. Lavinsky','CC BY-SA 3.0'),('Elbaite with albite - São José da Safira, Minas Gerais, Brazil.jpg','Ivar Leidus','CC BY-SA 4.0')],
 tests=['Look at the end of the crystal for a rounded triangle.','Run a fingernail across the sides to feel the lengthwise grooves.','Scratch glass with it.','Warm a clean crystal and hold it near dust or ash. Tourmaline can build a charge and attract it.'],
 rows=[('Hornblende','hornblende','5 to 6','3.2','Splits into splinters at 56 and 124 degrees'),('Aegirine','aegirine','6','3.5','Pointed tips, with flat breaks near 90 degrees'),('Smoky quartz','smoky-quartz','7','2.65','Lines run across the faces')],
 where='Granite pegmatite, schist and gneiss. Maine and California are famous for colored crystals. Black tourmaline turns up in most granite country.',states=['maine','california'],
 kinds='Schorl is black. Elbaite is pink, green, blue or several colors at once. Watermelon tourmaline is elbaite with a pink center and green rim. Dravite is brown.',
 qa=[('Why is one crystal two colors?','The chemistry changed while it grew, so each layer took a different color.'),('Is black tourmaline worth anything?','Usually a few dollars. Sharp, shiny crystals on matrix bring more.')],near=['schorl','elbaite','dravite','hornblende']),
'Emerald':dict(tell='Deep green beryl in six-sided crystals with flat ends, usually with cracks and cloudy inclusions inside.',parent=('beryl','Beryl'),facts=[('Made of','Beryllium aluminum silicate (beryl)'),('Mohs hardness','7.5 to 8'),('Specific gravity','About 2.7'),('Streak','White'),('Luster','Glassy'),('Color comes from','Chromium, vanadium or both')],
 photos=[('Béryl var. émeraude sur gangue (Muzo Mine Boyaca - Colombie) 2.jpg','Géry Parent','CC0')],
 tests=['Look for a six-sided crystal with a flat top.','Scratch quartz with a rough piece. Emerald marks it, and green fluorite and glass do not.','Look inside with a magnifier. A perfectly clean, large, cheap stone is probably glass or lab-grown.'],
 rows=[('Green fluorite','fluorite','4','3.18','Softer, with flat breaks'),('Peridot','peridot','6.5 to 7','3.3','Yellow-green, and heavier'),('Green tourmaline','elbaite','7 to 7.5','3.1','Grooved, with a rounded triangle outline'),('Green glass','','About 5.5','2.5','May hold round bubbles')],
 where='Veins and schist where beryllium met chromium. Colombia, Zambia and Brazil lead. In the United States, Hiddenite in North Carolina is the famous spot.',states=['north-carolina'],
 qa=[('What is the difference between emerald and green beryl?','Depth and source of color. Pale green stones colored only by iron are normally called green beryl.'),('Can I clean an emerald in an ultrasonic cleaner?','No. Most emeralds have had cracks filled with oil or resin. Use mild soap, lukewarm water and a soft cloth.')],near=['beryl','aquamarine','peridot','fluorite']),
'Aquamarine':dict(tell='Pale blue to blue-green beryl in long six-sided crystals. Often much clearer than emerald.',parent=('beryl','Beryl'),facts=[('Made of','Beryllium aluminum silicate (beryl)'),('Mohs hardness','7.5 to 8'),('Specific gravity','About 2.7'),('Streak','White'),('Luster','Glassy'),('Color comes from','Iron')],
 photos=[('Aquamarine P1000141.JPG','Gunnar Ries','CC BY-SA 2.5')],
 tests=['Look for a six-sided crystal, often with faint lines along its length.','Scratch quartz with a rough piece. Aquamarine marks it.','Check for one perfectly flat break across the crystal. That points to topaz.'],
 rows=[('Blue topaz','topaz','8','3.5','Heavier, with one flat cleavage'),('Blue apatite','apatite','5','3.2','Softer, and a knife can mark it'),('Blue glass','','About 5.5','2.5','May hold round bubbles')],
 where='Granite pegmatite. Brazil and Pakistan are leading sources. Mount Antero in Colorado is the best-known site in the United States.',states=['colorado'],
 qa=[('Is aquamarine heated?','Much of it is, to remove a green tint. The result is stable.'),('Which month is aquamarine for?','March.')],near=['beryl','emerald','topaz','apatite']),
'Ruby':dict(tell='Red corundum. Extremely hard, heavy for its size, and often in six-sided barrels or plates.',parent=('corundum','Corundum'),facts=[('Made of','Aluminum oxide (corundum)'),('Mohs hardness','9'),('Specific gravity','About 4'),('Streak','None, as it is harder than the tile'),('Luster','Glassy to diamond-like'),('Color comes from','Chromium')],
 photos=[('Corundum-215330.jpg','Robert M. Lavinsky','CC BY-SA 3.0')],
 tests=['Scratch a topaz or a quartz with a rough piece. Ruby marks both.','Shine an ultraviolet light on it. Many rubies glow red, and garnet stays dark.','Look for triangles or flat, step-like layers on the ends of a crystal.','Lift it. Ruby is about half again as heavy as quartz of the same size.'],
 rows=[('Garnet','garnet','6.5 to 7.5','3.5 to 4.3','Ball-shaped crystals with many faces'),('Red spinel','spinel','7.5 to 8','3.6','Eight-sided crystals'),('Red tourmaline','elbaite','7 to 7.5','3.1','Grooved, and lighter'),('Red glass','','About 5.5','2.5','Soft, and may hold bubbles')],
 where='Marble, basalt and gem gravel. Myanmar, Mozambique and Thailand are famous. In the United States, try the Cowee Valley around Franklin, North Carolina.',states=['north-carolina'],
 qa=[('When is a stone a ruby and not a pink sapphire?','Ruby is red corundum, and every other color is sapphire. The line between red and pink is a judgment call, and labs can differ.'),('How do I know a ruby is natural?','Color and a scratch test cannot tell you, because lab-grown ruby is the same mineral. A gem lab looks at the inclusions.'),('What is ruby in zoisite?','Opaque red corundum in green rock, from Tanzania. It is sold for carving and polishing.')],near=['corundum','sapphire','garnet','spinel']),
'Sapphire':dict(tell='Corundum in any color but red. Very hard, heavy, and often in six-sided barrels that taper at both ends.',parent=('corundum','Corundum'),facts=[('Made of','Aluminum oxide (corundum)'),('Mohs hardness','9'),('Specific gravity','About 4'),('Streak','None, as it is harder than the tile'),('Luster','Glassy to diamond-like'),('Blue comes from','Iron and titanium')],
 photos=[('Logan Sapphire 10956420 cropped.png','Chip Clark, Smithsonian','Public domain')],
 tests=['Scratch a topaz or a quartz with a rough piece. Sapphire marks both.','Look for straight, angled bands of color that meet like the corners of a hexagon.','Roll gravel stones in water. Rough sapphires look greasy to glassy and feel heavy.'],
 rows=[('Blue kyanite','kyanite','4.5 to 7','3.6','Flat blades, and hardness changes with direction'),('Blue spinel','spinel','7.5 to 8','3.6','Eight-sided crystals'),('Iolite','cordierite','7 to 7.5','2.6','Lighter, and changes color as you turn it'),('Blue glass','','About 5.5','2.5','Soft, and may hold bubbles')],
 where='Gem gravel and some lava and metamorphic rock. Montana is the leading source in the United States, and North Carolina has pay-to-dig mines.',states=['montana','north-carolina'],
 qa=[('Are sapphires always blue?','No. They come in yellow, green, pink, purple, orange and clear as well.'),('Are most sapphires heated?','Yes. Heating improves color and clarity and is widely accepted when it is disclosed.'),('What is a star sapphire?','A dome-cut stone whose fine mineral needles reflect a six-rayed star.')],near=['corundum','ruby','kyanite','cordierite']),
'Peridot':dict(tell='Yellow-green gem olivine. Glassy grains in dark volcanic rock, or loose in the sand near it.',parent=('olivine','Olivine'),facts=[('Made of','Magnesium iron silicate (olivine)'),('Mohs hardness','6.5 to 7'),('Specific gravity','About 3.3'),('Streak','White'),('Luster','Glassy'),('Color comes from','Iron')],
 photos=[('Forsterite-Olivine-tmu14a.jpg','Robert M. Lavinsky','CC BY-SA 3.0')],
 tests=['Scratch ordinary glass. Peridot does it.','Look through a clear stone at an angle with a magnifier. Back edges can look doubled.','Check the host rock. Green grains packed in black basalt are nearly always olivine.'],
 rows=[('Emerald','emerald','7.5 to 8','2.7','Bluer green, in six-sided crystals'),('Green glass','','About 5.5','2.5','Lighter, and may hold round bubbles'),('Diopside','diopside','5.5 to 6.5','3.3','Flat breaks close to 90 degrees')],
 where='Basalt and rock brought up from the mantle. The San Carlos Apache land in Arizona is a major source, and collecting there is restricted. Hawaii has green sand made of olivine.',states=['arizona','hawaii'],
 qa=[('Is peridot found in meteorites?','Yes. Pallasites are iron meteorites full of olivine crystals, some clear enough to cut.'),('Is peridot the same as olivine?','Peridot is olivine clear and green enough for a gem.')],near=['olivine','emerald','diopside','basalt']),
'Moonstone':dict(tell='Milky feldspar with a soft blue or white glow that floats under the surface as you turn it.',parent=('orthoclase','Orthoclase'),facts=[('Made of','Feldspar in very thin layers'),('Mohs hardness','6 to 6.5'),('Specific gravity','About 2.6'),('Streak','White'),('Luster','Glassy to pearly'),('Cleavage','Two directions at about right angles')],
 photos=[('AdulaireSuisse2.jpg','Didier Descouens','CC BY-SA 3.0')],
 tests=['Turn it under one lamp. The glow should drift across and not stay fixed on the surface.','Look for tiny cracks inside. Natural moonstone often has pairs that look like centipedes.','Scratch-test rough only. Quartz marks moonstone.'],
 rows=[('Rainbow moonstone','labradorite','6 to 6.5','2.7','Flashes several colors, and is a labradorite'),('Opalite glass','','About 5.5','2.5','Even blue glow, orange against the light, maybe bubbles'),('Milky chalcedony','chalcedony','6.5 to 7','2.6','Cloudy, with no moving glow')],
 where='Pegmatite and the gravel below it. Sri Lanka and India are the classic sources.',states=[],
 qa=[('Is moonstone found in Florida?','No, although it is Florida’s state gem. The state chose it in 1970 to honor the Moon landings launched from there.'),('Is rainbow moonstone real moonstone?','It is a pale labradorite. It is a natural stone, but a different feldspar.')],near=['orthoclase','labradorite','feldspar']),
'Feldspar':dict(tell='Blocky white, pink, gray or green mineral with two flat breaks that meet at close to a right angle. The most common mineral family in the crust.',parent=('orthoclase','Orthoclase'),facts=[('What it is','A family of related minerals'),('Mohs hardness','6 to 6.5'),('Specific gravity','2.5 to 2.8'),('Streak','White'),('Luster','Glassy to pearly'),('Cleavage','Two directions at about 90 degrees')],
 photos=[('Feldspar diversity.png','PaleoNeolitic','CC BY 4.0'),('OrthoclaseBresil.jpg','Didier Descouens','CC BY-SA 4.0')],
 tests=['Turn the stone in the light. Feldspar flashes from flat breaks, and quartz does not.','Look for fine, straight grooves on a flat face. They mark plagioclase feldspar.','Scratch it with quartz. Quartz wins, just barely.'],
 rows=[('Quartz','quartz','7','2.65','No flat breaks'),('Calcite','calcite','3','2.71','Soft, and fizzes in weak acid'),('Spodumene','spodumene','6.5 to 7','3.15','Splintery, and heavier')],
 where='Granite, gneiss, lava and pegmatite, in nearly every state.',states=['colorado','virginia'],
 kinds='Orthoclase and microcline are the potassium feldspars, often pink or cream. Amazonite is blue-green microcline. Albite, labradorite and anorthite are plagioclase. Moonstone and sunstone are gem forms.',
 qa=[('Which part of granite is feldspar?','The pink or white blocky grains with flat, shiny faces. Gray glassy grains are quartz, and dark flakes are mica.'),('What is feldspar used for?','Mostly glass and ceramics, where it helps the mix melt at a lower temperature.')],near=['orthoclase','microcline','albite','labradorite','moonstone']),
'Jade':dict(tell='Two different tough stones share this name: nephrite and jadeite. Both are fine-grained, feel heavy and cool, and resist a knife.',parent=('nephrite-jade','Nephrite jade'),facts=[('What it is','Nephrite or jadeite'),('Mohs hardness','6 to 6.5 for nephrite, 6.5 to 7 for jadeite'),('Specific gravity','2.9 to 3.0 for nephrite, about 3.3 for jadeite'),('Luster','Greasy to glassy'),('Known for','Toughness. It resists breaking better than most gems')],
 photos=[('Tumbled nephrite jade, northern British Columbia.jpg','Adam Kelliher / Rubble Rock and Gem','CC BY-SA 4.0'),('Jadeitite (jadeite jade) (Burma) 2 (24666650906).jpg','James St. John','CC BY 2.0')],
 tests=['Press a steel knife on a hidden spot of a rough piece. Steel marks most serpentine and usually leaves jade alone.','Weigh it in air, then hanging in water. Divide the air weight by the difference. Jade comes out at 2.9 or more, and serpentine near 2.6.','Look at a thin edge with a magnifier. Nephrite looks felted or fibrous, and jadeite looks grainy.'],
 rows=[('Serpentine (new jade)','serpentine','2.5 to 5','2.6','Softer and lighter, with a greasy feel'),('Aventurine','quartzite','7','2.65','Glittering flecks'),('Chrysoprase','chalcedony','6.5 to 7','2.6','Even apple green, and lighter')],
 where='Nephrite turns up in Wyoming, Alaska, California and Washington, and in British Columbia. Most fine jadeite comes from Myanmar.',states=['wyoming','alaska','california','washington'],
 qa=[('Which is worth more, nephrite or jadeite?','The highest prices are for clear, vivid green, untreated jadeite. Fine nephrite is valued too, and most of both is modestly priced.'),('Does real jade feel cold?','It does, and so do glass and other stones. Use weight and hardness instead.'),('Is the scratch test safe on a carving?','No. It can damage the piece and its value. Ask a gem lab.')],near=['nephrite-jade','jadeite','serpentine']),
'Serpentine':dict(tell='Slick, greasy-feeling green stone, often mottled like snakeskin. A knife scratches most of it.',parent=('antigorite','Antigorite'),facts=[('What it is','A family of related minerals'),('Mohs hardness','2.5 to 5'),('Specific gravity','About 2.6'),('Streak','White'),('Luster','Greasy, waxy or silky')],
 photos=[('Antigorite from Poland.jpg','Rhurlow','CC BY-SA 4.0')],
 tests=['Rub it with your thumb. Serpentine feels slick.','Try a steel knife on a hidden spot. Most serpentine marks, and jade does not.','Try a fingernail. If it scratches easily, think of talc or soapstone.'],
 rows=[('Jade','jade','6 to 7','2.9 to 3.3','Harder and heavier'),('Talc','talc','1','2.75','A fingernail scratches it'),('Green marble','marble','3','2.7','Calcite in it fizzes in weak acid')],
 where='Old sea-floor rock pushed up in mountain belts. It is common in California, and turns up along the Appalachians.',states=['california','vermont','maryland','pennsylvania'],warn='Some serpentine holds chrysotile, a form of asbestos. Do not cut, sand, crush or tumble it, and leave pieces with silky fibers where they are.',
 qa=[('Is it safe to have a polished serpentine?','A solid polished piece is not a concern in normal handling. The danger is in breathing dust or loose fibers.'),('What is new jade?','A trade name for serpentine. It is not jade.')],near=['antigorite','chrysotile','jade','talc']),
'Selenite':dict(tell='Clear or silky gypsum in blades, slabs and wands. So soft that a fingernail scratches it.',parent=('gypsum','Gypsum'),facts=[('Made of','Calcium sulfate with water (gypsum)'),('Mohs hardness','2'),('Specific gravity','About 2.3'),('Streak','White'),('Luster','Glassy, pearly or silky'),('Cleavage','Splits into clear, flat sheets')],
 photos=[('Gypse-sélénite 3.jpeg','Géry Parent','CC BY-SA 3.0'),('Gypse Caresse.jpg','Didier Descouens','CC BY-SA 4.0')],
 tests=['Scratch it with a fingernail. Selenite marks.','Bend a very thin sheet. Selenite bends and stays bent, and mica springs back.','Put a drop of vinegar on it. Calcite fizzes, and selenite does not.'],
 rows=[('Calcite','calcite','3','2.71','Harder than a fingernail, and fizzes in weak acid'),('Muscovite mica','muscovite','2 to 2.5','2.8','Thin sheets spring back'),('Halite','halite','2 to 2.5','2.17','Cubes that dissolve in water')],
 where='Clay, shale and dried lake beds. At Great Salt Plains in Oklahoma you can dig hourglass selenite in season. Giant crystals grew in the caves of Naica, Mexico.',states=['oklahoma','new-mexico','utah'],
 kinds='Satin spar is the silky, fibrous form, and most white wands and towers are this. Desert rose is gypsum grown in petals with sand inside.',
 qa=[('Can selenite get wet?','A quick wipe with a barely damp cloth is fine. Do not soak it, because gypsum slowly dissolves and loses its polish.'),('Are selenite lamps and wands real selenite?','Most are satin spar. It is the same mineral, gypsum, in a fibrous form.')],near=['gypsum','calcite','halite','muscovite']),
'Shark tooth':dict(tell='A smooth, shiny blade on a rougher root, often black, gray or tan. Fossil teeth feel like stone and do not bend.',parent=None,facts=[('What it is','A tooth with a hard enamel-like crown and a bony root'),('Usual colors','Black, gray, tan or brown, from minerals in the sediment'),('Usual size','Under 1 inch, though megalodon teeth can pass 6 inches'),('Age','A few thousand to many millions of years')],
 photos=[('CretaceousSharkTeeth061812.JPG','Wilson44691','CC BY-SA 3.0')],
 tests=['Look for two parts: a glossy blade and a duller, more porous root.','Run a finger along the edge. Some kinds are smooth and some have tiny saw teeth.','Look for small side points beside the blade, which sand tiger teeth have.','Compare the color. Fresh teeth are white, and fossil ones have usually taken on a dark or tan color.'],
 rows=[],where='Beaches, creeks and river gravel cut into old sea floor. Venice, Florida, the Peace River, Calvert Cliffs in Maryland and the Carolina coast are well-known places.',states=['florida','maryland','south-carolina','north-carolina'],
 kinds='The most common finds come from sand tiger, lemon, bull, dusky and tiger sharks. Large, thick teeth with fine serrations and a V-shaped band may be megalodon.',
 qa=[('Do I need a permit to collect shark teeth in Florida?','Not for shark and ray teeth on state land, outside state parks and other closed areas. Other vertebrate fossils on state land need a permit from the Florida Museum of Natural History. On private land, ask the owner.'),('Why are there so many?','Sharks replace teeth all their lives, and one shark can shed thousands.'),('How old is my tooth?','Color does not tell you. The rock layer and the kind of shark do.'),('What is the best way to find them?','Go at low tide, walk the line of shells and dark gravel, and look for a shiny black triangle. In creeks, sift gravel through a quarter-inch screen.')],
 near=['megalodon-tooth','sand-tiger-tooth','tiger-shark-tooth','bull-dusky-and-lemon-shark-teeth','snaggletooth-shark-tooth','cow-shark-tooth','shark-vertebra']),
}
def thumb(f,w=500):
    n=f.replace(' ','_');h=hashlib.md5(n.encode()).hexdigest();q=U.quote(n,safe="(),!*'-._~")
    return f'https://thumb.wikimedia.org/wikipedia/commons/thumb/{h[0]}/{h[:2]}/{q}/{w}px-{q}','https://commons.wikimedia.org/wiki/File:'+q
T=open(R+'/guide/quartz/index.html',encoding='utf-8').read()
HEADER=re.search(r'<header>.*?</header>',T,re.S)[0]; FOOT=re.search(r'<footer>.*?</footer>',T,re.S)[0]
CSS='<style>.cmp{border-collapse:collapse;width:100%;min-width:520px}.cmp th,.cmp td{text-align:left;padding:8px 10px;border-bottom:1px solid var(--line)}</style>'
def title(s):
    m=re.search(r'<h1>(.*?)</h1>',open(f'{R}/guide/{s}/index.html',encoding='utf-8').read());return m[1]
NEW={slug(n):n for n in V}
def need(s,who):
    assert s in NEW or os.path.exists(f'{R}/guide/{s}/index.html'),(who,s)
    return s
def build(n,d):
    s=slug(n);ti=f'{n}: how to identify it';desc=e(f'How to identify {n[0].lower()+n[1:]}: {d["tell"]}');url=f'{D}guide/{s}/'
    figs=''
    for i,(f,a,l) in enumerate(d['photos']):
        t,pg=thumb(f);figs+=f'<figure><a href="{e(pg)}"><img {"loading=lazy " if i else ""}src="{e(t)}" alt="{e(n)}, example {i+1}"></a><figcaption>{e(a)}, {e(l)}</figcaption></figure>'
    og=e(thumb(d['photos'][0][0])[0])
    ld=[{"@context":"https://schema.org","@type":"Article","headline":ti,"description":html.unescape(desc),"image":thumb(d['photos'][0][0])[0],"author":{"@type":"Organization","name":"CDR Studios"},"mainEntityOfPage":url}]
    b=f'<p class="small"><a href="../../guide/">Guide A to Z</a></p><h1>{e(n)}</h1><p class="lead">{e(d["tell"])}</p><div class="gal">{figs}</div>'
    if d.get('warn'): b+=f'<p class="warn"><b>Caution:</b> {e(d["warn"])}</p>'
    b+='<h2>Key facts</h2><dl>'+''.join(f'<dt>{e(k)}</dt><dd>{e(v)}</dd>' for k,v in d['facts'])
    if d['parent']: b+=f'<dt>{"Most common kind" if d["facts"][0][0]=="What it is" else "A kind of"}</dt><dd><a href="../{need(d["parent"][0],n)}/">{e(d["parent"][1])}</a></dd>'
    b+='</dl><h2>Test it at home</h2><ol>'+''.join(f'<li>{e(t)}</li>' for t in d['tests'])+'</ol><p>Need tools? <a href="../../shop/">See mineral testing tools</a>.</p>'
    if d['rows']:
        b+=CSS+f'<h2>{e(n)} or something else?</h2><div style="overflow-x:auto"><table class="cmp"><thead><tr><th>Looks like it</th><th>How to tell</th><th>Mohs hardness</th><th>Specific gravity</th></tr></thead><tbody>'
        for a,sl,h,sg,c in d['rows']: b+=f'<tr><td>{f"""<a href="../{need(sl,n)}/">{e(a)}</a>""" if sl else e(a)}</td><td>{e(c)}</td><td>{h}</td><td>{sg}</td></tr>'
        b+='</tbody></table></div>'
    b+=f'<h2>Where it turns up</h2><p>{e(d["where"])}</p>'
    assert set(d['states'])<=STATES,d['states']
    if d['states']: b+='<ul class="near">'+''.join(f'<li><a href="../../places/{x}/">{x.replace("-"," ").title()}</a></li>' for x in d['states'])+'</ul>'
    if d.get('kinds'): b+=f'<h2>Kinds and trade names</h2><p>{e(d["kinds"])}</p>'
    b+='<h2>Common questions</h2>'+''.join(f'<h3>{e(q)}</h3><p>{e(a)}</p>' for q,a in d['qa'])
    b+='<p style="margin-top:26px"><a class="btn" href="../../#identify">Identify one from a photo</a></p><h2>Compare with</h2><ul class="near">'+''.join(f'<li><a href="../{need(x,n)}/">{e(NEW[x]) if x in NEW else title(x)}</a></li>' for x in d['near'])+'</ul>'
    h=T[:T.index('<title>')]+f'<title>{e(ti)} | Rock and Fossil Finder</title><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="description" content="{desc.replace(chr(34),"&quot;")}"><link rel="canonical" href="{url}"><meta property="og:title" content="{e(ti)}"><meta property="og:description" content="{desc}"><meta property="og:url" content="{url}"><meta property="og:image" content="{og}"><meta name="twitter:card" content="summary_large_image">'+T[T.index('<link rel="icon"'):T.index('<script type="application/ld+json">')]+f'<script type="application/ld+json">{json.dumps(ld[0],ensure_ascii=False)}</script></head><body>{HEADER}<main>{b}</main>{FOOT}</body></html>'
    os.makedirs(f'{R}/guide/{s}',exist_ok=True);open(f'{R}/guide/{s}/index.html','w',encoding='utf-8').write(h)
def block(p,mark,new,before):
    s=open(p,encoding='utf-8').read();s=re.sub(f'<!--{mark}-->.*?<!--/{mark}-->','',s,flags=re.S);i=s.index(before)
    open(p,'w',encoding='utf-8').write(s[:i]+f'<!--{mark}-->{new}<!--/{mark}-->'+s[i:])
if __name__=='__main__':
    for n,d in V.items(): build(n,d)
    block(R+'/guide/index.html','POPULAR','<h2>Popular gems and stones</h2><ul class="az">'+''.join(f'<li><a href="{s}/">{e(n)}</a></li>' for s,n in sorted(NEW.items()))+'</ul>','<h2>Minerals</h2>')
    kids={}
    for s,n in NEW.items():
        if V[n]['parent']: kids.setdefault(V[n]['parent'][0],[]).append((s,n))
    for p,k in kids.items(): block(f'{R}/guide/{p}/index.html','KINDS','<h2>More on its kinds</h2><ul class="near">'+''.join(f'<li><a href="../{s}/">{e(n)}</a></li>' for s,n in k)+'</ul>','<h2>Compare with</h2>')
    sm=open(R+'/sitemap.xml').read()
    add=''.join(f'<url><loc>{D}guide/{s}/</loc></url>\n' for s in NEW if f'{D}guide/{s}/<' not in sm)
    open(R+'/sitemap.xml','w').write(sm.replace('</urlset>',add+'</urlset>'))
    print(len(V),'pages')
