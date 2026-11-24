# CityWorld: Cyberpunk — the plan

Working title; the name, the mod id and the licence are yours to settle (section 9). Started 2026-11-23, the
night of the 7.3.0 release. This file is the living plan: your brief, what the research says, who owns what,
which CityWorld hooks exist and which are missing, the build order, and the running list of obstacles.

## 1. The rule

**The blocks are the mod's own flash. How they are used in the city, and how the city is shaped, goes through
CityWorld's public hooks only.** (Your words, 2026-11-23: "how those blocks get used/integrated and the city
controlled should all be public"; "anything we can't do, we add [to] cityworld, and anyone can do it too".)

So this mod never imports CityWorld's code or reaches into it. It ships blocks and a datapack. When the city
needs something data cannot say, the answer is a new documented hook in CityWorld, and then this mod uses it
like anyone else would. The mod is the worked example for other modders, and building it is how we find the
obstacles they would hit. Every obstacle goes in section 8 with how it was resolved.

## 2. Your brief, collected

- **Theme:** Blade Runner (old and new), Cyberpunk and its game spin-offs, Shadowrun (a pack with this city,
  fantasy characters and sci-fi classes).
- **City:** mostly run-down urban sprawl: apartment blocks, high streets, streets of kiosk vendors, alleys with
  dumpsters and garbage piles. Now and then a clean "high class" area: dark glass for posh accommodation and
  corporate headquarters, and the odd neo-pyramid corporate building. Messy industrial areas.
- **Shops:** street docs, cyberdeck retailers and the like.
- **Street dressing:** neon with cabling and clutter; cables across streets; cables to signs.
- **Flicker:** some lights flicker, with a config switch so people with photosensitivity are not affected.
- **Vehicles:** maybe simple drivable sci-fi vehicles (no fuel).
- **Vermin:** rat mobs, or support for one of the rat mods.
- **Blocks:** metals, stones, panels, glowing neon signs, billboard blocks. Multi-block billboards and video
  walls that join up and play GIFs, or video if possible (flash, not the core).
- **Furniture:** modern sets in three tiers (run-down, high-class, corporate office): computers, screens, TVs,
  laptops, server racks.
- **World:** less nature and countryside, more highrise and midrise.
- **Reference mods** (1000 Cyberpunk City Signs, Neon Signs Unlimited, Neon Alley): inspiration only. All three
  are all-rights-reserved; nothing of theirs is copied or depended on. What they do, as ideas, is in section 6.

## 3. What the research says (the short version)

The full report is `docs/research/REPORT.md` (107 sources), with the five sets of notes beside it.

- **The look is three operations on an ordinary city**, not a building style: *retrofit* (services, ducts and
  signs bolted on to older buildings), *stratify* (megastructures and one clean corporate landmark over a dark
  street that is little more than a service alley), and *light by commerce* (signs and screens are the lamps,
  seen through rain and haze).
- **Districts are the ones CityWorld already has**, read differently, plus three dials per district: wealth and
  security, condition, and street clutter. Clutter rises as wealth falls; the richest places have the emptiest
  streets.
- **Four forms need new structure:** the megabuilding (a podium, stacked residential sections around a hollow
  court), the corporate landmark (one strong solid, a bare plaza, the tallest thing for a long way), the
  walled-city block (no setbacks, overhanging upper floors, 1 to 2 block alleys, a shared roof height), and the
  market street or market roundabout.
- **Signs start above head height.** Only small neon is at shopfront level; the street needs few ordinary lamps.
- **Vanilla can build the dark city but cannot light it:** there is no blue, purple or magenta light source and
  no emissive coloured block. That is the first thing the mod's blocks are for.
- **Flicker limit:** no more than three flashes a second, which is an on-off cycle of 8 ticks or longer. Red
  signs stay steady. A "failing tube" is two or three blinks, then steady. Everything in view should change on
  one beat, so an animated texture (which is in phase everywhere) is both the cheapest and the safest way.
- **Video:** GIFs need no native code. Real video means someone else's media mod, which can only ever be
  optional (their licences and version coverage rule out bundling).
- **Nobody has built this.** No established procedural cyberpunk city generator was found.

## 4. Who owns what

| Thing | Owner | How it gets into the city |
|---|---|---|
| Building materials (metals, concretes, dark glass) | Mod (blocks) | CityWorld palettes: tags per building part, per district, in the mod's palette set. **Built tonight.** |
| Neon blocks | Mod | Palettes today (lit corner columns); a "trim" palette part for neon strips is a gap (5.3) |
| The world type, less nature, taller towers | Mod (datapack) | A world preset plus a settings entry. **Built tonight.** District mix as data is a gap (5.4) |
| Run-down versus clean districts | Mod (datapack) | Palettes by district (built). Decay by district is a gap (5.5) |
| Neon signs, shop signs, billboards | Mod (blocks with a design id) | CityWorld `cityworld:spawn` (blocks with data, by lot/district), schematics and fit-outs. Sign placement on facades by rule is a gap (5.6) |
| Cables between buildings and across streets | Mod (a cable stored on its anchor block) | Nothing in CityWorld places a thing that spans two lots. Gap (5.7) |
| Alley clutter (dumpsters, bags, AC units, vents, pipes, vending machines) | Mod (blocks) | `cityworld:spawn` and the decor pools; alley-specific placement may need a pool (5.8) |
| Furniture in three tiers; computers, screens, server racks | Mod (blocks) | CityWorld furniture pools by role, the furniture data map, the vocabulary file. By-tier and by-district pools are a gap (5.9) |
| Custom buildings (megabuilding, pyramid, market street) | Mod (schematics, later building kinds) | Schematics from a mod jar are a gap (5.2); building kinds as data is CityWorld's `BUILDING-DATAPACKS-PLAN.md` |
| Shop kinds and names (street doc, cyberdeck shop, noodle bar) | Mod (datapack) | Shop trades are fixed in code today. Gap (5.10) |
| Street and district names | Mod (datapack) | `naming` settings (exists) |
| Vehicles | Mod (entities), or another mod's | `cityworld:vehicle` registry (exists; built for two car mods, to check for a third) |
| Rats | Mod or a rat mod | `cityworld:spawn` for placed ones; the settings' `mobs` lists for spawners (exist) |
| Loot | Mod (datapack) | Loot tables and their `_extra` hooks (exist) |
| Flicker, video walls, the look of glow | Mod only | Nothing to do with CityWorld: client rendering and a config switch |

## 5. CityWorld hooks

**Exist already and are enough:** world presets and settings entries; per-part palettes; block substitutes;
the furniture pools, data map and vocabulary; `cityworld:spawn`; schematics from the config folder with sidecar
options (district family, odds, `Biome:`, driveways); schematic fit-outs; the vehicle registry; loot tables;
naming; the structure switches; the find/lot API.

**Built tonight** (CityWorld branch `hooks-7.4`, local, for 7.4):

1. **A palette set per world type** (`world.paletteSet`): a world whose settings name a set reads
   `#cityworld:palette/set/<set>/<part>` first. Without it, a mod's palettes would have changed every Modern
   world on the install.
2. **Palettes by district:** `palette/district/<district>/<part>` and
   `palette/set/<set>/district/<district>/<part>`. Without it, the corporate core and the slums are built from
   the same pool.

**Needed, in the order I would build them:**

- **5.2 Schematics from a mod jar.** Today schematics come from CityWorld's own jar and the player's config
  folder; a mod cannot ship buildings. One loader change. Blocks every custom building, so it is first.
- **5.3 More palette parts:** `building/trim` (a course of neon or panel at each floor line), `sign/board`,
  `street/lamp`, `skybridge/deck`. Neon strips on towers need the first.
- **5.4 District mix as data.** Which district a platmap becomes is a fixed ladder in code, read from how much
  of it is wild. Tonight's world uses the one existing dial (`world.ruralnessLevel`, set negative) and I will
  have the measured mix by morning. If it is not urban enough, the ladder's steps become settings.
- **5.5 Condition by district:** decay and overgrowth are one setting for the whole world. "Run down, but the
  corporate core is clean" needs them per district.
- **5.6 Facade dressing by rule:** a pool of things CityWorld hangs on a building's street face at a given
  height band (blade signs above head height, lightboxes over shopfronts, AC units and ducts higher up). This
  is the "retrofit" operation, and the biggest single contributor to the look after materials.
- **5.7 Things that span lots:** a cable or banner from one building to the one across the street. CityWorld
  draws skybridges between towers already, so the planning half exists; the hook is a data-driven version.
- **5.8 Alley and kerb pools:** clutter pooled by where it goes (alley, kerb, rooftop), like the decor pools.
- **5.9 Furniture by set and district:** the palette-set idea applied to the furniture pools, so the three
  tiers land in the right districts.
- **5.10 Shop kinds as data:** new trades with a name, a sign, stock and fittings.
- **5.11 Building kinds as data** (megabuilding, corporate pyramid, market street): the existing
  `BUILDING-DATAPACKS-PLAN.md` in CityWorld; the pyramid and megabuilding are its test cases now.

## 6. The mod

**Done tonight:** the project (NeoForge 1.21.11 first, built like your Zoo mod), 23 placeholder blocks from one
table (`scripts/gen_blocks.py`: dark metal panel, gunmetal plating, ribbed steel, carbon panel; smoked,
corporate and amber glass; grimy, dark and stained concrete, grimy tiles; rusted panel, rusted ribbed steel,
patched sheet metal, vent grille; neon in pink, cyan, purple, green, amber, red, blue, white), a creative tab,
and the datapack (`scripts/gen_data.py`: 48 palette tags by district, the settings entry, the world type).
The textures are drawn by code so the city can be judged before anyone paints; replace a PNG and mark the block
`"art": "hand"` and the generator leaves it alone.

**Next batches, roughly in order:**

1. **Neon that reads as neon:** thin strips and tubes (not full cubes), corner and edge pieces, in the eight
   colours. Real light level plus full-bright faces. One block type, colour as a block state where it can be.
2. **Signs:** one sign block holding a design id (the picture comes from a resource pack, the definition from
   a datapack), mounted on a wall, a bracket, a post or hung; lit or unlit per design. The idea the reference
   mods share, done so worldgen can place a specific sign.
3. **Clutter:** AC unit, duct and pipe runs, vent, dumpster, rubbish bags, crates, vending machine, satellite
   dish, water tank, steam vent.
4. **Cables:** a cable stored on its anchor block (with where its other end is), so a schematic, a spawn rule
   or CityWorld's future span hook can place one. The reference mod keeps cables as loose world data, which
   worldgen cannot place.
5. **Furniture:** three tiers; terminal, monitor, wall screen, laptop, server rack, plus the usual roles.
6. **Billboards and screens:** small ones as tiles; big ones as one controller holding a design id and a size.
   Animated designs as animated textures (the safe flicker rule comes free). GIF loading from a resource pack
   after that. Video only as optional support for someone else's media mod.
7. **Vehicles and rats:** after the city reads right.

**Technical choices the research settled:**

- Glow: give the block a real light level (it survives shader packs best) and make the faces full-bright with
  the model key each version understands. The key differs per version; the generator writes the right one.
- Flicker: animated textures on a shared beat, 8 ticks or slower, red steady, and a client option named for
  its effect ("Animated signs: on / steady").
- Designs are data: an id in the world, the definition in a datapack, the pixels in a resource pack.

## 7. The world, as generated tonight

`cityworld_cyberpunk:cyberpunk`: CityWorld's Modern behaviour (subway, malls, shops, furniture), its own
settings entry (60 floors, `ruralnessLevel` -0.2, skybridges on, palette set `cyberpunk`) and its own palettes:
carbon and dark metal with corporate glass in the highrise core, concrete and plating in the midrise, rusted
and patched sheet in the lowrise and neighbourhoods, lit corner columns on some towers.

**Measured, headless (seed 8675309, CityWorld branch `hooks-7.4`):**

- A 17 by 17 chunk area at spawn generated with no failures and the mod's blocks in its buildings: about 301,000
  dark concrete, 102,000 grimy tiles, 83,000 dark metal panel, 46,000 gunmetal plating, 45,000 corporate glass,
  24,000 grimy concrete, 15,000 smoked glass, 14,000 carbon panel, 7,000 ribbed steel, 5,000 amber glass; neon
  as corner columns is rare (234 cyan, 78 green).
- District mix over 576 platmaps (each 160 blocks square), against plain Modern on the same seed:

| District | Modern | Cyberpunk (`ruralnessLevel` -0.2) |
|---|---|---|
| Highrise | 27 (5%) | 95 (16%) |
| Midrise | 32 | 59 |
| Municipal | 15 | 27 |
| Construction | 16 | 14 |
| Industrial | 17 | 14 |
| Lowrise | 56 | 38 |
| Neighbourhood | 64 | 71 |
| Farm | 78 | 94 (16%) |
| Outland | 11 | 45 |
| Nature | 258 (45%) | 119 (21%) |

  So the one existing dial works as far as it goes: three and a half times the highrise, nearly twice the
  midrise, half the wild land. But it only slides every platmap along the same fixed ladder, so farms and
  outland grow too, and it cannot say "no farms, more industry". That needs the ladder as data (5.4).
- Not seen: any of it in a client. The textures, the glass, the glow and the world type's entry in the list are
  unverified until someone opens the game.

## 8. Obstacles and how each was resolved

| # | Obstacle | Resolution |
|---|---|---|
| 1 | A mod's palettes apply to every Modern world: palettes are keyed by CityWorld's built-in styles, and a mod cannot add a style | CityWorld hook: `world.paletteSet` (built, branch `hooks-7.4`) |
| 2 | One palette for every district: no way to make the core and the slums differ | CityWorld hook: palettes by district (built, same branch) |
| 3 | Finding the district of a building from inside the palette pick would re-plan the district being planned | The lot passes its own district in; documented in the code so the next person does not try the other way |
| 4 | "Less nature" has one dial, and its documentation only mentions making a world more rural | A negative value works (measured, section 7) but only slides the fixed ladder: farms grow with the towers. CityWorld's docs should say negative is allowed; real control is hook 5.4 |
| 5 | Neon has nowhere to go: no palette part is a trim or a strip | Stop-gap: neon as some towers' corner columns. Hook 5.3 |
| 7 | No way to ask "what mix of districts do my settings give?" without generating a world | `-Dcityworld.probe=survey:schematics:<n>` prints platmaps by district as a side effect; it deserves a name of its own and a line in the modder docs |
| 6 | The model key for full-bright faces is different on almost every Minecraft version | The block generator will write per-version models; 1.21.11 only so far |

## 9. Yours to decide

1. **Name and mod id.** "Cyberpunk" is a genre word but also a trademark in games; the id is in every data path,
   so it should be settled before the first release. Working id: `cityworld_cyberpunk`.
2. **Licence.** CityWorld is GPL-3.0-only; the Zoo mod is MIT. Nothing here copies CityWorld's code. Set to
   "All Rights Reserved" as a placeholder until you choose.
3. **Minecraft versions.** Started on 1.21.11 (your test instance). All six lines, or fewer?
4. **Art.** Code-drawn placeholders now. Paint over them, or keep generating and tune the generator?
5. **Vanilla land or CityWorld's own land?** Tonight's world is CityWorld's own land (continuous city). The same
   palettes would also work with cities-apart on vanilla land.
6. **How ruined?** A cyberpunk city is occupied, not abandoned: I have left decay off. Per-district decay (5.5)
   is how the slums would get it.
