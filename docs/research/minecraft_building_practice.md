# Minecraft building practice for cyberpunk / Blade Runner cities: palettes, neon, shapes, existing maps, mods and generators

Research date: 2026-11-23. Scope: Java Edition 1.20.1 to 26.3.

How to read these notes:

- "Snippet only" means the fact came from a search-result summary and the page itself could not be opened (Cloudflare, HTTP 403/405 or a dead deployment). Treat those as leads, not confirmed facts.
- Mod facts marked "Modrinth API" were read from `api.modrinth.com/v2/search` and `/v2/project/<slug>` on 2026-11-23 (download counts, licences, loaders and version ranges are as of that day).
- Sources name blocks by display name. Where a block id is given in `code`, the id is my mapping, not the source's.
- Three kinds of source could not be read at all: Reddit threads (blocked), Planet Minecraft pages (Cloudflare block), and YouTube transcripts (caption download returned empty). The video tutorials are therefore represented only by their titles, descriptions and chapter lists. This is the main weakness of these notes: the most detailed cyberpunk building advice lives in videos.

## 1. Block palettes recommended for cyberpunk builds (towers, slums, corporate, industrial, accents)

### Takeaway
The written guidance that exists agrees on one recipe: a dark base (blackstone, deepslate, black concrete), a neutral mid-tone, and no more than two or three neon accent colours, with light blocks used as highlights and not as wall material. Written sources say almost nothing about separate palettes for slum, corporate and industrial buildings; that split appears only in video tutorials whose content I could not read, so the per-district palettes below are partly inference.

### Cited Findings

Dark base and accent rules:

- A cyberpunk palette "always starts with a dark base — blackstone bricks, deepslate tiles, or black concrete — before any neon is added"; use "2-3 neon accent colors maximum, plus your dark base and a neutral mid-tone"; listed electric accents are cyan concrete, magenta glazed terracotta and sea lanterns. Ids (my mapping): `minecraft:polished_blackstone_bricks`, `minecraft:deepslate_tiles`, `minecraft:black_concrete`, `minecraft:cyan_concrete`, `minecraft:magenta_glazed_terracotta`, `minecraft:sea_lantern`. Snippet only: the page now returns "Payment required / DEPLOYMENT_DISABLED" — [Gaia Legends, "7 Best Cyberpunk Minecraft Block Palettes for Neon Cities (2026)"](https://guides.gaialegends.pro/posts/7-best-cyberpunk-minecraft-block-palettes-2026)
- A style index rates cyberpunk as its hardest style ("the top shelf of difficulty") and summarises it as "Neon slums, holograms and skyscrapers in the rain", blocks "Black + neon concrete", biome "Urban" — [minecraft.pl building styles](https://minecraft.pl/en/building/styles)
- A summary of a seven-tip cyberpunk video says to use "dark and gloomy textures", calls blackstone and deepslate "a game-changer for cyberpunk builders", ties tall stacked structures to a claustrophobic dystopian feel and calls clutter essential. Snippet only (page behind Cloudflare; the original video was not identified) — [Toolify summary, "Master the Art of Cyberpunk Minecraft Builds with These 7 Tips"](https://www.toolify.ai/gpts/master-the-art-of-cyberpunk-minecraft-builds-with-these-7-tips-169668)
- General palette rule: about 60% main block, 30% transition blocks, 10% accent blocks; "Reserve bright, black, copper, prismarine or glazed blocks for accents"; palettes fail "when a build mixes unrelated colors at the same strength"; test a 7-by-7 patch under the final lighting — [Minecraft Gradient, "Minecraft Color Palette Guide"](https://minecraftgradient.blog/minecraft-color-palette/)
- For black-palette builds, "polished blackstone, blackstone, black concrete and tinted glass are strong", but should be combined with gray, wood or warm lighting "to keep detail visible". Snippet only; the search summary did not make clear which palette guide said it — [Minecraft Gradient](https://minecraftgradient.blog/minecraft-color-palette/) or [Palettinator blackstone palettes](https://palettinator.com/palettes/block/blackstone)
- Sea lanterns should be "highlights rather than a full wall material". Snippet only — [Craftdex stone palette guide](https://craftdex.net/articles/stone-variant-palette-guide)
- Cyberpunk cityscapes lean on "deep blues, purples, and pinks". Snippet only — [Sportskeeda, 10 best futuristic build ideas](https://sportskeeda.com/minecraft/10-best-minecraft-futuristic-build-ideas)

Materials in real builds:

- A downloadable cyberpunk tower schematic (106×153×106, about 204,800 blocks, rated Advanced) lists magenta and lime stained glass panes, amethyst, crying obsidian and blackstone stairs among its materials. Ids (my mapping): `minecraft:magenta_stained_glass_pane`, `minecraft:lime_stained_glass_pane`, `minecraft:amethyst_block`, `minecraft:crying_obsidian`, `minecraft:blackstone_stairs`. Snippet only (Cloudflare) — [Bloxelizer cyberpunk schematic](https://bloxelizer.com/schematics/cyberpunk)
- PearlescentMoon's Cyberpunk 2077 building "features a variety of materials, including clay and stone bricks", has "a lot of detail, but it doesn't look too busy", and has "text down the side of the building lit up with RGB lights" — [Sportskeeda, 5 best Minecraft Cyberpunk designs](https://www.sportskeeda.com/minecraft/best-minecraft-cyberpunk-designs)
- AutomailED's Cyber City deliberately has no colour theme: "A city is usually a big mess of colours and textures, and the team tried to replicate that by using as many blocks as possible." The builder: "The most influential thing is the lights. We use various types of glass to make the city look alive and colourful." Two builders, four months — [Minecraft.net, "Creeperpunk"](https://www.minecraft.net/en-us/article/creeperpunk)
- u/Megatorious's skyscraper (over 12,000 upvotes in a day) was built from "loads of facets and parts", each facet using several block types, modelled on Hong Kong buildings and the Kowloon Walled City, and described as "haphazardly built" yet attractive — [Sportskeeda](https://www.sportskeeda.com/minecraft/minecraft-redditor-builds-cyberpunk-inspired-building-game)

Slum, wasteland and class tiers:

- The Minecraft Wiki's city-theme tutorial: for a dystopian city, "Red sandstone and acacia wood give 'Wasteland' impressions", and building tops can be blown off with TNT; an "impoverished" city is "smaller huts, slums and shanty towns squeezed into each other and made with simple resources" — [Minecraft Wiki, Tutorial: Building a metropolis/Themes](https://minecraft.wiki/w/Tutorial:Building_a_metropolis/Themes)
- Sir Derpol's cyberpunk interior tutorial splits interiors into three tiers with their own design elements: "Low Class Apartments", "Middle Class Condo's", "Upper Class Penthouse" (seven apartments on three floors) — [YouTube, "10+ Cyberpunk Interior Build Ideas"](https://www.youtube.com/watch?v=cE12tn-VLik)
- Modders add what vanilla lacks for worn metal: Othertime lets waxed copper be "dyed in all 16 colors, and … chipped to give a worn appearance"; IndustrialDeco advertises "NOW WITH RUSTED VARIANTS" of its street furniture — [Othertime on Modrinth](https://modrinth.com/mod/othertime), [IndustrialDeco on Modrinth](https://modrinth.com/mod/industrialdeco)

When the candidate blocks entered Java Edition (Minecraft Wiki version pages):

- 1.17: deepslate and cobbled deepslate, tuff, smooth basalt, calcite, tinted glass, block of amethyst and amethyst cluster, glow lichen, glow item frame, lightning rod — [Java Edition 1.17](https://minecraft.wiki/w/Java_Edition_1.17)
- 1.19: mud, packed mud, mud bricks, mangrove wood, sculk, sculk catalyst, reinforced deepslate — [Java Edition 1.19](https://minecraft.wiki/w/Java_Edition_1.19)
- 1.20: bamboo planks and mosaic, cherry wood, chiseled bookshelf, decorated pot — [Java Edition 1.20](https://minecraft.wiki/w/Java_Edition_1.20)
- 1.21: chiseled copper, copper grate, copper door, copper trapdoor, copper bulb, crafter, trial spawner, vault — [Java Edition 1.21](https://minecraft.wiki/w/Java_Edition_1.21)
- 1.21.4: pale oak wood set, pale moss, block of resin, resin bricks — [Java Edition 1.21.4](https://minecraft.wiki/w/Java_Edition_1.21.4)
- 1.21.5: firefly bush, bush, dry grass — [Java Edition 1.21.5](https://minecraft.wiki/w/Java_Edition_1.21.5)
- 1.21.9: copper chain, copper lantern, copper torch, copper chest, copper golem statue, shelves, weathering lightning rods — [Java Edition 1.21.9](https://minecraft.wiki/w/Java_Edition_1.21.9)

### Inferences
- Per-part vanilla palette for a gritty megabuilding (my synthesis of the sources above, not stated by any one of them): walls from `polished_blackstone_bricks`, `deepslate_tiles`, `deepslate_bricks`, `black_concrete`, `gray_concrete`; mid-tone trim from `tuff`-family blocks, `smooth_basalt`, `polished_andesite`, `light_gray_concrete`; glass from `tinted_glass`, `black_stained_glass`, `gray_stained_glass`; accent strips from one or two of `cyan_concrete`, `magenta_glazed_terracotta`, `magenta_stained_glass_pane`, `lime_stained_glass_pane`, `crying_obsidian`, `amethyst_block`; lights as section 2.
- The 2–3 accent colour rule is best applied per building or per district, not per city: AutomailED's "as many blocks as possible" and Megatorious's many-faceted tower show that the city as a whole should read as a mess, while each facet stays coherent.
- For a 1.20.1 line the tower palette is fully available (deepslate, blackstone, basalt, tinted glass and tuff as a single block all predate it). Copper bulbs, copper grates, chiseled copper, copper doors and trapdoors need 1.21+; copper chains, lanterns and shelves need 1.21.9+; resin bricks and pale oak need 1.21.4+. Tuff bricks and polished tuff are, to my knowledge, also 1.21 additions, but my parse of the wiki's 1.21 page did not capture them, so verify before relying on it.
- Slum palette (inference from the "simple resources", wasteland and worn-copper findings): terracotta colours, mud bricks, packed mud, red sandstone, acacia, exposed/weathered copper (waxed), stone bricks and "clay" (terracotta), with barrels, composters and shulker boxes as clutter. No source I could read lists this palette explicitly.
- Corporate-clean palette (inference; no source): the same dark base with fewer textures, more glass, white/light gray concrete, quartz and iron blocks, and a single accent colour.

### Gaps
- No readable source gives distinct palettes for slum, corporate and industrial buildings. Sir Derpol's Interior, Industrial and Exterior videos and AdieCraft's "Instantly improve your Cyberpunk Builds in Minecraft!" almost certainly do; transcripts were not obtainable. Their world downloads (Sir Derpol's is linked from each video via Ko-fi) would be the most direct evidence of his block choices.
- I found no source discussing netherite blocks, iron blocks or oxidised copper stages specifically for cyberpunk towers.
- The Gaia Legends, Bloxelizer and Toolify pages should be re-read by a person in a browser; their content here is from search summaries.
- Reddit r/Minecraftbuilds and r/Cyberpunk palette threads could not be opened.

## 2. Neon and light techniques in vanilla, and what vanilla lacks

### Takeaway
Builders fake neon by putting stained glass in front of full-brightness light blocks (sea lanterns, shroomlights, glowstone, froglights) and rely on shaders for the glow; vanilla Java has no coloured block light and no emissive coloured block, which is exactly the gap almost every "neon" mod fills. The three froglights are the only vanilla full blocks at light 15 that come in different tints.

### Cited Findings

Techniques builders name:

- The Minecraft Wiki's cyberpunk theme entry: "Use light blocks like sea lanterns, shroomlights, or glowstone combined with stained glass to create the classic neon cyberpunk atmosphere", alongside "glowing neon lights, holographic billboards, and vibrant signs" — [Minecraft Wiki, Building a metropolis/Themes](https://minecraft.wiki/w/Tutorial:Building_a_metropolis/Themes)
- u/flannerius's cyberpunk city: asked how the coloured lights were done, the builder said they used Solas Shaders with froglights, sea lanterns and candles. The article notes that vanilla has no glow effect for lights. Commenters singled out the froglight use and a creeper hologram; a Bedrock player said holograms like it cannot be done on Bedrock — [Sportskeeda](https://www.sportskeeda.com/minecraft/minecraft-player-showcases-beautiful-cyberpunk-city-build)
- AutomailED: "We use various types of glass to make the city look alive and colourful" — [Minecraft.net, "Creeperpunk"](https://www.minecraft.net/en-us/article/creeperpunk)
- Elysium Fire's team said they were "inspired by the perspectives and the play of light offered by the shaders"; the map was also adopted for Nvidia's Minecraft RTX — [PC Gamer](https://www.pcgamer.com/this-cyberpunk-2077-inspired-minecraft-city-might-break-your-pc/)
- End rods "serve as a striking contrast when paired with darker blocks such as deepslate or blackstone"; froglights suit paper-lantern-style lights. Snippet only — [Sportskeeda, 7 best light sources for decorating builds](https://sportskeeda.com/minecraft/7-best-light-sources-decorating-minecraft-builds)
- Vertical illuminated lettering down the side of a tower is a signature feature in two showcased builds (PearlescentMoon's building; Episkninjaturtle's tower with "RGB lighting up the whole outside") — [Sportskeeda, 5 best Minecraft Cyberpunk designs](https://www.sportskeeda.com/minecraft/best-minecraft-cyberpunk-designs)
- Sir Derpol's light tutorial covers 30+ designs in five groups: wall lights, hanging lights, street lights, "mini" lights and roof lights, and relies on invisible item frames (`/give @p item_frame{EntityTag:{Invisible:1b}} 1`) — [YouTube, "30+ Cyberpunk Light Ideas - Minecraft 1.19+"](https://www.youtube.com/watch?v=XNp8NMpJ_EQ)
- A whole tutorial exists for banner-based signage ("10+ Cyberpunk Signs & Banners Build Ideas"), and his metro tutorial links a Planet Minecraft banner collection — [YouTube, Signs & Banners](https://www.youtube.com/watch?v=L7hlA-f0XCE), [YouTube, Metro Ideas](https://www.youtube.com/watch?v=bFenr0UQ0Jo)
- Hopelight City's author recommends locking time at midnight with rain, or thunderstorm with clouds off, because the dark sky is what makes the lights read — [Hopelight City on itch.io](https://upsilo-deephaser.itch.io/minecraft-cyberpunk-map)

Light levels (Java), from the Minecraft Wiki table:

- 15: sea lantern, glowstone, shroomlight, ochre/verdant/pearlescent froglight, lantern, copper lantern, redstone lamp (lit), copper bulb (unoxidised, lit), beacon, conduit, jack o'lantern, campfire, lava, fire, four sea pickles, fully charged respawn anchor — [Minecraft Wiki, Light](https://minecraft.wiki/w/Light)
- 14: end rod, torch, copper torch, cave vines with berries — [Minecraft Wiki, Light](https://minecraft.wiki/w/Light)
- 12: exposed copper bulb, four candles, active vault — [Minecraft Wiki, Light](https://minecraft.wiki/w/Light)
- 10: soul lantern, soul torch, soul campfire, soul fire, crying obsidian — [Minecraft Wiki, Light](https://minecraft.wiki/w/Light)
- 9: redstone ore (lit), three candles. 8: weathered copper bulb, trial spawner. 7: glow lichen, redstone torch, enchanting table, ender chest. 6: two candles, sculk catalyst. 5: amethyst cluster. 4: oxidized copper bulb, large amethyst bud. 3: one candle, magma block. 2: firefly bush. 1: sculk sensor, brewing stand, small amethyst bud, dragon egg — [Minecraft Wiki, Light](https://minecraft.wiki/w/Light)
- The light block (`minecraft:light`) emits any level 0–15 and is invisible — [Minecraft Wiki, Light](https://minecraft.wiki/w/Light)
- The same wiki table has an "Experimental color" column for Bedrock's Vibrant Visuals coloured lighting (behind the "Render Dragon Features for Creators" experiment). It is a Bedrock feature; the Java table has no colour — [Minecraft Wiki, Light](https://minecraft.wiki/w/Light)

What modders add because vanilla lacks it:

- Simple Neon Lights describes its blocks as interesting "because they do not illuminate the surrounding area, but at the same time they glow very brightly by themselves" (emissive without being a light source) — [Modrinth](https://modrinth.com/mod/simple-neon-lights)
- BetterBlockZ adds "Cyber Lights: No-shade, full-color light blocks with Redstone control", as flat blocks and wall/floor/ceiling panels, plus a "Zeon Set" of neon-style light-emitting blocks in 16 colours — [Modrinth](https://modrinth.com/mod/betterblockz)
- NeonDeco adds 61 neon blocks (385+ with colour variants) including tubes, signs and symbols, recolourable with dye and "Shader Compatible" — [Modrinth](https://modrinth.com/mod/neondeco)
- NeonLight adds one connecting Neon Sign block in 17 colours that displays letters, numbers and symbols, can be drawn on freehand with a wrench, and switches off with redstone — [Modrinth](https://modrinth.com/mod/neon-light)
- Neon Lights adds 51 glowing symbols in all 16 dye colours and notes "Works best without Smooth Lighting" — [Modrinth](https://modrinth.com/mod/neon-lights)
- Assorted Hangeables adds neon signs that "work like regular signs with bright colored text that glows in the dark", with an editor and three backgrounds — [Modrinth](https://modrinth.com/mod/assorted-hangeables)
- Coloured-light mods exist separately: Polytone (dynamic coloured lights among other things) and Gleam (NeoForge 1.21.1) — [Polytone](https://modrinth.com/mod/polytone), [Gleam](https://modrinth.com/mod/jadens-gleam)

### Inferences
- Colour comes from the glass or the block face, never from the light: in vanilla Java a magenta "tube" is `magenta_stained_glass` (or a pane) over `sea_lantern`/`glowstone`/`shroomlight`, or a glazed-terracotta/concrete strip beside a hidden light. A generator can do this cheaply as a two-block-thick sandwich.
- The usable vanilla "tints" at light 15 are: white-cyan (`sea_lantern`), yellow (`glowstone`, `ochre_froglight`), orange (`shroomlight`), green (`verdant_froglight`), pink-white (`pearlescent_froglight`), red-orange (`redstone_lamp`), warm copper (`copper_bulb`). Blue-teal exists only at 10 (`soul_lantern`), purple only at 5–10 (`amethyst_cluster`, `crying_obsidian`). So vanilla has no bright blue, purple or pure magenta source, which are the three colours the genre leans on.
- Dim sources are useful for grime: oxidised copper bulbs (4), weathered (8), glow lichen (7) and single candles (3) give "dying" lights without darkness. (CityWorld already uses the copper-bulb ladder for vault decay.)
- Glow-ink text on signs and hanging signs, and banners, are the vanilla route to lettering; I found tutorials devoted to banners but could not read their content, so the specific patterns are unknown.
- Froglights are, to my knowledge, a 1.19 addition (the tutorial title "Minecraft 1.19+" is consistent with that), so they are available on every target line.
- The single most-requested missing vanilla feature, judging by how many separate mods implement it, is a full-colour emissive block that reads as neon without shaders; second is a block that draws letters/symbols.

### Gaps
- No readable source describes concrete recipes for neon tubes, vertical kanji-style signs, or hologram shapes block by block. Sir Derpol's "Signs & Banners", "Exterior" (chapters "My Huge Face", "Neon Dreams") and theenigmaman's "Minecraft Cyberpunk Decor Guide: Fans, Holograms & More" ([YouTube](https://www.youtube.com/watch?v=DOv-BvZtu4g)) cover this in video only.
- I found no source on using glow lichen, light blocks, amethyst or redstone lamps specifically for cyberpunk neon; they are listed above from the light table, not from a build guide.
- The claim that "End Rods, Colored Glass and Sea Lanterns" make one showcased build pop came from a search summary without a clear source page; unverified.

## 3. Building shapes and composition (depth, asymmetry, layering, clutter, grit)

### Takeaway
What experienced builders describe is a city of stacked, mismatched parts: towers made of many facets, connected by bridges, with walls and roofs covered in machinery, dishes, signs and holograms so that no surface is "dead space", and a street level full of dumpsters, encampments, vending machines, food stalls and graffiti. Grit comes from clutter, disrepair and density, not from the palette alone.

### Cited Findings

Shape and massing:

- Megatorious's tower: many facets and parts, each in different blocks, "haphazardly built", inspired by Hong Kong and the Kowloon Walled City — [Sportskeeda](https://www.sportskeeda.com/minecraft/minecraft-redditor-builds-cyberpunk-inspired-building-game)
- Deltagon's cyberpunk slum: "vast tall and stark buildings, flying vehicles and connected towers" with "trademark neon signs"; 60 hours over two weeks; built in Minecraft, exported with Mineways and rendered in Blender — [DualShockers](https://www.dualshockers.com/cyberpunk-slums-recreated-in-minecraft/)
- Elysium Fire's city has "mega skyscrapers, eye-melting neon signs, a giant virtual phoenix"; "no two buildings look exactly alike" yet it reads as a cohesive city (second quote snippet only, from GamesRadar) — [PC Gamer](https://www.pcgamer.com/this-cyberpunk-2077-inspired-minecraft-city-might-break-your-pc/), [GamesRadar](https://www.gamesradar.com/youll-want-to-explore-this-cyberpunk-2077-inspired-city-built-in-minecraft)
- Vertical class layering: the wiki's ecumenopolis idea runs from bedrock to the height limit with "high-rise penthouses with panoramic windows" at the top and "slums and gang headquarters" at the bottom — [Minecraft Wiki, Building a metropolis/Themes](https://minecraft.wiki/w/Tutorial:Building_a_metropolis/Themes)
- Tall, stacked structures produce the claustrophobic dystopian feel; clutter is essential. Snippet only — [Toolify summary](https://www.toolify.ai/gpts/master-the-art-of-cyberpunk-minecraft-builds-with-these-7-tips-169668)
- The showcased tower designs have "many floors with many rooms on each floor" and "various balconies" — [Sportskeeda, 5 best Minecraft Cyberpunk designs](https://www.sportskeeda.com/minecraft/best-minecraft-cyberpunk-designs)

Facade and roof detail (Sir Derpol's tutorial taxonomy; the chapter lists are the evidence, the content was not readable):

- Exterior tutorial, stated purpose: "get rid of some of that dead space on the walls and rooves". Topics: windows, doors (chapter "Rolly Doors Are The Best", i.e. roller shutters), piping and machinery ("Machinefication"), antennae and dishes ("Doing The Dishes"), holograms and projectors ("My Huge Face"), vehicles and landing pads, neon signs ("Neon Dreams") — [YouTube, "10+ Cyberpunk Exterior Build Ideas"](https://www.youtube.com/watch?v=Wg8Sy3WLllg)
- Industrial tutorial: "large scale decorations" under security, ventilation ("I'm a big fan"), power, communications (dishes again) and heavy machinery — [YouTube, "10+ Cyberpunk Industrial Build Ideas"](https://www.youtube.com/watch?v=BE6N85ONnLc)

Street level:

- Street tutorial topics, in order: streets, signage, graffiti, dumpsters, encampments, vending machines, cars, construction, food stalls, robots — [YouTube, "10+ Cyberpunk Street Build Ideas"](https://www.youtube.com/watch?v=XWnkm2pLXzk)
- Road tutorial topics: "general designs, maintenance levels, road markings, sewerage and street lights", with chapters "No Jumpy", "Pot Holes", "Markers And Reflectors", "TMNT" (sewers), "Light It Up" — [YouTube, "How To Build Better Cyberpunk Roads"](https://www.youtube.com/watch?v=t_eCZE7XAeE)
- Vehicle tutorial: block-built service vehicles made with Captain_JEK — chapters suggest a garbage truck, ambulance, police vehicles, a school bus and a metro train — [YouTube, "10+ Cyberpunk Vehicle Build Ideas"](https://www.youtube.com/watch?v=dJVG8s-376o)
- Further tutorials in the same series show which district types builders expect: Metro, Port, Airport, Street Food, Construction, Military, Lab — [YouTube search results, Sir Derpol](https://www.youtube.com/results?search_query=Sir+Derpol+cyberpunk+minecraft+tips)
- AutomailED's city has "a lot of really neat little details in Cyber City's streets, alleys, and train tracks" — [Minecraft.net, "Creeperpunk"](https://www.minecraft.net/en-us/article/creeperpunk)
- Bailz's three-year city: "towering neon skyscrapers and bustling streets … hidden alleys and futuristic transport systems", organised in districts; some skyscrapers are Planet Minecraft downloads placed into the city — [YouTube, "I built a CYBERPUNK City and it took 3 YEARS!"](https://www.youtube.com/watch?v=tyr9utKi88U)
- Hopelight City is explored through "its streets, its slums and sewers", with detailed interiors and many decorative entities (enough to need reduced entity distance) — [Hopelight City on itch.io](https://upsilo-deephaser.itch.io/minecraft-cyberpunk-map)
- A cyberpunk monorail, a noodle shop and a motorbike shop are among the five showcased "best cyberpunk designs" — small themed shops are a staple — [Sportskeeda](https://www.sportskeeda.com/minecraft/best-minecraft-cyberpunk-designs)
- Neo-Japanese elements (torii gates, apartments) are folded into cyberpunk tips by AdieCraft — [YouTube, "Instantly improve your Cyberpunk Builds in Minecraft!"](https://www.youtube.com/watch?v=efgQw-RWHu4)

### Inferences
- A procedural version of "many facets" is: build each tower from 3–6 stacked or abutting boxes with different footprints, heights and wall palettes, and let later boxes overhang or step back. Asymmetry falls out of that for free.
- "No dead space" translates to a facade pass that scatters, by weighted pool: AC units and vents, pipes and conduits, roller doors, balconies, dishes and antennae, fans, sign boards (vertical and horizontal), and on roofs: tanks, masts, dishes, landing pads and hologram projectors.
- "No Jumpy" in the road tutorial is most likely advice to keep roads walkable without jumping (slabs/stairs for level changes); "maintenance levels" and "Pot Holes" indicate road wear varies by district. Both are my reading of chapter titles.
- The three vertical layers that recur across sources are: street/alley level (clutter, stalls, sewers below), a mid level of bridges, rails/monorails and signage, and a roof level of machinery, pads and holograms.
- The setting matters as much as the build: rain and permanent night are recommended by a map author, so a "cyberpunk" world style benefits from weather and time-of-day defaults or guidance.

### Gaps
- No readable source gives numbers: alley versus avenue widths, bridge heights, sign sizes, or storey heights. These would have to be measured from a map download (Elysium Fire's map, Sir Derpol's tutorial world, Hopelight City).
- Skybridges, elevated highways and "greebling" are named in general terms only; no step-by-step source was found in text.
- Holographic advert shapes are attested (a phoenix, a creeper, a "huge face") but not how they are built (most likely stained glass frameworks; unconfirmed).

## 4. Well-known cyberpunk projects, resource packs and mods (neon, holograms, vehicles, vermin, vending, clutter)

### Takeaway
The benchmark map is Elysium Fire's Cyberpunk Project (2019, originally 1.12); current vanilla-compatible work includes Hopelight City (26.3, with its own resource pack). On the mod side there are many small neon-block mods and a few large decoration mods with a cyberpunk set, but almost all are All Rights Reserved; the permissively licensed ones are few (Ytones MIT, Automobility MIT, Trank-O-Mat MIT, Assorted Hangeables GPL-3.0, Rats LGPL-3.0, Immersive Aircraft GPL-3.0). I found no popular full cyberpunk block retexture pack on Modrinth.

### Cited Findings

Maps and builds:

- Elysium Fire, "Cyberpunk Project": 15 people, 18 months of building, two years including the video; not a replica of Night City ("for the most part, the constructions came straight from our imagination"); heavy enough to need reduced render distance; picked up for Minecraft RTX — [PC Gamer](https://www.pcgamer.com/this-cyberpunk-2077-inspired-minecraft-city-might-break-your-pc/). Its Planet Minecraft page is linked by other builders as a reference — [Planet Minecraft (not fetchable)](https://www.planetminecraft.com/project/cyberpunk-project-timelapse/)
- Release details (snippets only): went live 26 December 2019 for Java 1.12.2 and 1.14 plus Bedrock, per a Japanese report; "originally designed for Minecraft 1.12" per a modpack built on it (MineCyberPunk); Bedrock ray-tracing pack "Neon District RTX" — [Automaton](https://automaton-media.com/articles/newsjp/20191226-109778/), [CurseForge, MineCyberPunk](https://www.curseforge.com/minecraft/modpacks/minecyberpunk)
- AutomailED and BlackWooz, "Cyber City" (2021): two builders, four months, featured by Mojang — [Minecraft.net](https://www.minecraft.net/en-us/article/creeperpunk)
- Upsilo Deephaser, "Anachronox – Hopelight City": a solo, continually updated Blade Runner / tech-noir adventure map for Minecraft 26.3; needs no mods (datapack plus a strongly recommended resource pack, without which "the map's universe will be completely distorted"); streets, slums, sewers, detailed interiors; mature themes; recommended render distance 22 chunks and 75% entity distance in the centre; discloses AI-assisted graphics — [itch.io](https://upsilo-deephaser.itch.io/minecraft-cyberpunk-map)
- fWhip built a cyberpunk city as a Nether hub in Hardcore over 500+ in-game days (772,500 views) — [YouTube](https://www.youtube.com/watch?v=J2xfmN7yZww)
- Other listings seen but not read: "Cyberpunk map – BladeCraft" (Planet Minecraft), "Cyber Meteor City" and "Cyberpunk City modded map" (CurseForge worlds), and paid maps on BuiltByBit such as "Modern Planet | Cyberpunk City Map" ($7.99, snippet) — [Planet Minecraft](https://www.planetminecraft.com/project/cyberpunk-map-bladecraft/), [CurseForge](https://www.curseforge.com/minecraft/worlds/cyber-meteor-city), [BuiltByBit](https://builtbybit.com/resources/modern-planet-cyberpunk-city-map.105083/)

Neon and decoration block mods (Modrinth API unless noted):

- BetterBlockZ (Ztones continuation): modern, industrial, fantasy and futuristic block sets; Cyber Lights and the 16-colour Zeon neon set; connected textures via Athena; Forge 1.20.1 and NeoForge 1.21.1 per its page (API lists versions up to 26.1.2); All Rights Reserved; about 409,800 downloads — [Modrinth](https://modrinth.com/mod/betterblockz)
- Ytones (continuation of Ztones/Xtones): dozens of stone-like sets with 16 variants each; Fabric, Forge, NeoForge; 1.20.1–1.21.9; MIT; about 27,800 downloads — [Modrinth](https://modrinth.com/mod/ytones)
- XK's Decoration: 600+ blocks, themes "ranging from many ancient civilizations to sci-fi punk or factories"; Fabric, Forge, NeoForge, Quilt; 1.20.1–26.1.2; custom licence; about 295,800 downloads — [Modrinth](https://modrinth.com/mod/xks-decoration)
- Block Pack: 1,200+ blocks in medieval, Japanese, Greek, cyberpunk, modern and underwater styles, including neon signs, glowing hologram blocks, string lights, paper lanterns, air conditioners, smoking chimneys, vents and gutters; 1.20.1 Forge/Fabric and 1.21.1 NeoForge/Fabric; All Rights Reserved; about 499,400 downloads — [CurseForge](https://www.curseforge.com/minecraft/mc-mods/block-pack)
- NeonDeco: Forge/NeoForge 1.20.1–1.21.8; All Rights Reserved; about 19,100 downloads — [Modrinth](https://modrinth.com/mod/neondeco)
- NeonLight: NeoForge 1.21.1; All Rights Reserved; about 1,150 downloads — [Modrinth](https://modrinth.com/mod/neon-light)
- Neon Lights: Forge/NeoForge 1.19.4–1.20.6; All Rights Reserved; about 3,000 downloads — [Modrinth](https://modrinth.com/mod/neon-lights)
- Assorted Hangeables (neon signs, wallpaper, frames, wall clock, calendar): Fabric/NeoForge 26.2–26.3; GPL-3.0-only — [Modrinth](https://modrinth.com/mod/assorted-hangeables)
- Mel's DeCo: furniture plus "Holograms, LED Light Blocks and Particle Machines", mirrorball; Forge/NeoForge 1.20.1–1.21.4; All Rights Reserved; about 21,700 downloads — [Modrinth](https://modrinth.com/mod/mels-deco)
- Othertime: two metal block sets (plating, treads, bars, trusses, fences, glass, doors), neon-gas glowing blocks, lockers, filing cabinets, fridges, dyeable and chippable waxed copper, liquid cement; NeoForge 1.21.1; All Rights Reserved — [Modrinth](https://modrinth.com/mod/othertime)
- Urban Decor: non-wood appliances and furniture, chromite/stainless steel; all four loaders 1.20–1.21.1; All Rights Reserved; about 103,600 downloads — [Modrinth](https://modrinth.com/mod/urban-decor)
- IndustrialDeco: street lamps, office light fixtures, security cameras, distribution and wire boxes, wires, wall switches, cage lamps, warning poles, chimneys, pallets, benches, metal fences, rail crossing signals, guide posts, all with rusted variants; Forge/NeoForge 1.20–1.21.1; CC-BY-NC-SA-4.0 — [Modrinth](https://modrinth.com/mod/industrialdeco)
- SecondDawnBlocks: sci-fi panel families with vertical slabs, layers, corner stairs and quarter blocks; Fabric 1.21.1; All Rights Reserved — [Modrinth](https://modrinth.com/mod/seconddawnblocks)
- CyberPunkY2080: decorative furniture and light blocks, no recipes, self-described as experimental; Forge 1.19–1.20.4; All Rights Reserved; 648 downloads — [CurseForge](https://www.curseforge.com/minecraft/mc-mods/cybery2080)

Holograms and screens:

- Most "hologram" mods are floating-text tools (Hologram API, Elite Holograms). Exceptions: Anime Hologram renders 3D models inside tinted-glass cuboids driven by redstone (Fabric 1.21.8, GPL-3.0-only); CC: Spatial Projector draws programmable shapes (NeoForge 1.21.1, MIT); datapacks HoloPack (1.20–1.20.4, GPL-3.0-or-later) and Hologram Generator (1.21, CC-BY-4.0) turn builds into miniature holograms — [Modrinth search: hologram](https://modrinth.com/mods?q=hologram), [Anime Hologram](https://modrinth.com/mod/anime-hologram), [HoloPack](https://modrinth.com/datapack/holopack)
- WATERFrAMES adds frames and projectors that show image or video URLs: Fabric/Forge/NeoForge 1.18.2–1.21.8; All Rights Reserved; about 1,005,000 downloads. Slide Show Pro is a BSD-3-Clause projector for 1.16.4–1.21.8 — [WATERFrAMES](https://modrinth.com/mod/waterframes), [Slide Show Pro](https://modrinth.com/mod/slide-show-pro)

Vehicles:

- Automobility: customisable, functional cars; Fabric/Forge/NeoForge/Quilt 1.18.2–1.21.1; MIT; about 5.68 million downloads. An unofficial Fabric port covers 26.1–26.3 (MIT) — [Automobility](https://modrinth.com/mod/automobility), [Unofficial Port](https://modrinth.com/mod/automobility-unofficial-port)
- Hoverboards: "Rideable, dyeable hoverboards with glowing light trails"; Fabric/Forge/NeoForge 1.20.1–26.3; All Rights Reserved. HoverBoard: MIT, Fabric/NeoForge 1.21.10–26.3 — [Hoverboards](https://modrinth.com/mod/hoverboards), [HoverBoard](https://modrinth.com/mod/hover-board)
- Sonic Cycle: a Tron-inspired motorcycle; 1.21–1.21.1; All Rights Reserved — [Modrinth](https://modrinth.com/mod/sonic-cycle)
- Immersive Vehicles content packs include one cyberpunk-styled pack, Syndicate Motor Foundry, but only for 1.12.2–1.16.5 — [Modrinth](https://modrinth.com/mod/syndicate-motor-foundry)
- Others: Trep's Cars (Fabric 1.20.1, MIT), Terracarts (Fabric 1.21.11–26.3, custom licence), Immersive Aircraft (1.16.5–26.2, GPL-3.0-only, about 15.7 million downloads). Project Night City depends on "DragN's Valiant Vehicles" for its traffic — [Trep's Cars](https://modrinth.com/mod/treps-cars), [Terracarts](https://modrinth.com/mod/terracarts), [Immersive Aircraft](https://modrinth.com/mod/immersive-aircraft), [Project Night City](https://www.curseforge.com/minecraft/mc-mods/project-night-city-cyberpunk)

Vermin and street life:

- Rats: rats spawn at night, flee players, dig through wooden walls, steal food and seeds from chests and squeeze through fences; Forge/NeoForge 1.12.2–1.20.1 (needs Citadel); LGPL-3.0-only; about 388,700 downloads; no versions after 1.20.1 listed — [Modrinth](https://modrinth.com/mod/rats)
- Felix's rats: tameable rats that "will spawn in any structure"; Fabric/Quilt 1.21.6–26.2; MIT — [Modrinth](https://modrinth.com/mod/felixs-rats)
- Others: RAT's Mischief (Fabric/Quilt 1.19–1.19.2, about 132,300 downloads), Rats Pack (NeoForge 1.21.1), a cockroach mod (Forge/NeoForge 1.20.1–1.21.8, MIT), Pigeons! (Forge 1.20.1, MIT) and Pigeons ReForged (NeoForge 1.21.1, MIT). Silver Rat Pack is a resource pack that reskins silverfish as rats (MIT; needs EMF+ETF or OptiFine) — [RAT's Mischief](https://modrinth.com/mod/rats-mischief), [cockroach mod](https://modrinth.com/mod/terror-cockroach), [Pigeons!](https://modrinth.com/mod/pigeons), [Silver Rat Pack](https://modrinth.com/resourcepack/silver-rat-pack)

Vending machines and street furniture:

- Trank-O-Mat: two soda vending machines, 20+ cans (10+ with effects), daily automatic refill; Fabric/Forge/NeoForge/Quilt 1.18.2–1.20.4; MIT; about 14,400 downloads — [Modrinth](https://modrinth.com/mod/trank-o-mat)
- "vending machine" (NeoForge 1.21.1, CC-BY-4.0) and CurrencyCraft (Forge 1.20.1; vending machines, ATMs, cash registers; All Rights Reserved) — [vending machine](https://modrinth.com/mod/vending-machine), [CurrencyCraft](https://modrinth.com/mod/currency-craft)
- Road and street sets: TrafficCraft (roads, traffic signs and lights; 1.18.2–1.21.1; GPL-3.0-or-later; about 178,800 downloads), JINZAI Traffic lights (about 160 lights and poles; MIT), Saro's Road Signs (1.16.5–26.3), Japan Props (Japanese street props; 1.12.2–1.20.6; CC-BY-NC-ND-4.0) — [TrafficCraft](https://modrinth.com/mod/trafficcraft), [JINZAI Traffic lights](https://modrinth.com/mod/jinzai-traffic-lights), [Saro's Road Signs](https://modrinth.com/mod/saros-road-signs), [Japan Props](https://modrinth.com/mod/japan-props)
- Graffiti: "Graffiti" (paint on any block surface; Fabric/NeoForge 1.21.1) and StickerBomb! (stickers; Fabric 1.21.8; MIT) — [Graffiti](https://modrinth.com/mod/rtgraffiti), [StickerBomb!](https://modrinth.com/mod/stickerbomb)

Cyberpunk gameplay mods (context, not decoration):

- Zoe Isn't Cyberpunk (implants, weapons, mobs, two bosses, "building blocks"; Forge 1.20.1; Apache-2.0), Project: Edgerunner (cyberware; Forge 1.20.1; CC-BY-NC-SA-4.0), Create: Clockware Augments (NeoForge 1.21.1; MIT) — [Zoe](https://modrinth.com/mod/zoe-isnt-cyberpunk), [Project: Edgerunner](https://modrinth.com/mod/project-edgerunner), [Clockware](https://modrinth.com/mod/clockware)

Resource packs:

- On Modrinth, the top "cyberpunk", "neon", "futuristic" and "sci-fi" resource-pack hits are fonts, HUDs, hotbars, loading screens, skies and weapon retextures; none is a full cyberpunk block retexture. The nearest is "Futuristic" (new textures and details on various blocks; 26.2–26.3; CC-BY-NC-ND-4.0; 378 downloads) — [Modrinth resource pack search](https://modrinth.com/resourcepacks?q=cyberpunk), [Futuristic](https://modrinth.com/resourcepack/futuristic-pack)
- The cyberpunk maps that look best lean on shaders (Solas, RTX) or ship their own pack (Hopelight City) — [Sportskeeda](https://www.sportskeeda.com/minecraft/minecraft-player-showcases-beautiful-cyberpunk-city-build), [itch.io](https://upsilo-deephaser.itch.io/minecraft-cyberpunk-map)

### Inferences
- New custom blocks a cyberpunk mod most needs, ranked by how often independent mods add them and by the absence of a vanilla substitute: (1) emissive neon in full colour: tubes/strips and flat panels in 16 colours, switchable; (2) neon letter/symbol sign blocks that tile into large signs; (3) hologram blocks (translucent, emissive, non-solid); (4) wall clutter: air conditioners, vents, fans, pipes, cable runs, junction boxes, security cameras; (5) vending machines and screens/billboards; (6) rusted or worn metal variants and roller doors; (7) street furniture: lamp posts, dumpsters, barriers. Vanilla covers dark structural blocks well, so those are not needed.
- For a GPL-3.0 mod, optional tag-pool compatibility is the only route to nearly all of these mods (All Rights Reserved content cannot be copied). The permissive ones worth pooling are Ytones (MIT), Automobility (MIT) and, for 26.x, Assorted Hangeables (GPL-3.0-only).
- BetterBlockZ and Block Pack are the two large, current, multi-version decoration mods with explicit cyberpunk/neon content (about 410k and 499k downloads); they are the most valuable optional pools on 1.20.1 and 1.21.1.
- No single mod covers "simple drivable hover vehicle" across the target versions; Hoverboards (1.20.1–26.3) is the widest.
- Rats has no release after 1.20.1, so vermin on newer lines needs either Felix's rats (Fabric only) or a mod's own mob.

### Gaps
- Planet Minecraft could not be fetched, so popular cyberpunk maps and texture packs hosted there (and their download counts, version support and usage terms) are missing. This is where most Java cyberpunk resource packs would be.
- CurseForge has no open search API; only four pages were read. Mods such as "City Craft" (streets and signs, 1.20.1) and "Cyberforge: 4077" were seen in results but not examined.
- Licence terms for Elysium Fire's map and whether its download is still live were not confirmed.
- I could not confirm which Minecraft versions of Mel's DeCo, Block Pack or BetterBlockZ include the neon/hologram blocks specifically.

## 5. Procedural cyberpunk or futuristic city generators, and what players say

### Takeaway
I found no established worldgen mod or datapack that generates a cyberpunk city procedurally. The field is The Lost Cities (ruined modern cities, data-driven, 11.7 million downloads) and its add-ons, one very new Cyberpunk 2077 mod that generates a city around spawn (under 1,000 downloads), and a few city datapacks. Direct player feedback could not be retrieved; the add-ons that became popular show what players wanted on top of the base generator: better lighting and street furniture, more building variety, interiors, and performance.

### Cited Findings

- The Lost Cities (McJty): replaces the Overworld with an abandoned city; Fabric, Forge, NeoForge; 1.10.2–26.3; MIT; about 11.67 million downloads. Cities are profile-driven, with data-driven buildings, palettes, city styles and world styles for pack authors — [Modrinth](https://modrinth.com/mod/the-lost-cities), [lostcitiesmod.com](https://www.lostcitiesmod.com/)
- Searches found no cyberpunk profile or style pack for it: Modrinth returns nothing for "cyberpunk city" or "futuristic" among datapacks, and nothing for "futuristic city" or "cyber city" among mods (Modrinth API, 2026-11-23) — [Modrinth datapack search](https://modrinth.com/datapacks?q=cyberpunk%20city)
- Lost Cities Modern Tweaks (MIT; 1.20.1–26.3; about 3.66 million downloads) lists its changes: torches replaced by lanterns, new street and highway designs with lamp posts, more railway detail, more detail on existing buildings, more roof variations, more park designs, redesigned fountains, more building palettes, a factory multibuilding, new building designs, biome-specific city styles, and touched-up interiors for shopping and town centres — [Modrinth](https://modrinth.com/datapack/lost-cities-modern-tweaks)
- A "Lights Off Edition" of that pack exists for players who want no light sources (about 45,300 downloads) — [Modrinth](https://modrinth.com/datapack/lost-cities-modern-tweaks-nolighting)
- LC²H is a multithreading add-on for Lost Cities advertising "massive cities, lightning-fast", C2ME compatible (Forge 1.20.1–1.20.6; about 23,300 downloads) — [Modrinth](https://modrinth.com/mod/lc2h)
- Pomkots World: a Lost Cities add-on generating "a sci-fi flavored, post-apocalyptic world" with heavily decayed cities, industrial factory zones, derelict ports, ruined mega-solar facilities, military bases and scattered ruins; Forge 1.20.1; self-described as "super alpha", with "Many structures … still pretty empty inside (especially interiors)"; about 19,200 downloads — [Modrinth](https://modrinth.com/mod/pomkots-world)
- ChaosZPack [Lost Cities]: 16 hand-built structures (fire station, shops, restaurant, gas station, skyscrapers) with custom loot tables, reusing buildings from the OWZA map with modded blocks; Forge 1.20.1; about 107,700 downloads — [Modrinth](https://modrinth.com/mod/chaoszpack-lost-cities)
- Project Night City – Cyberpunk: a Forge 1.20.1 mod with a world type "Night City: Afterlight" that generates "a city centered around your starting spawn" with Arasaka and Militech headquarters, districts, bars, markets, apartments, parks and ripperdoc clinics, plus NPC traffic, police, a six-tier wanted system and fixer contracts; requires Project: Edgerunner, Night City Mobs, DragN's Valiant Vehicles and Pehkui; All Rights Reserved; 971 downloads; updated 2 November 2026. The page does not say whether the city is procedural or a fixed layout — [CurseForge](https://www.curseforge.com/minecraft/mc-mods/project-night-city-cyberpunk)
- Endless City (datapack, also packaged for loaders; 1.20–1.21.5; about 14,900 downloads): an infinite city replacing the world, with randomised road structure, wood made scarce, a deepslate layer with trial chambers and strongholds, and a "massive superstructure" containing almost every block — [Modrinth](https://modrinth.com/datapack/endless-city)
- Walled City Structure (datapack; 1.21.10–26.3): a Kowloon Walled City-inspired structure in badlands biomes, filled with illagers and loot — [Modrinth](https://modrinth.com/datapack/walled-city-structure)
- In coverage of player builds, any futuristic city is read as cyberpunk by viewers ("any futuristic city makes anyone think of Cyberpunk"). Snippet only — [Sportskeeda](https://sportskeeda.com/minecraft/minecraft-player-builds-large-futuristic-city-inspired-cyberpunk-halo)

### Inferences
- A procedural cyberpunk city generator would be close to unique. The only direct competitor is a days-old 1.20.1 mod tied to a specific franchise and a stack of dependencies.
- Indirect evidence of what players want from a city generator, from which add-ons gained downloads: richer streets (lamp posts, highways, rail), more building and roof variety, palettes per biome, finished interiors, loot per building type, an option for darkness, and generation speed. "Empty interiors" is acknowledged as a weakness by an add-on author.
- The Lost Cities' model (palettes and styles as data) matches CityWorld's palette-tag direction; a cyberpunk style delivered as palette data plus a small set of custom emissive blocks would fit what that community already does.

### Gaps
- No player comments were retrieved. Reddit (r/feedthebeast, r/Minecraft) is blocked from this environment, and Modrinth has no comment API. The "what players like or miss" question is answered only by inference from add-on popularity. CurseForge comment sections for The Lost Cities and Lost Cities Modern Tweaks would be the place to read real feedback.
- Bedrock Marketplace cyberpunk city content and Chinese-language modpacks were not searched.
- Whether Project Night City's city is procedural is unknown.
