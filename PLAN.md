# CityWorld: Cyberpunk — the plan

Started 2026-11-23, the night of the 7.3.0 release. GPL-3.0-only. This file is the living plan: your brief, what the research says, who owns what,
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
- **2026-11-25, after the cables:** ducts and pipes that join AC units and other boxes with vents; fewer AC
  units ("AC acne"); a flat vent plate that joins its neighbours; more cables in varying thicknesses, in clusters,
  from point to point on one building, at angles (vertical especially), several from one point ("like Immersive
  Engineering's wires and relays"); a real satellite dish (a square plate at an angle on a stick, a pokey bit in
  the middle) and aerials (vertical and Yagi); market stalls had vanished (the slab paving gave them nothing to
  stand on: raise the rows round the stalls). **Still to build:** food trucks and small static kiosks in the
  markets (his references: a counter kiosk with neon, stools and a canopy; a battered blue truck with a serving
  hatch, an awning and a neon name board).
- **Same day:** the bins showed no inside when the lid lifted (now lined, with rubbish below the rim); "need fence
  gates to match the metal fences" (nine gates, one per fence; the fences join them; in the look's gate pool).
- **His second look, same afternoon (eleven screenshots):** fire escape railings were a dot in the middle of the
  block ("better if railings were like Macaw's railings and balconies, on the edge of the block ... and the same
  stair railings on the steps") and a ladder was blocked by a landing; the dish "is great, just a tiny gap
  connecting stick to dish"; stalls "need to be taller so people can fit under the awning"; cables "went a bit
  wrong here ... a lot connecting below head height ... would be ok if it was all overhead"; a junction box in the
  middle of a roundabout; parks "attract a lot of girders" and "not seen much horizontal truss"; wall decor "seems
  to stop part way up. It's ok for signs, but the other stuff should be all the way up"; a bin on a bridge, and
  "wooden bridges need to be road not wood surface". All done the same day (obstacles 43-50).
- **His third look, that night ("all the fixes from last batch looking good"):** "can the bridge sides also get
  the new paving slab, and the kerb continuing, and the dotted lines"; "z-fighting on the market covers, right
  height now, but can they detect and connect and not overlap; if they connect on corners as well we can do L
  shaped stalls. Also can they come in a few colours, mostly red the lucky colour, but blue green yellow as well";
  "floaty vent boxes on cranes"; "the crane's hook is a lantern: can it be an actual hook, magnetic pickup plate,
  grabbers ... random for each crane; can also use the hooks on the construction crane"; the construction crane's
  torch to be "a slow blinking red warning lamp ... we can put the same lamp on top of tall buildings too"; the
  greebles on the buildings "are feeling good". Then, overnight: "billboards with gifs on them, the flicker,
  kiosks, food trucks, and then seeing if we can include the WATERMeDIA Multimedia API to put a video on a
  billboard too". All built that night (5.21-5.24, obstacles 51-58); section 6c says how each works.

- **2026-11-26, his morning look at the overnight work (video "is working"):** trucks "slightly bigger ... 2 wide,
  4 long and 2.5 tall"; the tea and eats kiosks "are great, but sometimes appear solo which looks lonely ...
  should always be 2 or more" (tech and news may stand alone); "can kiosks and stalls connect on corners as
  well" (the L-stall's counters did not meet); inventory icons for kiosks and trucks "look a little weird";
  flicker "seems very rare ... billboards can sometimes glitch out as well"; festoons "look good, but slightly
  dial the frequency back. Can they flicker sometimes too?"; a roof billboard's "trusswork should go up behind
  the billboard so the billboard is attached to it, not stood on it. Might need a lighter trusswork"; decoration
  on the sides and tops of buildings "stops at 255 blocks high"; "I like the bridges, so we want water, but less
  open sea areas"; "in the shopping areas, can we go full Times Square sometimes. Do we have a shopping
  district?"

- **Same day, afternoon:** trucks "much better", but "move the sign on top towards the side, maybe two, one each
  side: can't read them from street level"; "what's the flicker ratio for neon signs?" (it was none: now about
  one sign in eight has a failing tube); the shopping district "works and looks about right density", with "more
  dumpsters and other clutter in the alleyways ... commerce is wasteful"; "how is the clean wealth/poor slum worked
  out, and can we see it in debug info? I think we need more sleek building designs for the wealthy apartments and
  offices, so the zoning is a bit clearer" (it is the district: F3's `context` line; highrise is now white
  composite, chrome, obsidian and mirror glass with none of the sprawl's wall kit); light truss "to T/cross
  connect"; kiosks and stalls "connect around a corner one way but not the other", kiosk roofs "not line up",
  a "rogue post on the corner", the goods "one L shape, not two rectangles touching"; "decorations inside a
  chimney".

- **Same day, evening:** on "building shapes are still CityWorld's own; changing those would need a new hook":
  "is that something we can do? is there a good way to define a building blueprint in a data file?", then "can we
  go for level 2. I'd like to roll out fire and police stations with next release, so as well as all the API
  stuff, regular city users get something too" and "can we add to the cityfind lot suggestion list hospitals
  and the new fire and police lots". CityWorld got the `cityworld:building` registry (BUILDINGS.md there); this
  mod ships two kinds through it, a corporate spire and executive apartments, as a share of the highrise
  district's picks (`scripts/gen_data.py` `KINDS`), and its world preset is stamped `made_with` 74 so they plan.

- **Later:** "we can replace fire engine with a vehicle if one of the vehicle mods exists" (Immersive Vehicles'
  official fire truck already was; Ultimate Car Mod now gets its transporter in red); "I don't mind occasional
  decor ... just rare and some clean buildings would be fine. That said if it's MEANT to be off and some shows
  that's a bug to check and fix before we allow occasional back in" (it was a bug, obstacle 65; fixed, then a
  rare unit, grille, dish or aerial allowed on highrise: 3 units, 1 grille and 4 dishes in one whole district).

- **Late evening, his look at that build:** "little bit of z-fighting on the canopies, but almost there" (the
  market stall's L: the overhang behind one arm and the overhang behind the other crossed in a square three
  pixels each way inside the elbow; east and west overhangs now sit a hair lower); "fire engines looked good.
  And I can see the corp spire looking sleek"; "truss connects, but looks a bit weird/squished/incomplete" (every
  stub face wore one patch of the texture unturned; each now carries the member's own bracing on, turned to run
  with the stub); "can we make 1 in 6 signs blinkers" (measured first: one in fifty-six, not the "one in eight"
  written down, which had never been counted; now every sign file has a failing twin taking a fifth of its odds: one sign in 5.7, 142 of 810);
  "slightly up the vents/ducts on corp building, tho some should remain clean" (three times the odds, and a
  short riser of duct: 15 units and 14 grilles in one highrise district, most tower faces still bare). The
  police station's two faults ("no back to the cells", "no way upstairs") were CityWorld's.
  Then: "a lot of billboards face towards a wall. Another building or the 'box' walls on top. Might need a
  sanity check for facing there" (obstacle 66: counted, 71 of 204 screens had something within eight blocks in
  front; CityWorld's spawn files got `view`, every billboard file asks for 8, and it is 8 of 173).

- **Overnight 2026-11-26/27:** "Ok bed time. Plow through that list of cyberpunk tasks over night". Built, in
  this order (each seen in the dev client unless it says otherwise): furniture in two tiers with its machines
  (6d below); CityWorld's pools by district, so the towers get the sleek set and the sprawl the worn; the
  hologram block, the plate and its crafting rule; CityWorld's schematic `wrap`, and its statue schematics stood
  as holograms six times in ten; the cable spool (compiled, its two clicks not driven by me); CityWorld's kinds of
  shop and eight of them here (signs read "Cyberdecks", "Street Doc", "Noodle Bar" in a probe); CityWorld's
  square as a building kind and a market square here (14 stalls and 3 kiosks on the first one probed); the
  megabuilding as a building kind (generated, not looked at); rats in the alleys; statues of the people who have
  played, on a plinth; a hover car, parked through CityWorld's vehicle registry (which now takes any mod's entity).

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

**Built so far** (CityWorld branch `hooks-7.4`, local, for 7.4; 1.21.11 only until it is ported):

1. **A look per world type** (`world.look`): a world whose settings name a look reads
   `#cityworld:palette/look/<look>/<part>` first, and a spawn file that lists the look under `styles` applies to
   that world type only. Without it, a mod's palettes and street dressing would have changed every Modern world.
2. **Palettes by district:** `palette/district/<district>/<part>` and
   `palette/look/<look>/district/<district>/<part>`.
3. **Districts re-dealt** (`cities.districtMix`): `"farm": {"industrial": 2, "lowrise": 2, "midrise": 1}`.
   CityWorld still decides where districts fall; the world type says what each becomes. This is "no farms, more
   industry".
4. **Four more places a spawn file can put things** (`at`): `facade` (against a building's outside wall above the
   shopfronts, or `facade:8-20` for your own band), `alley` (the foot of a wall between buildings), `sidewalk`
   (a road's pavement), `roof`. A block with a horizontal facing is turned to face away from its wall. Signs,
   air-conditioners, bins, stalls and aerials need nothing else from CityWorld.
5. **A palette part for trim** (`building/trim`): a course round a building at every floor line; filled with a
   light it is a strip of neon up the tower.
6. **A spawn file's block can leave a property open** (`[design=*]`): any of the property's values, afresh each
   time. One file is every design of a sign.
7. **Buildings in a mod or a datapack:** schematics as datapack files
   (`data/<namespace>/cityworld/schematics/<family>/<name>.schem`, family in lower case), and a sidecar `Look:`
   line that keeps a building to one world type. Tested with a throwaway jar: placed in the Cyberpunk world, not
   in Modern. **The mod has no buildings of its own yet**: this is the door they come through.
8. **Market streets** (`at: "market"`): the roadway of a street that is a market. Every market file agrees which
   streets (the roll belongs to the street), so stalls, crates and cooking fires share them; stalls line both
   sides facing a lane down the middle.

9. **Every pool, for a look** (`#cityworld:look/<look>/<pool path>`, read before the shared pool): our street
   lights, metal fences and railings, without touching Modern.
10. **Block swaps for a look** (registry `cityworld:look_swap`): the catch-all for blocks CityWorld names in code.
   Ours turns every wooden fence post (sign posts, aerials, pit props) into steel or rusty posts.
11. **Palette part `building/post`:** a building's corner posts and roof aerial.
12. **Spawn `row` and `stack`, chest-like pairs and two-high blocks:** side by side along a wall, rows upward,
   chest-type blocks paired, doors and tall blocks stood whole, and the placed blocks joined to each other through
   vanilla's own neighbour shapes. Gives our paired dumpsters, tall vending machines, sign boards and blades.
13. **Pedestrian market streets** (`cities.marketStreets`, palette part `street/pedestrian`): that share of streets
   is paved over at the pavement's level, no traffic; a market file whose odds are no more than the setting
   dresses only those, its stalls in a row along each kerb facing the middle. Ours: one street in five, red setts.
14. **Ruins by district** (`cities.districtRuin`): in a world whose buildings stand, a district's chance of a ruin
   anyway. Ours: 4 to 8% in the poorer districts ("the odd decayed building in the worst slums"), with the
   world's decay embers turned down (`decay.oddsOfDecayFire` 0.03) so a ruin smoulders rather than burns.
15. **The gap between buildings** (spawn `at: "gap"`): an alley cell with another wall facing it a few blocks
   across. Boxes, flattened cardboard, bins, dumpsters there.
16. **Spawn `lift` and `run: "across"`:** a placement raised above its spot, and a row laid away from the wall
   until it meets something (not placed if it meets nothing). Power cables from wall to wall across a gap.
17. **A road mod's centre line in two halves** (`<surface>_half_broken_line` / `_half_line` beside the surface the
   road kit already finds by name): our asphalt kit draws the centre line from two blocks whose stripes meet,
   half a block wide.

18. **Facade cells across a chunk edge:** `facade`, `alley` and `gap` see a wall standing in the next chunk, so a
   building flush with its chunk's edge is dressed on that side (air-conditioners 490 -> 697 in the probe area).
   Known limit: a full block the neighbour's own decoration stood at its edge can count as a wall or not by
   timing.

- **5.15 Spans** (built 2026-11-25, `ea3d15b4`): `run: "span"` places a block on one wall and its partner on the
  wall facing it, up to 24 cells away and across a street into the next chunk, and writes the far end's offset into
  the first block's entity (`cityworld_span`). This mod's cable bracket draws a slung cable from it (a renderer: the
  cable is not blocks). This was 5.7 for cables.
- **5.16 Signs from a pool** (built 2026-11-25): `fittings/sign` and `fittings/hanging_sign` replace every sign
  CityWorld writes (street names, plaques, station boards, shop boards; the wall form by name). This mod fills both
  with its neon signs, whose text starts lit in a neon colour, so CityWorld's text needs no help. Signs inside a
  schematic keep their own blocks.
- **5.17 Quay crane parts** (built 2026-11-25): palette parts `quay/crane_mast`, `quay/crane_arm` (girders here).
- **5.18 Structure pieces from a spawn file** (built 2026-11-25): `structure`, `structure_bottom`, `structure_top`,
  `every` stack a template up a wall while it lasts (fire escapes, ladder and stair kinds).
- **5.19 Wires, more of them** (built 2026-11-25): spawn `fan` (several spans from one bracket: a bundle to far
  ends close together), `spread` (a far end off square: angled across, and up or down), `run: drape` (bracket to
  bracket on the same wall, level, sloping or near vertical); the bracket's block entity also gets
  `cityworld_spans` (every far end, three ints each).
- **5.20 Things stand on slabs** (built 2026-11-25): a bottom slab is a floor for every spot and is made whole
  under what stands on it; a slab market paving is laid whole in the two rows along each kerb.
- **5.21 Bridges carry the street over** (built 2026-11-26): a bridge's pavements are the world's sidewalk slabs;
  palette part `street/bridge_rail`; its centre line and kerbs are two pieces found from the deck slab's id by
  name (`<deck>_half_broken_line`, `<deck>_kerb`), as a road kit's are from its surface.
- **5.22 Cranes and warning lights** (built 2026-11-26): pools `fittings/crane_hook` (one pick a crane, on the
  quay's derrick and let down from a construction crane's jib), `fittings/crane_line`, `light/warning` (the
  construction crane's head, the tip of a roof's tallest mast). Spot kind `roof:n` (a roof at least n up).
- **5.23 Things that stand** (built 2026-11-26): a spawn file's `structure` at a spot that is not a wall's
  (`market`, `sidewalk`, `roof`) stands on the ground, turned to the spot's heading (kiosks, food trucks, stalls
  with a corner, a billboard on legs); a `sidewalk` spot faces its road.
- **5.24 Whole or nothing** (built 2026-11-26): spawn `whole`: all of a `row` and `stack` or none (a screen of
  panels is never a strip of three). And a wall is not a post: a crane's mast no longer takes wall dressing.
- **5.25 A view** (built 2026-11-27): spawn `view`: n cells of open air in front of what is placed, or it is not
  placed; a `structure` stood where there is no heading (a roof) turns to a side that has the view.
- **5.26 Pools by district** (built 2026-11-27): any block pool has a copy for a district, read while a chunk
  there is drawn: `look/<look>/district/<district>/<pool>`, then `district/<district>/<pool>`. Furniture by tier.
- **5.27 A schematic stood as a pack's block** (built 2026-11-27): a fit-out file's `wrap`: every block from a
  layer up placed as the pack's block, which is told the block it stands in for (`cityworld_wrapped`). Holograms.
- **5.28 Kinds of shop** (built 2026-11-27): `cityworld:shop_kind`: a trade under another name, with its own
  counter, mat, wares, stock and keeper, by share, look, style and district.
- **5.29 A square** (built 2026-11-27): a building kind of `"type": "cityworld:square"` is an open paved lot beside
  a road, which every `market` spawn file dresses.
- **5.30 Any mod's own vehicle** (built 2026-11-27): a `cityworld:vehicle` file whose `vehicle` is an entity type
  parks that entity wherever that kind is parked.

### 5.31 to 5.37, from the owner's look of 2026-11-27 (hooks-7.4 `bdd2ceb1` and after)

- **5.31 A building kind's `placement.group`:** kinds that share a group take one roll a district between them
  (CityWorld's own church, synagogue, mosque and temple). Not used by this mod yet.
- **5.32 A building kind's `walls.dressed: false`:** a district's spawn files leave the kind alone. CityWorld's
  places of worship use it, which is what keeps this look's fire escapes and signs off them.
- **5.33 Walls under an overhang:** a `facade` spot may lie up to three cells in under the floors above, where the
  eight cells below it are clear. His megabuilding widens as it rises and was bare below the step.
- **5.34 Statues from skins:** a skin PNG in CityWorld's own list or `config/cityworld/statues/` becomes a
  `statue_<name>` schematic of the Roundabout and Park families; a fit-out's `schematic` may end in `*`
  (`statue_*`), which is how this look stands them as holograms.
- **5.35 Wraps (`cityworld:wrap`):** a tree, a boulevard's trees or a piece of plaza art stood as a pack's block
  that is told what it stands for. This look's holographic trees are now CityWorld's own trees, some of them.
- **5.36 Boulevards (`cities.boulevards`):** a street lined with small trees; all of a street's trees go to the
  `street_tree` wrap together.
- **5.38 Lots by share (`cities.lots`):** `greenhouses` (a crop field under glass, the whole field one house;
  palette parts `farm/greenhouse_frame|glass|light`), `verticalFarms` (the bed stacked three to five high on lit
  decks), `zenGardens` (a park chunk as raked sand, rocks, bamboo, a blossom tree, a pond, a lantern; parts
  `park/zen_ground|rake|rock`), and palette part `farm/soil` (a field's bed in place of farmland).
- **5.37 Fixed in CityWorld, found here:** no vehicle ever parked at a kerb with a road kit that has a kerb piece
  (ours has); a multi-storey car park's top deck counted as a roof.

- **5.39 A park's seats (`#cityworld:fittings/park_bench`, built 2026-11-28):** a stairs-like block in place of
  the wooden stairs a park stands for benches. This mod's `metal_bench` is a stair block, so it turns the corners.
- **5.40 A market in a roundabout's middle (`cities.lots.marketRoundabouts`, built 2026-11-28):** the island
  paved flat, `market` spots round its edge facing in, every market file dresses it (the street's roll answers
  0), and a file can name it (`"lots": ["RoundaboutMarket"]`). Off as CityWorld ships; half of ours.
- **5.41 Across a street (`at: overstreet[:a-b]`, built 2026-11-28):** the road's chunk sees the walls on both
  sides of a street, each up to four cells back from its edge, and draws what crosses: a girder (`run: across`)
  or a wire (`run: span`). A span's bracket and a row's block entities may stand just past the chunk that draws
  them. Measured on the test seed, 21 by 21 chunks: banner brackets 2 to 44, festoon brackets 10 to 96, cable
  brackets 1,380 to 1,961.
- **5.42 A pyramid as a building kind (`"type": "cityworld:pyramid"`, built 2026-11-28):** a stepped pyramid over
  a square of chunks (`placement.width`, 2 to 4; three or nothing where the kind says 3), tiers from the kind's
  palette, stairs up the middle, every tier furnished, lit and looted. `Plats/Urban/PyramidLot`.
- **5.43 `NoLoot` in a schematic's sidecar (built 2026-11-28):** containers that stay as built.
- **5.44 The farm's bed, whole (built 2026-11-29):** with a `farm/soil` palette the bed is that block all over:
  no earth between the rows, no water channels, and what a crop tilled under itself is swept back to the bed.
- **5.45 A glasshouse a player can use (built 2026-11-29):** its walls stand a cell in from the lot's edge with the
  pavement run up to them; a doorway only toward a road; palette part `farm/greenhouse_door` hangs a pack's doors
  in it as a pair; `cities.lots.verticalFarmTiers` (3 to 12) for taller racks.
- **5.46 Hay barns (`cities.lots.barns`, built 2026-11-29):** a field of stacked hay as a barn, hay to the rafters
  and one bay in six barrels of farm produce; palette parts `farm/barn_frame`, `barn_wall`, `barn_roof`,
  `barn_crate`.
- **5.47 Zen garden parts (built 2026-11-29):** `park/zen_step` (a thin piece is laid on the sand), a raked block
  with an `axis` is turned the way the rake ran (along the garden, round each rock), and the garden's tree goes
  through the `tree` wrap like any park tree.
- **5.48 Paintings of every size (built 2026-11-29):** CityWorld hung only one-block paintings; it hangs whatever
  fits the wall it found (every cell clear and backed), bigger ones likelier.
- **5.49 A pyramid's open floors (built 2026-11-29):** furnisher names `cityworld:lobby`, `cityworld:desk_rows`,
  `cityworld:boardroom`: a whole tier as one plan across its chunks, from the furniture pools.
- **5.50 A drive across a slab pavement (built 2026-11-29):** laid in `<surface>_slab` where the road's surface
  has one, level with the pavement; it was full blocks half a step proud.
- **5.51 Roof extras `cityworld:turrets` and `cityworld:tablets`, hall option `rose` (built 2026-11-29):** for the
  synagogue; and a hall under a gable, a dome or a tiered roof is open to it.
- **5.52 A zoo's fence (`#cityworld:fittings/zoo_fence`, built 2026-11-29):** the fence round every pen in place of
  the habitat's own, with the fence's own gate by name; the pen's sign stands outside the fence line.
- **5.53 What flies (registry `cityworld:airborne`, built 2026-11-29):** a structure template in place of CityWorld's
  hot-air balloon or flying saucer, over a base on the ground and on a tether where the file names them.
- **5.54 A hovering spawn structure (built 2026-11-29):** a `structure` at a spot that is no wall's, with a `lift`,
  hangs that far above the spot wherever its cells are open air, and needs no floor.
- **5.55 An airship's dress (built 2026-11-29):** pools `fittings/airship_screen` (a rectangle fourteen by four down
  each flank) and `light/airship` (a strip along each side of the belly), with `light/warning` on nose and tail.
- **5.56 Airships along streets (`cities.lots.streetAirships`, built 2026-11-30):** a share of districts fly one
  over two road chunks end to end, between the buildings; it needs no wild land.
- **5.57 A look's `joined` swaps (built 2026-11-30):** a second map in a `look_swap` file for a block that stands in
  a run (placed joined, or a schematic's fence with another beside it); `swaps` is then for the lone ones.
- **5.58 Spawn `grounded` (built 2026-11-30):** a file keeps to what stands on the ground: no sign or screen on a
  patrol craft, an airship or an aerostat. Ours: every neon sign and billboard file. Cables, ducts and vents may
  still hang there (owner: "kinda cool").
- **5.59 Fit-out `leave_out` (built 2026-11-30):** a schematic kept out of a style or look. Ours: `crops_*`.
- **5.60 `cities.lots.fallowFields` (built 2026-11-30):** off for us; a `farm/soil` palette is the bed of crops
  only; glasshouse and barn doorways in every wall, on a sill over a slab pavement; a ladder up a vertical farm;
  the district's small barn in `farm/barn_wall|roof`.

- **5.61 Car park lamp posts off the aisle (built 2026-12-02):** `ParkingLot` stood its two posts in the aisle,
  where a two-wide block car passes and nothing wider does; a real vehicle in the bay beside one could not back
  out. They stand on the painted lines between bays now. New chunks only.

- **5.62 Multi-storey car parks for real vehicles (built 2026-12-03):** decks re-laid in worlds made with 7.4 (two
  ramp lanes, an aisle of five, bays of five, thin rails); see 6n.
- **5.63 The side of the road (built 2026-12-04):** `CityWorldAPI.drivesOnLeft(level)`: the world's
  `roads.driveOnLeft`, for a mod that drives the streets or draws a vehicle with its wheel on one side. The mod's
  traffic and its cars' handedness follow it (6o).

**Still needed:** nothing on this list. (5.7, 5.11 and 5.12 are 5.41, 5.42 and 5.40.)

**Done since this list was written, or not needed after all:** 5.5 condition by district is
`cities.districtRuin` (built 2026-11-25, in use here); 5.9 furniture by look and district is 5.26; 5.10 shop kinds
is 5.28; 5.13 the wrapper is 5.27; 5.14's parts are reached through the look's pools (`light/street_lamp`,
`fittings/sign`, `fittings/skybridge`).

## 6. The mod

**The first building:** a corporate stepped pyramid, drawn by `scripts/gen_pyramid.py` rather than built in game
(ten tiers on a three-chunk plot, carbon panel and corporate glass, a lit slit up each face, a pad and a steady red
beacon on top, a ladder core inside) and shipped as a datapack schematic with `Look: cyberpunk`. CityWorld plans
it in highrise districts; one generated in the test world with no failures. Its inside is bare floors: furnishing
a schematic is fit-out data, not done yet.

**Since then:** eight neon sign blocks (one per colour, eight code-drawn designs each as a block state, a thin
lit plate against a wall; right-click steps through the designs) and eight clutter blocks (air conditioner,
dumpster, rubbish bags, vending machine, wall duct, satellite dish, market stall, crate stack), all from the same
generator, and 25 spawn files that place them (facades, alleys, pavements, market streets, roofs).

**Done the first night:** the project (NeoForge 1.21.11 first, built like your Zoo mod), 23 placeholder blocks from one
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

### 6b. Your two later ideas

**Holographic blocks.** Your idea: any placeable block can have a holographic copy (non-solid, about half
see-through, blue-tinted, a light glow and glitch), made by combining a holographic plate (quartz and redstone)
with the block, using up the plate and not the block; holograms cannot be used in recipes; statues, monuments
and the player schematics are sometimes holographic.

How I would build it: **one hologram block that remembers which block it is showing**, drawn by its own renderer
(translucent, tinted, full-bright, with the glitch as a texture animation on the shared safe beat). It has no
collision, so "non-solid" is free, and it works for every block in the game, modded ones included, without
touching them. WoodDye's fireproofing is a property of the position, which suits a flag but not this: making an
arbitrary block non-solid at one position needs hooks the loader does not give. Because the hologram is an
ordinary block with data, worldgen can place it, and a holographic statue is a schematic pasted through hook
5.13. The crafting rule (plate consumed, block kept, result unusable in recipes) is a special recipe in the mod.
Mod only, apart from 5.13.

**Player statues made in game.** Your idea: build the statue from a player's skin in game (as the old web page
did) and have statues of people who have played appear, the way ZombieMod's Ghost wears the face of a real
player.

How I would build it: ZombieMod already solved "who has played here" with its `KnownPlayers` record (and a seed
list for a new server, since a profile cache cannot be listed). The same record, plus each player's skin image
fetched once in the background when they join and kept with the world, gives the pixels. A statue is then the
skin mapped block by block onto the player shape (32 blocks tall at one pixel per block), each pixel to the
nearest-coloured block from a palette tag. Two things to decide: whether this lives in CityWorld (it already
places monuments and your player schematics) or in this mod; and a config switch, since it shows real players'
names and skins. A holographic one is the same statue through the hologram block.

**Technical choices the research settled:**

- Glow: give the block a real light level (it survives shader packs best) and make the faces full-bright with
  the model key each version understands. The key differs per version; the generator writes the right one.
- Flicker: animated textures on a shared beat, 8 ticks or slower, red steady, and a client option named for
  its effect ("Animated signs: on / steady").
- Designs are data: an id in the world, the definition in a datapack, the pixels in a resource pack.

### 6c. Screens, flicker, kiosks and trucks (built 2026-11-26)

- **Billboards.** One block, `billboard`: a thin panel. Panels side by side and one above another, facing the same
  way, are one screen; each draws its piece of one picture (`client/BillboardRenderer`). The picture is picked for
  the screen's shape (a wide board a wide picture) and place; using a panel steps the screen to the next (sneak:
  back). The mod ships ten animations drawn by `scripts/billboards.py` (every brand made up). **Your own:** drop
  `.gif`, `.png` or `.jpg` files in `config/cityworld_cyberpunk/billboards/` and press F3+T (a README is written
  there on first run); a resource pack can ship them under `assets/<ns>/billboards/`. In the city they are spawn
  files: rows and stacks of panels on walls (`whole`), and a board on legs on a roof (a template).
- **Flicker.** Failing neon blocks (`failing_<colour>_neon`, not red) blink two or three times and hold, on two
  slow shared beats; the warning lamp pulses; one screen in four dips twice every few seconds. Nothing changes
  faster than an on-off of eight ticks. **Steady lights** (Mods > CityWorld: Cyberpunk > Config) stops all of it:
  still textures, no dips, and screens hold one frame.
- **Kiosks.** `kiosk`: a booth two blocks high with a counter, a canopy and a lit name board, in four trades
  (`kind`); booths side by side share a wall. Stools are their own block. Templates stand them in markets and on
  pavements, singly and in pairs.
- **Food trucks.** `food_truck`: six blocks (cab, body, rear; two high), in three liveries. The item parks the
  whole truck and breaking any part takes it all. A template parks one in a market, its hatch to the street.
- **Festoon lights.** `festoon_bracket`: the cable bracket under another name; its wire is thin and carries a bulb
  every block or so (warm on one string in three, mixed colours on the rest). Spawn files string them across the
  alleys and the poorer districts' streets with the same `run: span` the cables use. A spool item for players to
  string their own cables and lights is still to build.
- **The shopping district and less sea (2026-11-26).** CityWorld had no shopping district (in its urban districts
  about a building in four rolls as a store; malls stand at the edge of town), so it has one now: `shopping`,
  dealt only by `cities.districtMix`. This look deals two in every 25 of the flat-land districts and dresses it
  as a square of screens (`square_*` spawn files: billboards of every shape up the walls, over the windows too,
  sign boards, festoons, kiosks, boards on the roofs). `cities.oceans.seas` 0.8 fills in the shallows: the
  ordinary seas go from about 15% of the land to 5%, and the deep oceans are rarer.
- **Video.** With the **WATERMeDIA** mod (3.x) and its binaries installed, a screen plays video: use a book on a
  screen (its first page is the address: a URL or a file under the game folder), or list addresses in
  `config/cityworld_cyberpunk/billboards/videos.txt` and one wide screen in six takes one. Silent, three at once
  at most, let go when nobody is looking. Without the mod nothing changes. **Licence, for you to decide:**
  WATERMeDIA is "Defensive Public Source (Non-Commercial) v1.0.1": source-available, not open source, not
  GPL-compatible. It says a dependant must not bundle it (we do not) and must be non-commercial. This mod only
  names its API in one optional class. If that is not acceptable for a GPL-3 mod, delete
  `client/WaterMediaVideo.java` and the `compileOnly` line; nothing else depends on it.

### 6d. Furniture, holograms, shops, rats, statues and a car (built 2026-11-27)

- **Furniture** (`scripts/furniture.py`, fourteen CLUTTER rows): worn (plastic chair, folding table, patched sofa,
  steel desk with a tube terminal, dented locker, old television) and sleek (swivel chair, glass table, leather
  sofa, black desk with two screens, composite cabinet, wall screen, server rack, laptop). Each is one block with
  a front; a desk carries its own screen so the two never part. No one sits on anything yet. Listed in CityWorld's
  `furniture/*` and `decor/*` pools for the look and, by tier, for each district (`FURNITURE_TIERS`). One highrise
  district: 5,233 executive desks, 7,208 office chairs, 463 server racks, and not one worn piece.
- **Holograms** (`HoloBlocks`, `block/Hologram*`, `client/HologramRenderer`): one block whose block entity
  remembers a block state; drawn as that block's model, faint and blue, under bright level scan lines laid by
  position so they run unbroken through a statue. Slow breath, a three-tick glitch every eight seconds, neither
  with Steady lights on. A holographic plate (quartz, redstone) and any block make one; the block comes back.
- **Holographic trees** (`scripts/hologram.py`, three templates whose hologram cells carry the block each shows):
  a lit projector and an oak, a blossom or a palm of light above it, stood by spawn files in the plazas and parks
  of the towers and shops and on a pavement with room for the crown. 246 hologram blocks in one highrise district.
- **Cable spool**: use on a bracket, then on another within 32 blocks; sneak-use cuts a bracket's wires.
- **Shops** (`SHOP_KINDS`): street doc, noodle bar, cyberdecks, datashards, arms dealer, body armour, synth
  threads, screens and sets; three stock tables.
- **Market square** and **megabuilding** (`KINDS`): the megabuilding is a site three or four chunks along its road where they are free (two chunks and 38 floors in the one probed), amber-banded wet concrete, flats over shops.
- **Rats** (`entity/RatEntity`): harmless, bolt from players and cats; stood in alleys and gaps by two spawn files.
- **Statues** (`block/StatuePlinth*`): a plinth's block entity stands one of Minecraft's own mannequins, six times
  life size, with the profile of someone who has a player file in the save or is on now, picked by the plinth's
  position. The client finds the skin from the profile, as for a player's head: nothing is fetched by the mod.
  `playerStatues` and `statueSize` in the mod's common config. Plinths stand in plazas and parks, one chunk in five.
  **Holographic ones** (owner, 2026-11-27: "no way to override or replicate mannequins to make a holographic one?"):
  four statues in ten (`holographicStatues`) are the mod's own `holo_figure` entity, which carries the same
  profile and is drawn as the player model in that skin, blue, see-through and lit from within
  (`client/HoloFigureRenderer`). The mannequin itself cannot be restyled: its renderer is chosen by its class.
  Trap met: a render state that IS an `AvatarRenderState` is handed to the game's own player renderer whatever
  renderer made it, so the figure's state only carries one. Not built: a statue made of blocks from the skin's
  pixels (that needs the server to fetch the image).
- **Hover car** (`entity/HoverCarEntity`): ridden the way a saddled horse is (it goes where the driver looks), two
  seats, climbs a block, no fuel, takes no harm; hit it to pick it up. Five paints. Mounted by command in the dev
  client (the view from the seat is right); **not driven by me**: its script cannot hold a key down. CityWorld
  parks them: the world's settings raise `roads.vehicles` to three a car-park chunk and three a district's kerbs
  (its default of one each was set for Immersive Vehicles' heavy ones); two seen in their bays in a car park.

### 6e. After his look of 2026-11-27 (mod `4ba369f`, `750c366` and after)

His notes, in his words, and what was done:

- "laptop ... is floating off the table", "folding table has an unconnected bar", "tv on the floor", "instead of
  building the terminal and computers into the desks - can they be a separate block ... Keyboard buttons are
  chunky": every table's and desk's top is the top of its cell; the folding table is braced; computers are their
  own blocks (`crt_terminal`, `desktop_computer`, `workstation`, and the laptop) through CityWorld's
  `furniture/computer` and `decor/desk` pools; the old television stands on tables, a `tv_stack` on floors;
  keyboards are drawn 64 to the block.
- "cars: little small ... your head pokes out - you're not 'inside' it. might need windows ... more glidey (think
  f-zero drifting)": 2.25 x 1.9 x 4.25, a hollow cabin with seats and a dash, glass as a see-through layer of its
  own (a see-through model is drawn after every solid one, so riders show through it), and gliding: five
  constants in `HoverCarEntity`. He will remodel it in Blockbench.
- "holographic trees ... too blue - i can't see any of its original colour ... thinner, more sparse scan lines":
  the block's own colours, one thin line every quarter block. The figure of light is more see-through.
- "shopping zones loads of signs ... maybe 75% of what's there now": every `per` in the square files is 4/3.
- "they are all me ... it's showing them all as one of the preset default player skins": a profile with an id AND
  a name counts as complete and is never looked up. The plinth sends the id alone.
- "they turn up stood on the corner of a park wall ... need to be used like a statue or monument": the plinth is
  a schematic of the Roundabout and Park families (`player_statue`), a stone plinth with the emitter set in its
  top; the spawn file is gone. Six in ten are figures of light.
- "can we make a block generator pixel=1 block nearest colour match": CityWorld 5.34. This look wraps them.
- "The holographic trees are also a bit everywhere ... intercept some of the trees in parks ... for the road side
  ones do it like a boulevard": CityWorld 5.35 and 5.36; the six spawn files are gone, three wrap files replace
  them (`WRAPS` in `scripts/gen_data.py`: three park trees in ten, three boulevards in four, four pieces of plaza
  art in ten), and `cities.boulevards` is 0.15 here.
- Rats ("so cute!! ... Can they run away from villagers too"): they do, and now and then one makes for the
  nearest rubbish and noses about beside it. He may ask for taming, beds and cages.
- Decided on the task list: WATERMeDIA stays optional and is listed as an optional dependency on CurseForge; the
  name and id stand.

- (evening) "i'd like more tall building - but not more rich - so if we can raise midrise, and lower
  Neighborhood. bit less construction in favour of bit more industrial - and less park - and farms back BUT with
  an overhaul. Can we have some 'zen garden' style parks - and for farms - hydroponics - people got to eat - but
  have it big industrial complexes with rows of factory processed crops in glass greenhouse": the re-deal in
  `scripts/gen_data.py` (flat land: midrise 9, lowrise 6, highrise 5, industrial 3, shopping 3, farm 2,
  municipal 1, neighborhood 1; CityWorld's own neighborhood, construction and park districts halved or cut by a
  third toward midrise and industry; farm land three parts farm to two of industry), `cities.lots`
  (greenhouses 1.0, zenGardens 0.33, verticalFarms 0.5) and the `farm/greenhouse_*` palettes (steel frames,
  clear glass, purple and pink grow lamps). CityWorld hooks 5.38.
- "as well as odd just big industrial green house, i'm thinking like stacked vertical farming units ... a custom
  'wet roots' block that's actually accepted as growing crops on and can be waterlogged .. full sci fi soilless
  crop farm": `block/WetRootsBlock` (soil to any plant through NeoForge's `canSustainPlant`, wet farmland to a
  crop while waterlogged through `isFertile`, wet by default so worldgen lays it full; a tray with a cut-out
  mat of roots; recipe: three hanging roots over iron, bucket, iron makes six), laid as every field's bed by
  the `farm/soil` palette; half the glasshouses of low crops are racks three to five beds high.

**Waiting on him:** the Minecraft names (or skin files) of the old statue players, so CityWorld can carry their
skins and the hand-built schematics can retire (Carasamara's stays).

### 6f. Overnight 2026-11-27/28 (his notes on the task list, and four parked items)

- **Sitting.** Chairs, stools, sofas and benches are sat on by using them (`entity/SeatEntity`: nothing to see,
  ridden, gone when nobody is on it). The seat's entity type has to save: the game refuses to mount one that
  does not.
- **Sofas turn corners** (`block/SofaBlock`, a stair's `shape`): an inner corner where the sofa in front faces
  across, an outer where the one behind does.
- **Metal benches** (`metal_bench`, `block/BenchBlock`): a stair block that looks like a slatted bench, so it
  goes wherever CityWorld stands a stair for a seat and turns corners as stairs do (5.39).
- **Cabinets and lockers hold things** (`block/StorageBlock`: the bin's block entity, three rows) and stand
  open while anyone looks in; the composite cabinet comes in white, mid grey and dark. CityWorld gives each a
  loot table as it does any furniture mod's storage.
- **Statues are not creatures:** a plinth's figure carries the tag `cityworld_cyberpunk.statue`, and nothing
  hurts or `/kill`s it while it stands on its plinth (a figure whose plinth went without it can be killed).
  With Jade installed its tooltip shows no hearts either (`client/JadeStatues`, owner's yes 2026-11-28: an
  optional, compile-only dependency like WATERMeDIA; Jade hides health only for an armour stand and the
  Creaking, so the mod's own provider runs after Jade's and takes the line out. Jade is CC BY-NC-SA: never
  bundled). Seen in the dev client with and without Jade.
- **Seamless glass**, a block and a pane (no edge, no corner shading), craftable; a diamond of it round the
  emitter in the player statue's top course.
- **Banner lines** (`banner_bracket`): a cable bracket whose wire carries cloth banners, drawn by the cable's
  renderer, strung across streets by `overstreet` spans.
- **The pyramid is a kind** (`corporate_pyramid`, 5.42); `scripts/gen_pyramid.py` is retired
  (`scripts/retired_gen_pyramid.py`) and its schematic removed.
- **Half the roundabouts hold a market** (5.40); the market files that keep to the market districts have a
  twin for every other district, for that island alone.
- The dragon is no longer one of the statue schematics that may stand as a hologram.
- `devtools/shotmod` gained `use` (a right click), `hold <key> on|off`, `camera first|back|front`, `where` and
  `screen keep|close`: sitting, a cabinet's doors and DRIVING the hover car were tested with it.

### 6g. Cable levels by district (2026-11-28, his first look at `overstreet`)

"Immediately obvious too many cables - so need to reduce so it's similar to what it was before. But then raise
cables (not festoons or banners) in industrial by 50% over the baseline ... about half as many banners - but same
level in shopping areas (so we'll need per-district cable levels)". `scripts/gen_data.py` now splits each cable and
banner file by district (`STREET_CABLES`, `OTHER_CABLES`, `STREET_BANNERS`; a district left at full strength keeps
the file's own name, so its dice do not move), and takes away spawn files the table no longer names. Wires counted
over 51 by 51 chunks of the test seed (`devtools/measure/spans.py` on a probe's region; a wire 15 blocks or longer
is a street's; `mkvariant.py` makes the "before" jar, `respawn.py` a jar with the spawn folder swapped in):

| District | Street cables before | at full strength | now | Other cables before | now | Banners at full strength | now |
|---|---|---|---|---|---|---|---|
| midrise | 102 | 730 | 107 | 2,474 | 2,488 | 150 | 69 |
| industrial | 229 | 484 | 365 | 979 | 1,420 | 0 | 0 |
| construction | 48 | 222 | 50 | 801 | 799 | 0 | 0 |
| lowrise | 1 | 19 | 0 | 119 | 119 | 7 | 3 |
| shopping | 0 | 16 | 5 | 0 | 0 | 14 | 14 |

Industry's cables are 1.48 times what they were in all (1,785 against 1,208). String lights were left at full
strength (midrise 38 before, 268 now): he named cables and banners only.

### 6h. His notes of 2026-11-28, worked through overnight (2026-11-29)

From the task list, each read from his words and his pictures, then measured by probe or looked at in the dev
client (`devtools/shotmod`; its `cmd` lines run as the server, so `@p`, never `@s`):

- **District mix** ("we may have overdone farm ... drop it down to 1.5 and split the rest between industrial,
  lowrise and highrise. Also too many parks - drop that to 2% and move its allocation to the midrise"): farm keeps
  one in nine of its districts, park two in seven. Over 1,521 districts: farm 1.6%, park 2.2% (they were 5.6% and
  5.7%); midrise 33%, lowrise 17%, industrial 13%, highrise 11%.
- **Wires across streets** ("1 in 5 cables with lights on - and 1 in 10 banners. except in shops where like 25%
  banners and 50% festoons"): `STREET_FESTOONS` and `BANNERS_ELSEWHERE` beside the cable levels. Counted over 51
  by 51 chunks: midrise 46 cables, 12 strings of lights, 6 banner lines (72%, 19%, 9%); shopping 84, 200 and 87
  (23%, 54%, 23%). Industry: 203 street cables and 982 others over 310 chunks, 1.33 times its old rate by the
  chunk (the districts moved under the count: it was 1.48 on the old ground).
- **Hydroponics** ("still some soil ... no longer need the water channels", "can we stop leaking", "doors can't be
  walked through - can we have new double-door glass", "move walls in one", "can they go even taller", "can
  haystacks become tall mega barns"): hooks 5.44 to 5.46; `wet_roots` holds its water as a state with no fluid in
  the cell (the game drips under any block a fluid stands in); `glass_door` (a copper door's set, opened by
  hand); racks to nine beds; every field of hay a barn of sheet steel with a lamp let into the floor where its
  aisles cross.
- **Zen gardens** ("irregular rounded - but not round - stepping stones and more defined raked sand blocks
  (tagged to count as sand in recipes). not seen any holo trees in zen"): `raked_sand` (an axis; sand by its
  tags, smelts to glass; does not fall) and `stepping_stone` (three outlines, four turns, picked by position);
  hook 5.47. Holo trees stand in some gardens (four of the fourteen garden chunks probed).
- **Sitting** ("click and I'm sat facing back"): the sitter is turned to the seat's front.
- **Pyramid** ("the open lobby and rows of working desks - I liked that layout inside"): hook 5.49.
- **Paintings** ("only appearing in 1x1"): hook 5.48 and twenty bigger pictures (two by one up to four by two and
  three by three). 4,395 hung in the test area, 1,013 of them bigger than a block.
- **Roundabout markets** one in four; seamless glass in the executive apartments (he had seen it only in a statue).
- CityWorld's own from the same list: cell bars run up to their doors, the shop line of F3 names the shop kind, a
  drive across a slab pavement lies flush (5.50), the places of worship (5.51).

Not seen on a screen: the F3 shop line (the rig cannot open F3), and the hay barn's doors in use.

**His notes on those rows, 2026-11-29 evening:** whoever boards the hover car is turned to face the way it does
(it steers to where its driver looks, so boarding from the side spun it a quarter turn); one banner in ten is a
pride flag in stripes (ten of them, `client/CableRenderer.FLAGS`); raked sand redrawn at 32 pixels with soft,
curving grooves ("the current lines are too straight and stark"); and the zoo's pens (5.52). All four seen in the
dev client or read from a probe.

### 6i. The sky, and pet rats (2026-11-29/30)

**The sky** ("balloons. any ideas what we can replace with that's a bit cyberpunk?"; he picked the tethered
aerostat, the giant hologram and the police spinner, "the odd [hologram] over industry", and "all your suggestions
for blimps"). `scripts/sky.py` writes the templates from shapes worked out in code:

- **Aerostat** (`sky/aerostat`, `sky/aerostat_station`): a white sensor blimp nineteen long with a glazed pod, on a
  `crane_cable` tether from a winch pad with a dish and a warning light. It stands for CityWorld's hot-air balloon
  (5.53, `cityworld/airborne/aerostat.json`).
- **Giant holograms** (`sky/holo_koi`, `holo_cat`, `holo_planet`): a carp twenty long, a beckoning cat seventeen
  high, a ringed planet thirteen across, each of hologram cells over a lit emitter, stood on roofs by spawn files: about one to a district of shops or towers (6 in 720 such chunks before the planet was made small enough to fit a roof)
  (`at: roof:12` over shopping and highrise, `roof:8` and a smaller chance over industry).
- **Patrol craft** (`sky/spinner`): a dark hull with a glazed cabin, a red and blue bar, cyan lift lamps and a
  **searchlight** (new block, `SkyBlocks`; `client/SearchlightRenderer` draws a cone of light that leans out and
  goes round once in fourteen seconds, still with steady lights on). Hovered fourteen above a roof (5.54).
- **Airships** take a billboard screen down each flank, neon along the belly and warning lights (5.55).

**Airships over the city (2026-11-30, "rare airships over city too please").** A complete airship was all but
absent from this world: CityWorld sites one over two wild chunks in its nature pass, and where a city is later laid
over that ground a road or a quay takes one half and neither is drawn (none whole within fifty districts of spawn
on the test seed). CityWorld 7.4 now flies them along city streets as well (`cities.lots.streetAirships`, hook
5.56): one district in twenty-five here. Counted: 42 in 1,521 districts. Seen in the dev client broadside, nose-on
down the street and from the pavement, by day and night: the screen plays, the strips glow.

**Pet rats** ("can we mockup some of the rat stuff": a multiblock cage, bed and tubes, shift click to add a rat,
shift right click to remove, tame with grains and fruits, shoulders, standing on hind legs, curling up, following).
`entity/RatEntity` is a `TamableAnimal` now:

- **Taming:** a wild rat no longer runs from someone holding its food (item tag `cityworld_cyberpunk:rat_food`:
  wheat, seeds, bread, apple, melon, berries, carrot, beetroot, and the common fruit, berry, seed and grain tags);
  fed, one time in three it is theirs. A tame rat follows its owner; used with an empty hand it sits, curled up.
- **Shoulder:** sneak and use it. The game lets nothing ride a player and draws only parrots from its shoulder
  data, so the rat stays an entity and puts itself beside its owner's head every tick on both sides. It gets
  down when they stay crouched two seconds, get wet or leave.
- **Cage** (`block/RatCageBlock`, `RatThings`): cage blocks side by side are one cage, with bars only on the
  outside faces and a tray under the lowest. Use a Rat Bed or a Rat Tube on a cell to fit it. Sneak and punch a
  cell to put your rat in (the one on your shoulder, else your nearest); sneak and use with an empty hand to take
  one out. A caged rat wanders the cells, naps curled in a bed, hops about where there is a tube, and stands up
  to look out.
- **Standing up:** any idle rat, now and then, for a few seconds.

Seen in the dev client (`devtools/shotmod`, which gained `attack`): taming by wheat (the log says so), the
shoulder from both sides, the cage as one cage with bed and tube, the rat put in and taken out, the curled and the
standing poses. **Met there and fixed before it shipped:** a tamable rat with a plain mob's attributes stopped the
game the first tick it was tempted (`minecraft:tempt_range`); it would have done so in any world with rats in it.
A mock-up: no breeding, no shoulder across a log-out, tubes are for show (rats stay on the cage's floor).

### 6j. Traffic: villagers take the hover cars for a drive (2026-12-01)

Owner: "can we have villagers decide to get in the hovercars and go for a drive. Just follow the road for a few
blocks - maybe go round one or two corners/roundabouts - and then get out - so there's traffic in the city. It may
be ambitious to have them use car parks and multi-storey car parks too."

- **`traffic/CityRoads`** reads the city's plan through CityWorld's PUBLIC API (`CityWorldAPI.lotAtIfPlanned`,
  `lotAtAsync`, `streetLevel`), by name, so the mod still compiles against nothing but NeoForge. A street is a
  chunk planned as a road whose roadway is really open (a block at street level in its middle, nothing on it):
  that leaves out a market street paved over and a bridge's raised deck.
- **`traffic/Trip`** plans a drive: four to nine streets, a turn or two, ending on a plain street. Traffic keeps
  right; a car drives 1.15 from the centre line and parks 3.5 from it. Round a roundabout it goes anticlockwise
  and leaves by any arm but the one it came in by.
- **`HoverCarEntity`**: an empty car on a street looks every six to twelve seconds, by day; half the time, if a
  villager is within 14 blocks, it calls one (their walk target); they get in and it drives itself: steers for
  the next point at up to 7 degrees a tick, 0.30 blocks a tick on a street, 0.14 through a corner, stops for
  whatever is in its lane, parks square to the kerb and puts its driver on the pavement. Then it rests 45 to 90
  seconds. If its place is taken it drives on; stuck for 15 seconds, the drive ends where it is.
- Seen in the dev client from above: pulling out, the lane, a crossroads, parking and the villager on the
  pavement; into a roundabout and a quarter of the way round. **Not built:** car parks and multi-storeys (a car
  there is not on a street and takes no drive); left-hand traffic (`roads.driveOnLeft` is not in the public
  API); settings for the numbers above. Unmeasured: how much traffic a real city gets (it needs a villager near
  a parked car; of 23 looks by cars already in the test world, 2 found one).

### 6k. Kiosks are jobs (2026-12-01)

Owner: "is there a way to make kiosks job blocks for villagers? so they pick them up and hang around - and offer
relevant trades?" `CyberVillagers`: a point of interest per kiosk trade (the booth's lower half in that `kind`),
a profession that takes it (Noodle Vendor, Tea Seller, Newsagent, Parts Dealer), trades by level through NeoForge's
`VillagerTradesEvent` (food; drinks and potions; paper, books, maps and name tags; redstone and the mod's own
screens, signs and searchlights), the four in `#minecraft:acquirable_job_site`, and an outfit each (a cap and an
apron, drawn by `creatures.py`: placeholders for the texture review). Seen in the dev client: four jobless
villagers beside four kiosks each took the right job within seconds and stood by it. Not opened: the trading
screen. A kiosk generated before this build has no job record and is not taken (the game notes a workstation when
its block is placed).

### 6l. The first drawn signs, adverts and paintings, and two video clips (2026-12-01)

Owner: four zips from another image model and two clips from a video model ("see what's usable ... if you spot
easy gains on tweaks go ahead"; the clips "will need cropping").

- **Drawn art has folders of its own** (`art/signs`, `art/billboards`, `art/paintings`; `docs/art/README.md` has
  the table): `gen_blocks.py`, `billboards.py` and `paintings.py` read whatever is there. A neon sign's designs
  went from 8 to 48 (the count is generated into `CyberBlocks.SIGN_DESIGNS`); built-in adverts from 14 to 61;
  paintings from 28 to 68. No data file changed: a generated sign already takes any design (`[design=*]`), a
  screen any advert near its shape, a wall any painting in the look's tag that fits.
- **What was kept of the adverts:** all of the second, "dystopian" set (every one has a name and a slogan in its
  native file), and sixteen of the first set as `ad_soft_*`, the ones that read as a shop's own advert. A city of
  nothing but threats reads as flat as one of nothing but mascots.
- **Video:** both clips were a 720-pixel square advert in the middle of a 1280 by 720 frame. Cut to the square
  (480 by 480, silent, ten seconds; ffmpeg from the `imageio-ffmpeg` wheel in a scratch virtual environment: no
  ffmpeg is installed here). `VideoScreens`: a line of `videos.txt` may end with the clip's shape (`1:1`); a
  screen plays only clips within about a third of its own shape, and a clip is shown WHOLE (stretched by up to a
  fifth, dark at two edges past that: `BillboardRenderer.fit`, the same rule a still advert has) where it used
  to show the middle of the picture. Clips live in `art/video/` and are not in the jar. Seen in the dev client
  with WATERMeDIA in `run/mods` for the test: each square clip whole on a three-by-three screen (chosen by the
  shape rule, not by address), the 16:9 sample on a four-by-two, and the noodle clip by address on a
  four-by-two, in the middle with a dark panel each side.
- **Four more clips the same night** (`koi`, `nyx_cola`, `orbital`, `ward_eye`). The cola clip was a film of a
  billboard in a street: cut to the panel, a tall clip (`2:3`). Orbital: cut to the hologram and its caption,
  which leaves out the street's own gibberish signs. The eye: its caption read "we are aweke", so the 3.2
  seconds before any text were played forward then backward (a blink that loops with no jump) and a caption
  drawn on (`drawtext`, DejaVu Sans). **A screen of six panels or more, two at least each way, may play a
  video** (it was three wide or more), so a two-by-three plays the tall clip. Seen in the dev client: the cola
  on a two-by-three by the rule, Orbital and the eye by address. `WaterMediaVideo.MOST` is 3: a fourth screen
  in view shows an advert (the koi did, on the first try).
- **A fault the whole-clip change exposed, fixed the same night:** WATERMeDIA fits each side of a frame to the
  size asked for (`scale(512, 512)`) on its own, so a 640 by 360 clip arrives as a 512 by 360 texture and a
  1280 by 720 one as a square; read as the picture's shape, that left a dark strip at each side of every 16:9
  clip on a four-by-two screen (measured in the shots: 86% of the width lit). `WaterMediaVideo` now gives the
  player's `sourceWidth`/`sourceHeight`. Seen after: the koi edge to edge on a four-by-two, the noodles on a
  three-by-three, the cola on a two-by-three.
- **One more advert the same evening** (`ad_wrong_universe_wide`): a skyline with a line of Aurebesh over it,
  "I'm in the wrong universe" (the font, Aurebesh Pixel, is licensed for commercial use; no font file is kept).
- **A weakness seen, not changed:** which screen plays a video is one multiply and a shift of the screen's packed
  position, and the low bits of that depend only on y and z: for half of all (y, z) pairs no screen ever plays
  one. The average is still one wide screen in six.

### 6m. Villagers sit, and car parks are driven (2026-12-02)

Owner, of his first look at the traffic: "cars get given - but - villagers dont sit. head pokes out top - and they
look at me so riding backwards lol. can you work on that - and the car park driving now the concept works."

- **Sitting.** The game has no sitting pose for a villager: one stands in a boat and in a minecart, and stood on
  the car's seat with its head through the roof. A model's pose is set as it is drawn, so only the model can bend
  the legs: `mixin/VillagerModelMixin` (the mod's first mixin, client only) puts a marked villager's legs forward
  and leaves the robe's skirt out, which would hang through the seat and out under the car. The mark is a value on
  the villager's render state, set for one riding a hover car (`client/SeatedVillagers`, NeoForge's render state
  modifiers). `HoverCarEntity` seats a rider who is not a player 0.77 lower than a player's seat point (a player is
  set down with hips at the seat by the game; a villager's hips go a little into the cushion, which is what the
  roof leaves room for).
- **Facing forward.** A villager looks at whoever is near and its body follows its head. `positionRider` holds a
  rider who is not a player to the car's heading each tick, body and all, and lets the head turn 55 degrees
  either way (as a boat holds its passengers).
- **Car parks** (`traffic/CarParks`). A surface car park is known by its lot's class in the plan (`ParkingLot`,
  through `LotInfo.lotClass`); its layout is CityWorld's and is written down there (bays three cells wide between
  painted lines, the rows in cells z 1 to 5 and 10 to 14, the aisle between, running east and west and on into the
  next car park chunk). Two ways out and in: straight across the pavement from a bay whose row fronts a street
  (nose first out, nose first in; a car that came in that way stands nose to the aisle and leaves tail first, then
  turns on its lane), or along the aisle to a street at its end, or out through an empty bay of a row that fronts
  one. In the aisle a hover car turns on the spot: it backs out to the aisle's middle, turns, goes; coming in it
  stops by its bay, turns and noses in. The aisle is four cells wide and a car four and a quarter long, so the
  turn clears the cars parked either side by a hair, and nothing with wheels could do it.
- Every leg is tried against the blocks standing there before it is offered (`noBlockCollision` along it, a car's
  width), and a bay against whatever is in it, so a verge, a wall or a full bay simply is not a way. A drive that
  passes a car park with a bay to be had, two streets or more from where it began, ends in it two times in three.
- **`Trip`'s stops now say how they are driven**: along a street (as before), slowing to stop on it, at a walk
  with a turn on the spot first, or tail first. The controller in `HoverCarEntity.selfDrive` reads that.
- **Found on the way, each in the dev client's log of drives:**
  - A car that had pulled in to a kerb and found the place taken planned a new drive but never left: it waits for
    whatever is in front of its nose, and from half way in to the kerb that was the parked car's corner. It goes
    sideways to its lane first (`Trip.fromKerb`).
  - A villager loitering in an aisle kept a car in its bay until its drive was given up, three times running. After
    a second and a half of waiting a car edges aside whoever is in its way and is no car and no player, a nudge a
    second.
  - A drive given up left the car standing in its lane, and every car after it queued there and gave up in turn.
    It now ends at the kerb beside it where the street is a straight one (`Trip.pullOver`). Not seen happen: no
    drive was given up in the run after it was written.
  - A few stray blocks a step above a roadway stopped a car dead (the plan says where streets are, not what stands
    on one). Every leg of a drive is now swept for blocks when it is planned (`Trip.open`), and a drive also ends
    when the car makes no headway for five seconds with nothing seen in its way.
- **CityWorld's part (hooks-7.4):** its car park's lamp posts stood in the aisle (5.61).
- **His notes on this build, 2026-12-02 night ("works - sat right - but car movement is a bit juddery - also they
  only get in cars [by day] - any way we can let them use cars at night too?"; and of the sheet metal, "the dark
  area stands out in a wall ... tonally match"):**
  - *Judder.* Logged every tick on both sides in the dev client. The server's car is even: cruising at 0.2909 a
    tick, standard deviation 0.0014, braking for something once in 600 ticks. The client's copy was not (its
    speed tick to tick varied by a fifth on the test rig, which draws few frames a second: his will be far less
    uneven, but a late packet still hitches it), and the pitch, which is worked out on each side from the change
    in the car's speed, turned every hitch into a nod: its aim swung 2.9 degrees either way all down a straight
    street. Three changes: the car's place goes to clients every tick (`updateInterval(1)`); the pitch is taken
    from a smoothed speed (a share of 0.3 a tick where the car is moved on this side, 0.08 where it is watched),
    which cut the pitch's change a tick to a third on the same rig (0.68 to 0.20 degrees); and the car's body is
    set to its heading every tick on both sides (a client works a mob's body out for itself, and for one standing
    still with a mob aboard it does not: a turn on the spot was not drawn, then jumped). **Not seen at a real
    frame rate: his look is the test.**
  - *Night.* The daylight test is gone from `traffic()`: whoever is awake is called. Drives began at night in two
    of three test runs (day times 15082 to 16516).
  - *Sheet metal.* `scripts/art.py flatten block/patched_sheet_metal`: the plain surface is found (within five of
    its best plane), averaged over seven pixels square, and each pixel moved by how far that is from one level for
    all four versions (64); plain pixels more than two off the level are drawn in. Shading ran 55 to 70 before.
    Taking a plane out was tried first and sloped what had been flat. Seen as a wall of mixed versions at three
    times the contrast: no plates.
- **The searchlight's beam, the same day** (his note on the list: "can it stay full length, but at the bottom fade
  to transparent so there's not a stark cone of light that just ends"). His screenshot of the first beam showed a
  cone of even brightness with a hard rim, though it had been given a fade from the start: the render type it was
  drawn with discards every pixel under a tenth opaque, so the fade was cut where it crossed that. The fix of
  2026-11-30 (ending the beam where it met something) only moved the cut short of the target. `SearchlightRenderer`
  now draws with the game's type for the dragon's death rays (added light, nothing discarded, no depth written):
  56 blocks always, through whatever is in the way, seven rings from 0.26 to nothing, and let down to 40% in full
  daylight (added to a bright sky it was a white wedge). Seen in the dev client by night, day and dusk, one lamp
  whose beam reaches the ground and one whose beam ends in the air.
- **Seen in the dev client** (from above, a picture every two and a half seconds, and each drive's stops in the
  log), at a car park with a street to its north: out of a north bay nose first; out of a south bay tail first to
  the aisle, a turn, and out through an empty bay opposite; in from the street to a bay and parked; a second car
  sent to the same bay turning away and parking elsewhere; that first car later leaving tail first. At a mall's
  car park, which lies both sides of a street with its aisles opening on to it: out by the aisle's end, across
  the street and in by the aisle opposite to a bay, both ways, and cars CityWorld had parked there leaving of their
  own accord. The last run: eleven drives begun, none given up. The seated villager from four sides. (For these
  runs a drive turned in to the first car park it passed; as shipped it is two streets on and two times in three.)
- **Multi-storey car parks were not driven in this build** (they are since 6n). Their decks were laid out for a car two blocks wide and four long: bays
  four cells deep, an aisle two wide, the way from a ramp to the aisle through a bay. A hover car (two and a
  quarter by four and a quarter) parked there already pokes into the aisle, and one driving it would pass through
  the cars either side. That wants CityWorld's deck laid out again for a real vehicle, which changes how every
  world's multi-storey looks: the owner's call. A car parked in one is left alone.
- **Still by convention, not by hook:** the bay and lane layout is known to the mod, not asked of CityWorld. The
  hook that would say it is `CityWorldAPI.roadAt` / `parkingAt` (lanes, the side traffic keeps to, bays and
  aisle): not built.

### 6n. Multi-storey car parks, re-laid and driven (2026-12-03)

Owner: "yes re-lay the multi-storey decks for real vehicles".

- **CityWorld's part (hooks-7.4 `1b12071a`, 5.62).** A world made with 7.4 gets new decks; an older world keeps the
  first layout. Decks four blocks apart. North to south: two ramp lanes three cells wide (rows 0 to 2, 3 to 5), an
  aisle five wide (6 to 10), four bays five deep (11 to 15), nose south. The way up from an even deck is the outer
  lane, rising east from a foot at cell 4; from an odd deck the inner lane, rising west from cell 11: a climb goes
  up one lane, across at its end and back up the other. A ramp is seven half-block cells and an eighth level with
  the deck above. Rails are iron trapdoors stood open on the edge of the cell: with sixteen cells for 3 + 3 + 5 + 5
  there is none to spare for a parapet. Ways in: the aisle's end (a road east or west), the foot of the outer ramp
  (north), the first bay, kept empty (south). Four bays a deck a chunk, where there were eight.
- **Why this shape.** An aisle of five is what a car four and a quarter long turns round in with nothing either
  side of it to clip. Both ramp lanes are on one side so that every bay is on the aisle and neither ramp is behind
  the bays (the first layout's ramps were reached through a bay). Four blocks deck to deck makes a ramp eight cells,
  which leaves four or five flat cells at each end; at five blocks a ramp is ten cells and its ends three, shorter
  than a car.
- **The mod's part: `traffic/Decks`.** A multi-storey is known by its lot's class and by its ramp (the new one
  stops two cells short of where the old one did), its decks counted by the floor over the aisle. Out: from a bay
  to the aisle, down the ramps to the ground, and to a street by the aisle's end or the chunk's own way in. In: off
  the street to the ground aisle, and to a bay there or up the ramps to a deck that has one (one time in three it
  goes on past a deck with room).
- **Two new ways to a stop** (`Trip.SLIDE`, `Trip.TURN`): a ramp lane is three cells wide, so a car comes on to
  its line sideways, without turning, and turns about on the flat between the two lanes' ends, the one place there
  is a circle's room. `HoverCarEntity.slideTo` and `turnToFace`.
- **Found by driving it:** a car stuck at a ramp's foot going up, and at the foot coming down. Its box is 2.2 long:
  it stands as high as the step under its tail while its nose is still under the floor above. CityWorld's well over
  each ramp now runs two cells past the foot. And a villager standing in a bay's mouth, pillars either side, could
  not be nudged clear sideways: the nudge is now away from the car as well.
- **Two cars met nose to nose on a ramp** (one going up, one coming down, both drives given up there). Two rules:
  one drive at a time begins or ends in a chunk of a multi-storey (`Decks.busy`, asked when a drive is planned),
  and in a car park a car that has waited five seconds for another car drives on through it
  (`HoverCarEntity.passesCars`: cars do not knock into each other; seen for a moment, and better than a car park
  that has seized up). Never on a street.
- **Three more street faults the same logs showed, fixed and compiled but not run again:** a given-up drive was not
  pulling over on a crowded street (someone walking by counted as the kerb being taken: only a car does now); a
  car held at a taken kerb place with no other drive to be had sat out the full fifteen seconds (now six); and a
  car at the edge of what is loaded was called, set off and stopped at once, over and over (a drive is not planned
  through ground that is not ticking).
- **Seen in the dev client** (a four-deck car park with a street to its north, each drive's stops and the car's
  place every ten ticks in the log): a car off the street, in by the ramp's foot, up to the first deck and parked
  in a bay; a car from a bay on the second deck down both ramps and out to a kerb down the street (28 seconds from
  bay to street); cars on the ground in and out. The decks themselves from inside and from the roof. **Not seen:**
  a way in from the east, west or south; an aisle running through two joined chunks; the third deck and above; a
  ruin's decks; the decks in a plain Modern world.

### 6o. Three drawn cars, two more clips, the mod's marks, and a crowd that costs less (2026-12-03 night)

Owner: "i come bearing gifts. 2 new videos - and 3 new car models. as well as logos for the mod."

- **The hover car is three designs** in place of the box it began as: the Commuter, the Executive and the Outrider
  (front wheel housings out on arms). They came as Blockbench projects with Java exports, five paints each and a
  glass picture, to the footprint and seats asked for (36 by 68 pixels, hips at Y 8, roof underside at Y 29).
  `art/models/<folder>/` holds them as delivered; **`scripts/cars.py`** reads the exports' meshes (checking that
  every statement is one model part and its boxes and nothing else, since the text becomes code), writes
  `client/HoverCarMeshes.java`, and copies the pictures to `textures/entity/hover_car/<design>_<paint>.png`. A car
  has a `Design` beside its `Paint` (saved, synced); one that says none takes it from its own id, so cars already
  in a world, cars CityWorld parks and cars from an egg all come out a mix. The renderer picks its body model as
  it draws (as the game's does for a baby). The placeholder's box model, its skins and the Blockbench export of it
  are gone.
- **Two clips** (`static_fm`, `weather`): 16:9 as they came, shrunk to 640 by 360, silent. Nine clips now.
- **The mod's marks:** a wordmark and a badge (`art/logo/`). The wordmark, cut to its edge at 800 wide, is the mods
  list's logo (`logoFile`); the badge is kept at 512 for a project page.
- **"getting a lot of slowdowns generating - can't keep up."** Fourteen samples of his running game's server thread:
  eleven in villagers looking for a point of interest (`AcquirePoi`: six reading the points within 48 blocks, five
  finding paths to them). His save: 1,126 villagers (742 jobless), 351 rats, 3,398 item frames, 3,290 paintings
  in 1,298 chunks; he had set People on streets to Busy and indoors to one in sixteen. He killed the villagers
  ("1.7k") and the game came back. A villager with no bed, job or meeting place looks for each about every
  thirty ticks, and a street crowd has none of them. **`Crowds` + `mixin/AcquirePoiMixin`:** the twenty ticks in
  that wait are multiplied by the villagers loaded over fifty (one to sixteen). Measured in the dev client, 408
  villagers in one car park, the pace switched by the weather in one run: 165 ms a tick off, 68 on, 150 off again.
  The mixin is on a lambda's compiler-given name and is asked for, not required: on a game that names it otherwise
  it does nothing.
- **Rats, asked about, not changed:** one to three in 35% of alleys and 30% of gaps in the sprawl and the shopping
  streets; 0.27 a chunk in his save. Four hundred packed into one car park cost at most 20 ms a tick on the test
  machine (an upper bound: the client drawing them shares its processor), and none of the fourteen samples was in a
  rat.
- **Seen in the dev client:** the three designs in six paints from the front, the back and above, a villager
  seated in one under its roof; both clips playing on four-by-two screens.
- **Flicker on the cars** (owner, 2026-12-04, three screenshots: "some z fighting in the cars - flickery bits -
  might need to do that invisible offsets"): boxes of the delivered models that end on one plane facing the same
  way (a bumper flush with the tail, a sill strip flush with the door). `scripts/cars.py` now finds every such
  pair, body and glass together (20, 27 and 16 in the three designs), and puffs the smaller box of each out by
  0.08 of a pixel (a box's own deformation: its faces move, its picture does not); his Blockbench files are as he
  gave them. Seen in the dev client close up from behind, the side and the front: no stipple. A hairline gap
  where a sloped part meets a box (the ground shows through it as a dotted line) is the models' own and is left.
- **The creative tab in order, and a recipe for everything** (owner, 2026-12-04: "the item order in creative tab
  is a little haphazard - can we re-order things appropriately. In jei too ... we have a cable recipe... but not
  cable bracket recipe. Can we make recipes for everything - well not spawn eggs"). `scripts/catalogue.py` is one
  table of all 171 items in eighteen sections (concrete and stone, metal, glass, streets, trusses and fire
  escapes, fences, neon, lights, screens, computers, wall kit, cables and cranes, seats, tables and storage,
  markets, rubbish, gardens, rats and cars), each line an item and its recipe. It writes the 160 recipes that were
  missing (155 crafting, 5 stonecutting; the fifteen made earlier stay with their own scripts), a recipe-book
  unlock for each of the 174 that are the game's kinds (holding what it is mostly made of), and
  `CyberOrder.java`, which the tab reads. It refuses to finish if an item is missing from the table or in it
  twice, if a recipe names an item or tag the game does not have, or if a recipe could be laid on the same grid as
  another of ours or one of the game's (its first run caught an exhaust fan that was a compass). Run at the end of
  `gen_blocks.py`. JEI: his `jei-client.ini` sorts by mod, then kind, then CREATIVE_MENU, so the tab's order is
  JEI's. Seen in the dev client: the tab on four pages in the table's order, 171 items, none shown late; the game
  loaded 1,645 recipes (its own 1,470 and our 175) with no error. Not done: no recipe was crafted by hand, and JEI
  itself was not seen (the jar in his instance needs NeoForge 21.11.44, the dev bed has .42). The recipes are my
  picks, in the game's manner (eight of a plain block round a dye or an ore for a batch of a finished one; rusty =
  round raw iron, worn = round gravel; a colour of a thing = the thing and a dye): his to change in the table.
  `devtools/shotmod` gained `creative <tab id> <row>` (the creative inventory open on a tab, scrolled).
- **A car item to each design, and paint by dye** (owner, 2026-12-04: "recipes all good. Can we split the car
  recipes into 3 one for each type. and dyes for changing colour"). Three items, `hover_car` (the Commuter, the
  old id), `hover_car_executive`, `hover_car_outrider` (`entity/HoverCarItem`: a spawn egg whose entity data names
  the design, and the paint once one is chosen). Recipes: glass over a middle row over copper blocks; the middle
  row is iron, redstone, iron for the Commuter, gold, redstone, gold for the Executive, redstone, iron, redstone
  for the Outrider. Paint: a car item and a red, white, black, blue or yellow dye on a grid give that car in that
  paint (15 recipes), and the same dyes used on a standing car repaint it (one dye used up; a dye that is no
  paint gets in as any click does). A car picked up comes back as its own design in its own paint. The item's
  name and picture follow the paint: the model file is a `minecraft:select` on the `minecraft:entity_data`
  component, whose cases must be spelt as the item and the recipes spell the data ({id, Design, Paint}). The
  fifteen pictures are side views drawn by `creatures.py`: placeholders. Seen in the dev client: nine items in
  the hotbar each with its own picture, a car stood from each of three items in the right design and paint, a
  blue dye turning the white Executive blue, a green dye doing nothing; 1,662 recipes loaded, no error. Not
  done: nothing crafted on a grid, no car picked up by hand.
- **Left and right** (owner, 2026-12-04: "Cars are uk steering on right. can we mirror them for USA and have
  them drive according to the left/right toggle in settings"). Hook 5.63: `CityWorldAPI.drivesOnLeft(level)`
  (the world's `roads.driveOnLeft`, Customize's "Drive on"), read by `CityRoads.drivesOnLeft` once a level, by
  reflection; on a CityWorld without it traffic keeps right as before. **Traffic:** the side of the road was
  already in one place, `Trip.rightX/rightZ`: now `sideX/sideZ`, times `Trip.keep` (1 right, -1 left, set at the
  start of each plan), which CarParks and Decks read too; a roundabout is gone round the other way
  (`RING[at + keep]`). **Cars:** the delivered models have the wheel on the right. A car has a synced
  `WHEEL_LEFT` (true where the world drives on the right, set by the server); with it the renderer draws the
  design's MIRRORED meshes (`scripts/cars.py mirrored()`: every box and part put across the car's middle, turns
  about its length and height reversed, the builder's own `mirror()` for the picture) and the driver's seat is the
  left one. Seen in the dev client in both worlds (the mod's settings file set to `driveOnLeft` for one run, then
  put back): keeping right, instruments and driver on the car's left, a drive whose eastbound lane is the south
  one; keeping left, the cars as delivered, the driver on the right, the eastbound lane the north one. Not seen:
  a roundabout taken clockwise, a car park or a multi-storey in a left-hand world (they read the same two
  functions), and the villager in the seat (the player sat there for the pictures).
- **After (2026-12-04):** rats stay as they are (owner: "i'd hate to cut them down they work well"). CityWorld's
  Customize writes the heavy crowd rungs in a warning colour with a warning in the tip (hooks-7.4 `e36eafc5`; seen
  on the dev client's screen: Busy in gold, Crowded in red). The mod's metadata names both marks: the badge as
  `iconFile`, the wordmark as `bannerFile` and `logoFile` (owner: "26.3 uses both now - square in list and banner
  in description - keep in mind when we do the porting": a 26.2+ line must drop `logoFile`).

### 6p. Rails and trains on CityWorld 8 (2026-12-27: a spike, UNCOMMITTED, not on the other five lines)

Owner, 2026-12-26: "make it work on latest cityworld - with roads and railways - and make maglift trains to run in
the railways. a new rail that is just regular rail with new model/texture to look like maglift track. And maglift
trains to run overground and then same but a monorail track and cyberpunk metro trains for the subway."

**What is real:**
- **Four track blocks** (`scripts/rail_kit.py`, `RailBlocks.java`): `maglev_rail`, `maglev_booster`, `monorail`,
  `monorail_booster`. The game's own `RailBlock` and `PoweredRailBlock` under our ids, in `#minecraft:rails`: a
  minecart and any rail mod's train run on them. One list of boxes a track makes its three models (flat, corner,
  slope) and its texture.
- **Four vehicles** (`entity/RailTrainEntity.java`, an `AbstractMinecart`; `RailTrainItem`, `client/RailTrainModel`,
  `RailTrainRenderer`; `scripts/trains.py`): `maglev_train` and `metro_train` are driven by whoever sits in front
  (forward and back, read on the server), `maglev_car` and `metro_car` follow the vehicle they are coupled to.
  Settings, group `trains` of the server config: `topSpeed` 0.6 blocks a tick, `acceleration` 0.01, `braking` 0.03,
  `couplingLength` 3.35.
- **The world** (`scripts/gen_data.py`): `made_with` 78 (the script said 74 while the shipped file said 75; the
  script is the truth again); `roads.kinds.railways` on, with `throughTrains` 0.5; the look's track pools
  (`fittings/rail`, `rail_booster`, `subway_rail`, `subway_rail_booster`, `rail/bed`); the viaduct in dark brick
  and our metal (`rail/*`); three road kinds (`ROADS`: every road the look's asphalt as before road kinds, a
  stained-concrete yard road on industry's side streets, a six-wide back street with a tiled verge among houses);
  the trains CityWorld parks (`tags/entity_type/look/cyberpunk/railway|subway/locomotive|carriage`).
- **CityWorld hooks, for an 8.2** (in CityWorld's working tree, its CHANGELOG "Unreleased (8.2.0)"): the subway's
  own track pools, a railway's own train pools and a look's copy of each, `rail/bed`, and
  `roads.kinds.railways.throughTrains`. Without them (CityWorld 8.1) this data lays maglev in the subway too, on
  gravel, and parks no train.

**What is placeholder:** every model and texture of the track and the trains (drawn by script, for an artist to
replace: `art/` overrides them as for any block), the recipes, the trains' silence (no sounds), and riders in single
file.

**Checked** (seed 8675309, the Cyberpunk preset; CityWorld master with the hooks):
- Headless, from the saved chunks: `survey:country` 47 railway segments, all built; along one generated line 1,528
  maglev rails, 101 powered maglev boosters, 1,836 monorail, 244 monorail boosters, dark concrete under every rail
  but the boosters' (redstone), no vanilla rail on the line; with `throughTrains` 0.5 two maglev trains of a
  driving car and two cars at through stations on the viaduct and five or six metro trains in the subway halls.
  `survey:roads`: every road is one of the mod's three kinds.
- On the dev client (NeoForge 1.21.11, this machine): the track, the trains at a station and in a subway hall
  (pictures in `run/screenshots/`: `maglev_track`, `maglev_station`, `metro_hall`, `monorail_track`,
  `maglev_after_drive`, `metro_after_drive`); a maglev train driven 200 ticks reaches 0.6 blocks a tick and brakes
  to a stand in about nine blocks, its two cars 3.35 behind each other throughout (696.5 / 699.85 / 703.2 at the
  platform, 586.1 / 589.45 / 592.8 stopped); a metro train driven along a subway line keeps its cars the same and
  stops a coupling length short of a train standing on its track; reversing pushes the cars back in step.
  A metro train takes a generated subway bend (the diagonal at x 147 to 153, y 41) with both cars behind it, and a
  second one 30 blocks on. A maglev train summoned on a hand-built ramp (six `ascending_east` rails) climbs it,
  runs to the block at the end of the track and stops, and reverses back down to the block at the other end.
  The third-person camera from the cab sits inside the car behind (the pictures `metro_on_bend` and
  `maglev_on_ramp` show the inside of a car): a camera distance for a train is owed.

**Not checked:** coupled cars on a ramp (CityWorld's own railways and subway laid none in the sample: no
`ascending` track in 3,500 rails); the other five lines (not ported); a dedicated server
with a second player; placing a train from its item; the recipes; the config screen; hover traffic on a six-wide
back street and over a level crossing (`traffic/Trip.java` assumes a ten-wide roadway); the Nether twin's ruined
subway; what a train does at the end of a line.

**Left to do, in order:** the owner's look at the spike; then CityWorld 8.2 on its twelve lines (his call); port
this to the five other lines; the toml's CityWorld range to `[8.2,)`; README and CURSEFORGE.md; release.
An automatic mode (a train that runs by itself and waits at stations) is in the City Kit brief, not built here.

### 6q. Trains that fit their stations, and run by themselves (2026-12-28: on top of 6p's spike, UNCOMMITTED)

Owner, 2026-12-28, after riding 6p's trains: "can cyperpunk hace the auto trains for both lines. The subway
monorail trains needs to be taller. - its carrage clips into into the station platforms. Need the bottom block to
be 1 block wide - and only go outside 1 block wide above 1 block tall. the mainline trains are small in general -
those have alot more space - likewise the doors etc need to be level with platform."

**The space, measured first** in CityWorld's source (its 8.2 working tree, read only; paths under
`src/main/java/me/daddychurchill/CityWorld`). A train stands a pixel over the bottom of its rail's block, so
"15 up" below is the top of that block.
- **Subway hall** (`Support/Subway.java` `hall()`, 1060-1152): rails on lines 6 and 9 of the chunk (865), three
  blocks apart; the platform is the blocks at the RAIL'S OWN height on 1..5 and 10..14, yellow on 5 and 10 (1077).
  So a platform's top is 15 up, and its edge's face is 8 px from the middle of the track: the block next to the
  rail's. Six blocks of air to the ceiling (1062). **Pillars on lines 7 and 8, floor to ceiling, at 2, 7 and 12
  along every hall chunk (1093-1095): 8 px from the middle of each track on the side away from the platform.**
- **Subway tunnel** (`tunnel()` 644, `lo()`/`hi()` 628-634): beside the track's column it is three blocks high
  (47 up), its wall 24 px from the middle; the track's own column is five high, but round a bend
  (`bendProfile` 965-993) that upper part is narrower than the block. A rod of light 14 to 18 px out at 37 to 41
  up (681, `rods()` 807).
- **Railway stations** (`worldgen/StationDrawing.java`, 56-57 and 868-880): a station of a kind has its platform
  24 px from the middle of the track, top 15 up, canopy four blocks up. The plain platform
  (`worldgen/CountryRailDrawing.java` `drawStation()` 1248-1261) is the block next to the rail's, as the subway's.
- **Railway bores** (`CountryRailDrawing.bore()` 1072-1105): for two tracks, three blocks high beside the track
  under an upturned stair (47 up; 55 in the nearer half of that block), four over the track; the same in a bore
  under another line. Walls, a viaduct's parapets (872-875) and the second track's train: 24 px, 24 px and 64 px.
- **Along the track:** `Support/Railway.java` 326, `SPACING` 3.35 blocks from one vehicle's middle to the next
  (53.6 px), a system property and not a setting; `parkTrain()` 345-411 writes what a parked train is.
So: nothing wider than the rail's block under 15 up; nothing wider than the block over 47 up (the metro: nothing
at all); 52 px long.

**Built.**
- **The models are generated now**: `scripts/trains.py` holds each vehicle's boxes and writes
  `client/RailTrainMeshes.java`, `entity/RailTrainSizes.java` (what the entity takes from the model) and the skins
  from them; `client/RailTrainModel.java` is a few lines. It also holds the space above as `SECTIONS` and measures
  every box against it: a train that does not fit stops the generator (`python3 scripts/trains.py --check`).
- **Metro** (was 20 px wide from 3 px over the rail up, 30 high, 48 long, floor 5 up): a skirt 15 px wide astride
  the beam up to the platform's top; from there the saloon, 22 px wide (a block and three eighths), its roof 45 up
  (2 px under the tunnel's shoulder); 52 long; the floor's top 16 up, one pixel over the platform, with a lit sill
  at each of its four doors. Seats: 3 in the driving car, 4 in a carriage, in single file.
- **Maglev** (was the same size as the metro): the same skirt, then a saloon 40 px wide (two blocks and a half;
  4 px from a station's platform), its roof 45 up with a crown stepping in to 30 px at 50 and 14 px at 54 (as a
  bore's roof steps over it); 52 long; floor and doors as the metro's; a nose in three steps. Seats two abreast
  on two benches: 5 in the driving car, 8 in a carriage.
- **The entity follows the model**: the box the game collides is 0.98 by 2.5 blocks (was 0.98 by 1: all under a
  floor that is level with the platform, so a click on the doors would have found nothing); a click reaches to the
  saloon's side (`getPickRadius`: 0.21 the metro, 0.78 the maglev); riders sit 1.39 up (was 0.45), each on a bench
  of the model, to one side in the maglev; the name stands over the roof. The coupling stays 3.35.
  **The price of the taller box** (`CyberEntities.java` says it too): the game lifts a minecart a block while it
  moves it along a sloping rail, so a train needs 3.5 blocks clear over a slope and 4.5 where two slopes follow.
  CityWorld's lowest roof is 4 (its railway ramps are a block in three or four), its subway's 5 (ramps slope rail
  after rail). A track a player lays under a lower roof stops a train.
- **Automatic mode**, CityWorld: City Kit's (`entity/TrainEntity` there), brought over whole:
  `entity/RailTrainEntity.java` is that file with this mod's four vehicles, sizes and names (with the two mods'
  names read alike, 31 of the kit's 1,288 lines are changed or gone and 40 are new here, before the two repairs
  below; with them, 36 and 75). The driver's jump key (sneak and use did it
  too, until 6r); it runs at a cruising speed, stops over a marker or at the middle of a platform edge, waits, goes on;
  at a terminus or the end of the line it waits and goes back; a train CityWorld parked starts in it. Also
  brought: coupling by hand (the item, sneak and use), and going back after standing behind another train.
  Options (`ServerOptions`, group `trains`, the kit's names and defaults): `automatic`, `cruiseSpeed` 0.4,
  `stationDwell` 200, `couplingReach` 5, `startAutomatic`, `blockedPatience` 600.
- **Markers of our own**: `station_marker` (Guideway Stop Marker) and `terminus_marker`, the bed's dark concrete
  with a square of light (rows of `gen_blocks.py`'s BLOCKS; recipes in `catalogue.py`). CityWorld lays them from
  the LOOK'S copy of its two pools (`look/cyberpunk/fittings/rail_stop_marker`, `rail_terminus_marker`:
  `gen_data.py`), so in this look's worlds they are ours whatever else is installed. **With the City Kit
  installed too:** our tags name its markers and its trains as optional entries, and this jar adds our two markers
  to ITS two tags (`data/cityworld_citykit/tags/block/`), so each mod's trains stop over either's markers and for
  each other.

**Two faults in the mechanism, found by running it, repaired HERE ONLY** (the City Kit's file still has both;
each is marked "NOT in the City Kit's file yet" in `RailTrainEntity.java`):
1. *A train took another train for the end of the line.* Drawn up a coupling's length short of one, the sum
   for the room left came to 1.3E-15 of a block, a step the game cannot make, which the tick read as "something
   solid stopped it". Measured with a temporary log line (since removed): `struck ... speed
   1.3322676295501878E-15 moved 0.0 byTrain true`, then `arriveEND ... wasStruck true ended false`. Two trains
   nose to nose stood 190 to 196 ticks (the station's wait) and went back, at each of the 4 meetings in the run;
   the patience was never counted. Repair: room under a millionth of a block is no room (`HAIR`, in `clear()`).
   After: they stand 588 to 594 ticks (the patience is 600; a sample is 5) in no wait, at each of 3 meetings.
2. *Pushing its carriages home, it ran them into the buffers.* `look()` answered the first stop it found, the
   terminus marker for the driving car, though the end of the track comes to the far carriage first. With two
   carriages they hit the end at full cruise and the couplings closed to 2.95 and 3.25 (the cars are 3.25 long).
   Repair: having found a stop while pushing, it looks on a train's length for the end. After: the driving car
   stops at 9.2 with the last carriage at 2.5 (the end), couplings 3.350 to 3.350 over 544 samples.

**Checked, and how.**
- *The generator's check, proved on the fault he saw*: fed the model as it was (`scripts/train_view.py --old`)
  it reports 6 faults, among them "metro_train in the subway hall: 8 of its boxes in the platform, up to 2 px";
  fed the new one, none. It reports one thing it knows and leaves: the metro's saloon stands 3 px in a hall's
  pillars (the old one stood 2 px in them).
- *Pictures*, `~/.cache/cityworld-cyberpunk/renders-trains/` (25; `python3 scripts/train_view.py <dir>`): each
  train looking along the track in every place above, with the other track's train, from the side at a platform,
  and as a shaded shape. Looked at: no body crosses a platform's line or a wall; the only red is the pillar.
  They are drawings of the generator's numbers, not the game.
- *The build* (`./gradlew build --offline`), and `scan_jar.sh` on the jar: `halt/exit=0 Timings=0 debug=0 (156
  classes)`; on a copy with a planted `System.exit`: `halt/exit=1`.
- *Automatic mode, on a headless dev server* (port 25640, RCON; `~/.cache/cityworld-cyberpunk/autotrain/`:
  `start.sh`, `drive.py`, `analyse.py`, the runs' csv files). Trains summoned on a flat world with exactly the
  data `parkTrain` writes, their places read four times a second:
  a maglev train and two carriages waited 191 ticks, ran to the stop marker (x 24.5, the marker's middle), waited,
  ran to the terminus marker, waited, came back tail first, and so on for 2,761 ticks; a metro train and a carriage
  with no markers stopped at the middle of a line of yellow concrete and at each end of the track; **the
  control**, a train with the same data and the mod's own mark (`CyberSeen`), never moved.
- *Both mods in one server* (the City Kit's jar of 13:55 beside ours; `drive2.py`): the kit's train stopped over
  our stop marker and our terminus marker, ours over the kit's two; nose to nose on one track they were never
  nearer than 3.350. (There the kit's train, which has not the first repair, went back after 192 ticks; ours,
  standing behind it later, after 591.)
- *A generated Cyberpunk world* (`world.py`, `scan.py`; seed 20261228, 1,296 chunks, CityWorld's 8.2 jar of
  14:21): CityWorld laid 46 of our stop markers and no lapis or gold; it parked 10 metro trains and 20 carriages
  (no maglev train stood in that area); 41 of 45 vehicles followed moved by themselves, and five times a train
  stood 192 to 199 ticks exactly over one of our markers.

**Not checked.** Anything on a CLIENT: how the new models look in the game, whether the floor reads level with
the platform, the seats, the name's height, a click on a door (the pick box is read from the game's source, not
tried). A maglev train in a generated world (none was parked in the area sampled). Anything that needs a player:
the driver's keys, switching the mode, the action-bar lines, coupling by hand, the item. A terminus marker in a
generated world (there was no terminus in the area). A slope. A dedicated server with players.

**What CityWorld would have to change** (it was not touched):
1. **A vanilla rail stands in the guideway at every stop.** `Support/Railway.stopRail()` (224-226) lays
   `minecraft:rail` over a stop's marker unless the line is electric. Measured in the generated world: 46 of 46
   markers lie under `minecraft:rail`, 44 of them in the monorail and 2 in the maglev track. It wants to lay the
   line's own track over a PACK'S marker (the vanilla rail is for Improvement Minecarts).
2. **The hall's pillars** are 8 px from the middle of each track, so any saloon wider than a block stands in
   them. A look that could leave them out, thin them, or set the two tracks a block further apart would let the
   metro be wider.
3. **`SPACING`** (3.35) is a system property: a longer car needs it by pool or by look.
4. **A terminus's marker is three rails from the buffers**, less than one carriage: a train coming home tail
   first stops by the end of the track, never over the marker (harmless since repair 2, but the marker does
   nothing for it).

**Left to do:** the owner's look on a client; the two repairs into the City Kit's `TrainEntity.java` (the
coordinator's: that repo was read only here); then as 6p's list.

**Since, by the main session (2026-12-28 15:30 to 15:45):** the report's first ask of CityWorld is done in its 8.2
working tree: `Railway.stopRail()` lays the line's own track over a pack's marker. The same world again (seed
20261228, 1,297 chunks, `autotrain/world2-*`): 46 stop markers, 44 under `monorail` and 2 under `maglev_rail`, none
under a vanilla rail (every vanilla rail left is in the mines, y 23 and below); seven stands of 194 to 201 ticks
over a marker; no `populateLots FAILED`, no error line. Both repairs to the entity are in the City Kit's
`TrainEntity` too (its run: two trains nose to nose now stand 600 ticks, 190 before). The jar and CityWorld's are
in the owner's `CyberPunk` instance since 15:45. Still seen on NO client; the other five asks of CityWorld stand.

### 6r. One key each, doors, getting off on the platform, strip lights, the raised beam (2026-12-28 night, UNCOMMITTED)

Owner, 2026-12-28, after riding them: "uncouple and autoamic for trains is same thing now...", "can shift-exiting
train put player on platform if possible instead of n tracks lol", "and - opening and lcosing doors at station would be
good too", "can we port floresent lights to [Cyberpunk] too - in the building pools and subways same as citykit", "the
cyberpunk monorail - would look cool with a rail raised in midel of model - would fit in the slot of the monorail".

- **The trains' mechanism** (`entity/RailTrainEntity.java`) is the City Kit's `TrainEntity.java` with this mod's names;
  a change to one is a change to both. The rules, the numbers and the test are in the kit's `PLAN.md` section 10:
  sneak and use is couplings only, the driver's jump key is automatic only; doors open on the side where a platform
  stands and shut before an automatic train leaves; whoever gets off is put on the platform where there is one.
- **Doors here:** the metro and its carriage, the maglev's driving car and its carriage (`scripts/trains.py` `DOORS`; the
  build stops if a pair of leaves has no wall to slide along). The maglev's benches moved to the middle, clear of them.
- **Strip lights** (`scripts/strip_lights.py`, `block/StripLightBlock`, `StripLights`): `strip_light` (light 15) and
  `flickering_strip_light` (light 7), drawn in this mod's own look, on a wall, under a ceiling or on a floor. They fill
  the look's copy of CityWorld 8.2's two pools (`#cityworld:look/cyberpunk/light/strip` and `strip_broken`), so with the
  City Kit beside this mod a Cyberpunk city takes these and no other city does: neither doubles the other.
- **The monorail's beam** has a raised rail down its middle (`scripts/rail_kit.py` `monorail()`: eight wide, two high, a
  lit strip on it) that runs in the slot between the metro's skirts, a pixel clear of each.

- **The fire escape's handrails** end upright and are a little in from the cell's side, where a wall in the cell above has its
  face (`scripts/fire_escape.py` `bar()`; the City Kit's `PLAN.md` section 11 has the owner's words and the measure).

**Checked:** the rig's 89 claims (the kit's section 10); in a generated Cyberpunk city without the kit (1,296 chunks, seed
20261228): 4,308 strip lights in buildings and 8,520 in the subway, no line of end rods left there, none floating in the part
looked at, no `populateLots FAILED`, no error line; 30 parked or running metro vehicles, 120 riders put off: on the platform
or on the tunnel's floor, none on a rail; a maglev stood at both tracks of the city's one maglev station: the platform's
doors only, the rider on the platform whichever way they look. **On a client** (Vivo, muted): both trains at a platform and
off it, the beam in the metro's slot, the strip lights at night, a player riding the kit's metro, switching automatic by the
jump key (it ran) and getting off onto the platform.

### 6s. A train turns back at the edge of what is running (2026-12-29 night, UNCOMMITTED)

The owner, 2026-12-28 23:55: "subway and mainline trains looking great - tho i rarely see a placed one. im guessing the
automate off and drive into unloaded chunks right?" Half of it. A train on automatic never drives into a chunk that does
not run: it stops at the edge. But it stood there for good, so every train of a city ran out from its station once and
ended in a tunnel at a chunk's border. In his save (`New World (204)`, simulation distance 12; the measure is
`~/.cache/cityworld-citykit/trains_in_save.py` on a COPY of the dimension): 14 trains, 9 of them on automatic at such an
edge, and 21 stations of 23 with no train.

**The change** (`entity/RailTrainEntity`, setting `trains.edgeWait`, 100 ticks; 0 = it stands there as before): at the edge
it waits that long, in case the edge moves on with a player, and then goes back the way it came. A train that pushed its
carriages there knows how many it has and asks for no more running track behind it than they stand on.

**Checked headless** (`~/.cache/cityworld-cyberpunk/autotrain/edge.py`, two tracks with nothing at their ends, 100 s): a
train with two carriages and one alone turned at both edges, five times, couplings 3.35 throughout. The control with
`edgeWait = 0`: both went to the edge at 63.5 and stood there for the rest of the run. **Not seen on a client**, nor
counted again in his save.
**In a generated city** (1,024 chunks forced, seed 8675309, the deployed CityWorld and `cyberpunk-rails-j.jar`, 90 s): of 13 trains 12
ran 180 to 545 blocks and turned up to five times, all 39 vehicles still there; the thirteenth stands at x 268, outside the
forced chunks. No ERROR line (`world3.csv`, `world3.out` in that folder).

### 6t. Six models whose faces fought for one place (2026-12-29 night, UNCOMMITTED)

Found with the City Kit's `scripts/face_fights.py` (two faces on one plane, looking the same way, both seen, their pictures
or their glow differing: the game draws one or the other by the angle), in the blocks the kit has from here: 63 pairs.
`vending_machine` and `wall_vending_machine` (the lit front stood 0.01 px off the dark one: across a street the game cannot
tell them apart; 0.06 now), `dumpster` and `garbage_can` (the lining's side walls ran on under the front and back ones),
`crane_magnet` (its bars in its ring and chains), `yagi_aerial` (the mast's ends in foot and boom). Repaired in
`gen_blocks.py`, `street_kit.py`, `wall_kit.py`; 13 model files changed, nothing else; 0 pairs after. Measured from the files,
compiled into `cyberpunk-rails-j.jar` (01:29, compared entry by entry with `-i`: those 13 models, the train's classes,
the setting and its text differ, nothing else) and **not seen on a client**. `~/.cache/cityworld-citykit/cyber_fights.py <repo> [word]` looks at any
other block of this mod.

### 6u. The rest of the flicker, and packing boxes (2026-12-29 morning, UNCOMMITTED)

His word on the four blocks and two sofas 6t left: *"hadnt noticed - either flickering is same colours so not notiable - or a
place i cant see. regardless - someone will so best tidy up."* Counted before and after in every state the game can show:
`light_truss` 768 to 0 (stubs on its own axis; the blockstate named states the game never makes), `kiosk` 388 to 0,
`market_stall` 58 to 0 (the upper post also read past its 16-row picture), `food_truck` 12 to 0, the two sofas' outer corners 4
to 0. **All 168 blocks of the mod, 13,231 states: 0 pairs.** Changed in `street_kit.py`, `furniture.py`, `billboards.py`;
28 files. Drawn before and after with the kit's `render_models.py`: they look the same but for a stall's post. Measured from the files and
**not seen on a client**.
`cardboard_boxes` is in CityWorld's new pool `furniture/moving_box` (8.2's buildings to let), in both looks.

### 6v. Leather at its own scale (2026-12-29 evening, UNCOMMITTED)

His word, asked whether the City Kit's repair of the sofas (its PLAN.md section 13) should come here too: *"yeah fix cyberpunk
too"*. `box(whole=True)` in `furniture.py` laid the whole 16 by 16 picture on every face of a cushion, so a seat's front two
pixels high was sixteen rows crushed into two. It is `about=QUILT` now: each face shows the picture at its own scale, centred on
the leather's one seam. Both leather sofas in their five shapes and both office chairs: 12 models, nothing else in the mod
changed. The measure is `~/.cache/cityworld-cyberpunk/squash.py <repo> 1.6` (12 sofas and chairs listed before, 0 after; what it
still lists is rails, rims and swatches of one colour). The kit's own copy of this file (`scripts/cyber/furniture.py`) is
left as it was: the kit mends what comes out of it.

### 6w. The City Kit's rooms, offices and roadside, in this mod's look (2026-12-29 evening, UNCOMMITTED)

Owner, 2026-12-29, about 20:20: *"we've gone one way - pulling things into citykit from cyberpunk. What have we base in
citykit that should go the other way? (or should with a cyber-reskin lol)"*, and to the table he was given, *"yeah go
ahead"*. The table:

| | What | Here |
|---|---|---|
| Reskinned | bathrooms, toilet stalls, kitchens, shop racks and tills, clothes rails, office things | `scripts/rooms.py`: 40 `gloss_*` pieces (black gloss, lit edges) for the sleek districts, 31 `worn_*` (the patched and rusted ones) for the rest; `privacy_glass` and its pane |
| Reskinned | kerbs, indoor stairs | `scripts/halls.py`: `sidewalk_step` with a lit edge; `lit_concrete_`, `lit_marble_`, `worn_concrete_stairs` with their platforms |
| Reskinned | gas pump, letter boxes, ATM, speed and priority signs | `scripts/roadside.py`: `charging_post`, `parcel_lockers`, `neon_atm` (reads Standards, as the kit's), 24 speed signs, stop, give way and yield, lit |
| As it is | worn asphalt, potholes, stop line, tunnel, dead end, hill and motorway signs | the kit's own pictures, kept in `art/roadside` |
| Left out | picket fence, the 12 wooden banister sets, tile and slate roofs, the white mailbox, mugs and paper trays | |

**How it is made.** The shapes are the kit's: `scripts/room_shapes.py` is a copy of its `kit_rooms.py`, brought again by
`python3 scripts/rooms.py --bring <kit checkout>`; the kit's sign and road pictures by `roadside.py --bring <kit checkout>`.
Both are repainted here, and what glows is a second face 0.04 of a pixel before the first. The Java came over with the
names changed (`block/`, `atm/`, `compat/StandardsBank`). CityWorld lays all of it from the 8.2 pools, so **the
mod's `[7.5,)` on CityWorld must become `[8.2,)` before a release**.

**Roads.** `worn_road` (main roads of the works and the sprawl), `worn_yard` and `worn_street` (half the works' and half the
lowrise's side streets: a district draws one of its kinds by weight) and `back_street` are worn asphalt; `holed_street` has a
pothole in eighty blocks.

**Charging posts** stand at CityWorld's three gas stations by `schematic_fitout/charging_*.json`, whose `looks` (new in
CityWorld 8.2, made for this) keeps them out of every other world.

**Two faults the runs found.** 53 chunks could not be saved in the first city with a coffee machine in it: the block is a
vanilla brewing stand of ours, and the game refuses one its block entity type does not list
(`BlockEntityTypeAddBlocksEvent`, `CyberpunkMod`). And the game drops a WHOLE model when one element lies outside -16..32,
which only a client says.

**Checked, 2026-12-29 night** (seed 20261129, CityWorld's 8.2 tree). *From the files:* 2,253 models, none out of bounds; no
two faces in one place in any state of the new blocks. *In generated cities, headless* (seven, 25 to 225 chunks each): no failed
lot, no error, no chunk that could not be saved; every room, office and shop fault count 0 but for floor cells outside the walls
that the measure takes for floor, two shelves that front a wall and 19 room cells cut off (small gaps beside furniture, as in the
kit's cities); 32 charging halves at a `gas_stop`; a Modern gas station with the mod installed has none of its blocks. **With the
City Kit installed too** no road, kerb, sign, pump, cable or stair of the kit's is laid: only its mugs, paper trays, lamps,
crates and screens join in. *Seen on a client* (Vivo; pictures in its `pics/cy*`): kitchens, bathrooms, washrooms and shops of both
looks, a worn street and its crossing, the lit kerb by day and night, the stop sign, the ATM, the parcel lockers, the marble and worn
stairs, the charging posts at night. No model failed to load.
Also seen: offices of both looks (glass partitions, copier, phones, filing cabinets), a gloss meeting room with its holo board and a worn
one, the lit concrete stairs, a roundabout with the kerb round both edges by day and night. **Found by looking:** a mirror's lit edge
showed through the dark privacy glass from the street; its picture blocks 97% now, not 89% (`scan` in `scripts/rooms.py`; jar
`cyberpunk-rooms-f.jar`). **Not looked at yet:** that denser glass, the lit speed signs, a back street.
**Not tried:** the ATM's screen with Standards in this mod (its code is the kit's, where it was used against Standards 1.13.4), and anything by a
player's hand.
**Since then (2026-12-30):** the denser glass, the lit speed signs and a back street were looked at on a client and are right; and a
partition fills its cell at the end of a run, as the kit's does (its PLAN.md section 15).

### 6x. The executive apartments, planned (2026-12-30, night, UNCOMMITTED)

Owner, 2026-12-30 about 00:15: *"the cyberpunk "executive apartments" is a bit cluttered - could do with the same overhaul
overnight to make it more structured and understandable - but with bigger fancier aprtment builds."*

`building/executive_apartments.json` (written by `scripts/gen_data.py`: change it there) names CityWorld 8.2's
two new interiors: `cityworld:lobby` on the ground and `cityworld:grand_flats` above, its walls set in by one block. A floor
is one home in each chunk: the stairs come up to a landing with one front door, behind it a great room with the kitchen, and
off that the bedrooms, the best of them with a bathroom of its own. The plan is CityWorld's (`Support/GrandPlan`,
`FitGrand`); this mod's pieces fill it through the pools. Storeys here are four high, which no straight flight fits in the
well it has: CityWorld winds the stairs round it.

**Checked:** outside the game, 1,024 floors without a fault; in generated towers (`cy-exec-b`, `cy-spire`, `cy-mega`) no failed lot;
seen on a client. `scripts/room_map.py` of CityWorld finds three cells cut off in each of two towers. What the walk up the stairs
of every floor found is in CityWorld's `CLAUDE.md`, "Round 16". Jar: `~/.cache/cityworld-cyberpunk/spike/cyberpunk-rooms-h.jar`.
**Small points of taste, left:** a pink cherry shelf in a black gloss bathroom; bare floor under a coffee table on a rug.

### 6y. Cells, cold cabinets, racks, control rooms, chemicals and block cars, in this look (2026-12-30, UNCOMMITTED)

The City Kit's round of the same day (its PLAN.md section 16, with the owner's words), in this mod's two looks. (6x was taken.)

| Pieces | CityWorld's pools (this look's own copies, `look/cyberpunk/...`) |
|---|---|
| `gloss_` and `worn_` `cell_bars`, `cell_door`, `rack_upright`, `rack_beam` | `fittings/` the same names |
| `gloss_` and `worn_` `drinks_cooler`, `freezer_cabinet`, `chest_freezer`, `serve_over` | `furniture/chiller`, `freezer_cabinet`, `freezer_chest`, `serve_over` |
| `gloss_` and `worn_` `pallet`; `boxed_pallet`, `sack_pallet`, `drum_pallet` | `furniture/pallet`; `furniture/pallet_load` |
| `gloss_` and `worn_` `control_desk`, `control_cabinet`, `conveyor`, `factory_press` | `furniture/control_desk`, `control_cabinet`, `conveyor`, `factory_machine` |
| `parked_hover_car`, `wrecked_hover_car` | `fittings/block_car`, `fittings/block_car_wreck` |
| `chemical_green`, `_yellow`, `_orange`, `_red`, `_pink`, `_purple`, `_blue`, `_cyan` | `build/chemicals`, `build/chemical_fluids` |

Gloss is black with lit edges, a red lock and drums with a glowing band; worn is cream and rust. The names of the states are the kit's.

**How it is made.** `scripts/rooms.py --bring <kit checkout>` brings three files now: `room_shapes.py`, `car_blocks.py` and
`chemicals.py` (copies: change them in the kit). `scripts/hover_shells.py` is this mod's own: the three hover cars that are driven, as shells of
two blocks parked on their pads (eleven looks, by the place), and six wrecks down on the ground. The Java came over with the names
changed; `KerbBlock` is the kit's newer one, which joins cell bars too. **The chemicals** are the kit's in brighter colours and give light 7. Settings:
`chemicals.flowDelay`, `chemicals.flowLoss`, and `chemicalSight` on the client.
**Broken cables**: `CableBreak` and its three companions are CityWorld's session's; they compiled here as they came.

**Wrecks** stand in a ruined car park, where CityWorld lays them, and nowhere else. A spawn file for them was tried in two places and taken out: an
alley has no room (one in 576 chunks at odds of 1, in a sand garden), and in the works' yards the one that fitted stood on top of a tank.
In the roadway they would stand in parked cars: this look's streets are living ones, up to ten cars a district wait at the kerb, and
a spawn file can neither see one nor say "only where the city is a ruin".

**Checked, from the files:** 200 states of the 32 pieces and 29 of the cars, no two faces in one plane; no picture out of shape; the
generators twice the same; none of the new blocks in a pool outside this look; nothing in the jar that stops a server. **Headless, on a flat world:** the joins of
seven scenes in both looks, pools, tools, drops and slots; the cars' halves, drops and heights; the chemicals as the kit's. **In generated
Cyberpunk cities** (CityWorld's build of 13:46 that day; 24 by 24 chunks and 48 by 48): cold cabinets, counters, pallets, cells with their
doors, racks with their beams, control rooms, chemicals in three colours, and parked hover cars, every one whole; no failed lot, no error. All 910
kerbs of one district joined as they should with the newer `KerbBlock`.
**Checked again by the CityWorld session, 2026-12-30** (jar of 15:10, CityWorld round 17, 25 by 25 chunks, seed 20261129): cables parted 268 of 670 in a ruined
city of this look and 0 of 692 in the same city alive; cold cabinets, racks and pallets in both; no failed lot, no error; no wreck met in that place.
**Not shown:** a conveyor or a press in a city (none was met; both are in their pools); a wreck in a ruined car park of this look; anything on a client.

### 6z. The track stands up where Slash Rails has smoothed it (2026-12-30, night, UNCOMMITTED)

Owner, on the checklist, with a picture: "the monorail track is flat ? but the item and hand placed ones are correct raised rail. I like the grey pad bit either side of "flat" but
it needs raised middle. if i middle click in creative on the "flat" i get the correct raises one."

- **Why:** Slash Rails replaces the model of every rail in a smoothed run by a flat ribbon of the block's picture. CityWorld asks it to smooth each subway bend, and a run takes in up to 512 rails of the straight
  track either side, so most of a subway lay flat; a rail put down by hand belongs to no run. The maglev's guideway did the same. (Every client picture of the beam before this was taken without that mod.)
- **`client/SmoothTrack`** lays our straight track's own model along the ribbon's pieces, for the four track blocks. The mod is read by reflection: without it nothing is registered; with
  one whose parts have other names a line in the log says so and the ribbon stays. It wraps the models after the mod has (`EventPriority.LOWEST`). A piece of no length is passed over (the mod cuts one now and then).
- **The pad** he liked is part of the track now: a pixel high, the width of the block (`scripts/rail_kit.py` `monorail()`), half a pixel under the metro's skirts.
- **For the port:** each line's block models have another shape, and Slash Rails' classes may differ by version and loader: check `Runs.find()` against that line's jar.

### 6aa. The 1.20.1 line (branch `mc1.20.1`, MinecraftForge 47.4.23, Java 17; 2026-12-05)

Ported from the 1.21.1 line (`mc1.21.1` `35304c2`). Built as CityWorld's own 1.20.1 line is: ModDevGradle's
`legacyforge` plugin, `META-INF/mods.toml` in Forge's schema (`mandatory=`), a no-arg `@Mod` constructor, a
`pack.mcmeta` (Forge drops a mod's datapack without one), mixins named by the jar manifest's `MixinConfigs` with a
refmap. **Ship `build/libs`** (reobfuscated, SRG names), never `build/devlibs`. The generators write through
`scripts/mc1201.py` (old folder names, `forge_data` light, `{item, count, nbt}` results, copy_nbt, an
advancement's item list).

**Dropped on 1.20.1:**
- **Video on billboards.** WATERMeDIA is not built against here: `client/WaterMediaVideo` is a stub that never plays;
  screens show the built-in and drawn adverts (and GIFs/stills from the config folder) as before.
- **Jade's statue tooltip** (`client/JadeStatues`): not built against; with Jade installed a statue's hearts show.
- **The in-game config screen**: the client option (Steady lights) is in `config/cityworld_cyberpunk-client.toml`.
- **The mannequin** (as on 1.21.1): every statue is a hologram.

**Done another way on 1.20.1:**
- Registration: `compat/DeferredRegister`/`DeferredHolder`/`DeferredBlock`/`DeferredItem` wrap Forge's
  `RegistryObject`, so the registration code reads as on the other lines.
- No data components: a hologram's shown block is its item's `BlockEntityTag.shown` (the game loads it into the
  placed block entity itself); a cable spool's start is its tag `cable_start`; a hover car's design and paint are its
  item's `EntityTag` {id, Design, Paint} (the painted-car recipes carry it as the result's `nbt`).
- A hologram figure's player is an id and a name (no profile serializer); the client fills the skin in through the
  session service, cached.
- Paintings are registered in code (`CyberPaintings`, GENERATED by `paintings.py`): painting variants are not data
  on this line. Titles and authors are language keys, as on 1.21.1.
- Neon sign text is drawn by reflection on `SignRenderer`'s package-private steps, found by their parameter types
  (no access transformer, so no names to remap).
- The searchlight's beam uses a render type of its own (lightning shader, additive, no depth write): `dragonRays`
  does not exist here.
- The glass door has a block set of its own (no copper door set on 1.20.1).
- Cabinets and lockers are added to the bin's block entity type when it is built (no `BlockEntityTypeAddBlocksEvent`).
- Eye height and step height are entity methods (`getStandingEyeHeight`, `setMaxUpStep`), not attributes; a rider's
  seat is placed in `positionRider` (no passenger attachment points).
- Blocks: one `use()` that asks the item first and then the empty hand, as the later lines split it.
- `AcquirePoi`'s lambda is named both ways in the mixin (`lambda$create$6`, shipped `m_257163_`): Mixin's processor
  cannot put a lambda in the refmap.
- The eight neon signs, the market stall and the kiosk are `variants` over `forge:composite` models
  (`models/block/_mp/`, about 13,000 small files), not multiparts: 1.20.1 bakes a multipart once per block state with
  every part, which ran a 1.21.1 client out of memory (`scripts/mc1201.py`, as `mc1.21.1` `dd3d9f3`). Dev client on
  this line: models baked with no errors, 878 MB of heap in use after a full GC at the title screen.

**Since 2026-12-31:** The rounds of 6p to 6z are on this line since 2026-12-31, for CityWorld 8.2 (`mod_version` is still 1.0.1 and the CityWorld range `[7.5,)`: the
release is another day's). Main's Java was merged by three-way merge and the new classes take the form City Kit's branch of this
Minecraft has for them; every file under `src/main/resources` is main's, put into this line's form by `scripts/dialect.py`, never by hand.

- **`scripts/dialect.py`** replaces the line's own hooks (`mc1211.py`, `mc1201.py`): `gen_blocks.py` and `gen_data.py` call it as their
  last step, `dialect.py --from <a checkout of main>` converts main's generated files. It is one file for 1.21.1 and 1.20.1 and for both mods
  (City Kit's lines make the same files with it), and its doc names every change it makes. Two passes over one tree change nothing.
- **Item definitions, freely turned boxes, blocks of very many states, no render states, Slash Rails:** as on 1.21.1 (that branch's section 6aa). Slash
  Rails' Forge build for 1.20.1 (0.4.0) has the same classes; read from its jar, not seen in a game.
- **The coffee machine** joins the game's brewing-stand block entity by the access transformer (no event for it here). The transformer's names are SRG.
- **The cash machine's** two messages go over a SimpleChannel (`atm/Atm`, version "1", both sides).
- **A booster** is a powered rail by the protected constructor (`RailBlocks.booster`): the public one makes an activator rail on this line.
- **Seats:** a player's own riding offset is -0.35 here, where the later lines lower a player 0.6. `SeatEntity` makes it up now (a sitter was 0.25 of a
  block too high in 1.0.1), as the trains and the hover car do. Worked out from the two games' sources.
- **The hover car does not drown:** the tag that says so on 1.21.1 is not in this game, so 1.0.1's did nothing; the class says it now.
- Where the section above says `scripts/mc1201.py` or that `paintings.py` writes `CyberPaintings`, it is `dialect.py` now.

## 7. The world, as generated tonight

`cityworld_cyberpunk:cyberpunk`: CityWorld's Modern behaviour (subway, malls, shops, furniture), its own
settings entry (60 floors, `ruralnessLevel` -0.2, skybridges on, palette set `cyberpunk`) and its own palettes:
carbon and dark metal with corporate glass in the highrise core, concrete and plating in the midrise, rusted
and patched sheet in the lowrise and neighbourhoods, lit corner columns on some towers.

**By mid-morning** the test area also has the mod's real pieces, placed through spawn files: 381 neon signs in
six colours with mixed designs, 500 air-conditioners, 110 wall ducts, 36 dumpsters, 34 heaps of rubbish bags,
112 satellite dishes, vending machines, and market streets with stalls and crates. A dev client loads the mod and
CityWorld together with no model, texture or blockstate errors (1.21.11). That checks the files parse; it is not
a look at the city.

**Later the same morning** (after the district mix, street dressing and trim): farm and outland districts are
gone (94 and 45 of 576 became industry, lowrise and midrise; every district the mix does not name is unchanged);
in the 17 by 17 chunk test area there are lit signs on facades, 215 wall grilles, bins in alleys, 214 roof
aerials, and floor-line strips of neon on some towers (about 17,000 neon blocks, up from about 300).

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
| 1 | A mod's palettes apply to every Modern world: palettes are keyed by CityWorld's built-in styles, and a mod cannot add a style | CityWorld hook: `world.look` (built) |
| 2 | One palette for every district: no way to make the core and the slums differ | CityWorld hook: palettes by district (built) |
| 3 | Finding the district of a building from inside the palette pick would re-plan the district being planned | The lot passes its own district in; documented in the code so the next person does not try the other way |
| 4 | "Less nature" has one dial, and its documentation only mentioned making a world more rural | A negative value works (measured, section 7) but only slides the fixed ladder: farms grow with the towers. Docs now say so; real control is `cities.districtMix` (built) |
| 5 | Neon had nowhere to go: no palette part was a trim or a strip | CityWorld hook: `building/trim` (built) |
| 6 | The model key for full-bright faces is different on almost every Minecraft version | The block generator will write per-version models; 1.21.11 only so far |
| 7 | No way to ask "what mix of districts do my settings give?" without generating a world | `-Dcityworld.probe=survey:schematics:<n>` prints platmaps by district as a side effect; now mentioned beside `districtMix` in the settings docs. It deserves a name of its own |
| 8 | Spawn files could not be limited to a world type either (their `styles` only knew the built-in styles) | `styles` now also matches the world's look (built) |
| 9 | The spawn file format is at Minecraft's 16-field limit for this kind of file, so "where" could not get new fields | The new places are values of the existing `at` field, with the height band written inside it (`facade:8-20`) |
| 10 | I first named the setting `paletteSet`; within hours it selected spawns too | Renamed `world.look` before anything shipped. Name a hook for what it is, not for its first use |
| 11 | A first design for "city may stand past its edge" style limits is easy to get wrong by picking a number | (From the mall fix the day before.) Measure why things are refused before choosing a limit |
| 13 | Minecraft refuses a datapack path with a capital letter, and CityWorld's own schematic folders are capitalised (`Midrise`) | Datapack schematics use lower-case family folders; the docs say so and quote the log line Minecraft prints |
| 14 | A mod's buildings would have appeared in every Modern world, like its palettes and spawns before them | Sidecar `Look:` line (built). The same question will come up for every new hook: "how is this kept to one world type?" should be asked at design time |
| 15 | A sign block with eight designs needed eight spawn files | `[design=*]` in a spawn file's block (built) |
| 16 | A market needs several files (stalls, crates, fires) to choose the same streets, and each file rolls its own dice | The market roll belongs to the street, not the file (built) |
| 17 | Nothing headless shows what the city looks like: the region renderer colours unknown blocks by a hash | A dev client confirms models and textures load without errors (done for this build), but the look itself needs eyes in game. A renderer that reads a mod's textures would close the gap |
| 18 | Street dressing lands on every building of a district, the clean corporate pyramid included: a spawn file can name lots to include but not to leave out | Open. A `not` form for a spawn file's lists, or a sidecar line that says "no dressing here" |
| 12 | A pick is one per building and tags cannot weight entries, so "40% of towers lit" has to be done by how many lit and unlit blocks are in the tag | Works, but it is clumsy. A weighted form for palettes (CityWorld's substitutes already have one) would be clearer |
| 19 | CityWorld draws pools from all over its code with no generator in hand, so "this world's look" was not reachable there | The look rides on the thread, set round planning a platmap and drawing a chunk (`MaterialTags.enterLook`) |
| 20 | Wood everywhere: CityWorld names spruce and oak fences directly in over a dozen places (sign posts, aerials, bridge rails, mine props), more than a pool each would be worth | A swap file per look, at the same seam as the substitute data map (`cityworld:look_swap`) |
| 21 | A spawn file places one block per spot: no pairs, no two-high pieces, nothing that joins up | `row`, `stack` and the neighbour pass; the Spawn record was at the codec's sixteen-field limit, so the new fields ride beside it (`Codec.mapPair`) |
| 23 | A road mod's kit was set aside by our own `street/surface` palette (a pack's road over a mod's), so our first dark road had no markings, kerbs or manholes, and CityWorld fell back to white blocks for its centre dashes | Give the road as the look's `fittings/road` pool instead; the kit finds `asphalt_half_broken_line`, `asphalt_crosswalk`, `asphalt_manhole` and the namespace's `sidewalk_step` by name. Documented why a palette and a kit do not mix |
| 24 | A centre line one block wide is too wide; Macaw's own line block never centred on CityWorld's road either | Two half-line blocks, stripes on the touching edges (built, item 17) |
| 25 | Stalls stood on a live road among the traffic, scattered by spot | Pedestrian streets, and stall rows along the kerbs (built, item 13) |
| 26 | A ruin in a standing world caught fire from end to end: decay embers are a world setting tuned for wrecked styles | The world's `decay.oddsOfDecayFire`, set low here. A per-district fire chance would be the finer tool if wanted |
| 27 | "The alley" meant two things: the foot of any wall, and the narrow gap between two buildings that is not a road | A second spot kind, `gap`, that looks for the facing wall (built, item 15) |
| 28 | A cable is a row of blocks that hangs in the air: the row rule ("on a floor or against a wall") stopped it at once | `run: across` drops that rule and requires the far end instead (built, item 16) |
| 29 | A row of pipes along a wall ran on along a market stall's front (only the first cell needed a wall) | A wall row needs a wall behind every cell |
| 30 | A roundabout's statue and a road's booth were dressed with ducts and posts: a road chunk's own walls counted as facades | On a road, facade spots are the buildings beyond the chunk; a roundabout's middle and a road's roof get nothing |
| 31 | Pavement blocks were full blocks, so a market street stepped up a whole block from the road | Slab pavings: CityWorld's sidewalk is half a block, and a slab palette fits it |
| 32 | A slung cable cannot be blocks, and a cable record kept as level data (the reference mods' way) cannot be placed by worldgen | The cable lives on its bracket's block entity; `run: span` writes the far end there (5.15) |
| 33 | 101 of 151 street cables were refused while the far end had to fall in the same chunk | A span may end in the next chunk; only its record says where, and the renderer draws the fixing on that wall |
| 34 | Every sign CityWorld writes was oak or birch, with no way to name another | Two sign pools (5.16) |
| 35 | Neon text needs to be lit from the start, and CityWorld writes plain text | The sign's block entity starts with lit, coloured default text; CityWorld only sets the words, so both survive |
| 36 | A fire escape is many blocks in a fixed shape, a floor apart, as high as the wall: no spawn layout could say that | Spawn files stack structure templates (5.18) |
| 37 | The stair fire escape (two deep) was refused in most alleys: the gap inside one chunk is often one block wide, and a six-wide piece from a random spot ran off the chunk | The piece slides along the wall; a one-deep ladder kind for narrow gaps (0 → 50 fire escapes in 17×17 chunks, up to 60 blocks high) |
| 38 | Bins needed loot without CityWorld knowing they are bins | The spawn file sets `{LootTable:...}` in the block's data; CityWorld leaves a tabled container alone |
| 39 | Market stalls vanished once the market paving became slabs: a slab's top is not "sturdy", so no spot was found | Slabs count as floors and are made whole under what stands on them; the stall rows are laid whole (5.20) |
| 40 | A cable bracket held one wire, straight across: no bundles, no angles, nothing slung along one building | `fan`, `spread`, `run: drape`, and `cityworld_spans` for every wire (5.19) |
| 41 | A duct beside an AC unit did not join it: a duct joined only ducts | The mod's duct joins a block tag (`duct_joins`), and the AC-on-a-duct is a structure piece (5.18), so the two are placed together |
| 42 | Vanilla's bars (the metal fences) join only bars, walls and solid faces: never a gate | The mod's fence is a bars subclass that also joins its gates; CityWorld's gate pool (`fittings/gate`, look-wide) puts them in its paddocks and yards |
| 43 | A railing that is its own block stands in the middle of a cell and must join its neighbours: on a fire escape it joined nothing and showed as a post | The rails are the landing's and the stairs' own state (an edge each: `GrateBlock`, `RailStairBlock`), so a structure piece carries them turned with it. No hook needed |
| 44 | A structure piece had to fit inside its chunk, and most buildings stand a block in from the edge: the two-deep fire escape fitted in 5 places in 289 chunks | CityWorld: a piece may overhang the next chunk by four cells; a piece with nothing in its back row hangs from the one above (the drop ladder). 5 to 88 |
| 45 | A count is per chunk, so a band up a tower thinned to nothing, and each band re-read the chunk's walls | CityWorld: `per` (odds and count for each so many blocks of the band), bands may run past the roof, walls read once per chunk |
| 46 | A kerb, a planter or a park's low wall counted as a wall: a junction box in a roundabout, girders six high round a park | CityWorld: a wall is two cells of backing with the lower above the pavement; a `stack` needs the wall behind every row |
| 47 | A span's far end could stand `spread` below the first, down to head height | CityWorld: a far end is never below the file's band (or two below the first, off a floor) |
| 48 | A girder `across` a street was never placed: a row of 16 across a street of 16 did not look at the far wall, and a far wall set back from its chunk's edge was out of reach | CityWorld: the row looks past its last cell, may run four cells into the next chunk (`row` to 24), and a `gap`'s far wall may stand next door |
| 49 | A bridge's ramp passes pavement level, so `sidewalk` spawns stood on it | CityWorld: a bridge takes no `sidewalk`, `market` or `facade` spawn (`RoadLot.isBridge`) |
| 50 | A bridge's deck was birch slabs, with no palette part | CityWorld: palette part `street/bridge` (a slab, for the ramps); the mod adds an asphalt slab |
| 51 | A bridge's deck is half slabs: a kerb lip or a line cannot stand in a cell of its own on it | CityWorld finds the deck's own pieces by name (5.21); the mod adds a kerbed slab and a lined slab |
| 52 | Stall canopies overhung their cells and fought where two met | One stall block whose canopy joins its neighbours (north/east/south/west, as a fence does): an open side gets the overhang, a joined one none. Colours are a property, so stalls of any colours join, and CityWorld's neighbour pass (obstacle 22) joins a row as it is laid |
| 53 | An L-shaped stall is not a row, and a truck or kiosk is several different blocks | CityWorld stands a structure template on the ground (5.23); vanilla's template placement joins the pieces |
| 54 | A crane's mast counted as a wall (vent boxes hung off the quay's derrick) | CityWorld: neither cell of a wall's two may stand alone (a post has nothing beside it) |
| 55 | A crane's hook and lamp were a lantern and a torch, named in code | CityWorld pools (5.22) |
| 56 | A billboard of any size from blocks a spawn file can lay | Panels: each finds the rectangle it is in and draws its piece of one picture (a renderer); a partial rectangle was a strip, so `whole` (5.24) |
| 57 | Flicker has to be switchable for photosensitive players, and animated textures cannot be switched off | "Steady lights" (a client option): a resource pack inside the jar with still copies of every animated texture is laid over everything while the option is on; the screens' renderer reads the same option |
| 58 | Video needs someone else's media mod, whose licence rules out bundling and is not GPL-compatible | Optional, compile-only: one class names WATERMeDIA and is loaded only when it is installed. **Owner to decide** whether an optional link to a non-commercial, source-available library is acceptable in a GPL-3 mod (see 6c) |
| 59 | Spawn files stopped at y 254 (walls) and 160 above the street (roofs): the generator's old terrain ceiling | CityWorld: they reach the world's own top |
| 60 | No shopping district, and nothing but on/off for the seas | CityWorld: district `shopping` (only through `cities.districtMix`), `cities.oceans.seas`, probe `survey:seas` and `find:district:<name>` |
| 61 | A screen was refused wherever glass was behind any of its panels, and the towers are mostly glass | CityWorld: spawn `windows` (glass counts as wall for that file) |
| 62 | Nothing let a world be built from the player's schematics alone (a CurseForge comment) | CityWorld: `world.schematics` all/own/only and the Customize button |
| 63 | Wall files dressed the inside of a factory chimney: open to the sky and against a wall | CityWorld: a cell walled in on all four sides within four cells is a shaft, not a facade |
| 64 | A pack could change what a tower is made of but not its shape: floors, floor heights, window rhythm, taper, roof were the district's dice | CityWorld: building kinds (`cityworld:building`): a file per kind of building, sited or as a share of a district's picks; the fire and police stations are two |
| 65 | The clean highrise tower still wore ducts and cables on a district seam: a street chunk of the next district judged the wall by its own district, and hung them on the tower's floor-line ledges | CityWorld: a wall in the next chunk is skipped when that chunk is another district's; a kind with `flat` walls draws no ledges |
| 66 | A screen was hung wherever there was wall, so one in three faced the next building across a gap, and a board stood on a roof was turned at random, often to the roof's own stair box | CityWorld: spawn `view` (cells of open air in front; a standing piece with no heading turns to a side that has it) |
| 67 | Furniture pools were one per role for the whole world (and, since 7.4, per look): no way to put a steel desk in the sprawl and a glass one in the towers | CityWorld: a pool's copy for a district, read while a chunk there is drawn |
| 68 | Nothing let a pack have a schematic pasted as its own block, block for block (a hologram of a statue) | CityWorld: a fit-out file's `wrap`; the wrapper's block entity is told the block it stands in for |
| 69 | Shop trades are an enum in CityWorld's API: a street doc or a cyberdeck dealer could not exist | CityWorld: `cityworld:shop_kind`, a trade under another name with its own counter, stock and keeper; the trade stays the API's |
| 70 | A market could only be a street: nothing claimed a lot for an open square | CityWorld: a building kind of type `cityworld:square`, which market spawn files dress |
| 71 | The vehicle registry parked Immersive Vehicles' and Ultimate Car Mod's only, by their own save formats | CityWorld: a vehicle file whose `vehicle` is an entity type parks that entity with its `data` |
| 72 | A sidewalk tree, a park tree or a plaza sculpture as a hologram meant standing a template beside the real thing, anywhere there was room | CityWorld: wraps (`cityworld:wrap`), and boulevards for the street trees |
| 73 | A statue of a player in blocks needs the player's skin where the world is generated, and a download there would make a seed's world depend on the network | CityWorld: skins are files (its own list and a config folder); nothing is fetched |
| 74 | A statue's figure wore a default skin whenever its player was online | The mod's own bug: a profile with an id and a name is complete to the game and is never looked up |
| 75 | A tower that widens as it rises went undressed below each step | CityWorld: a wall under an overhang is an outside wall (5.33) |
| 76 | A street's cables, lights and banners were strung only where a building stood flush with its chunk's edge: a building's own chunk cannot see the far side of the street, and from the road's chunk a wall set back a cell was no `facade` | CityWorld: `overstreet` spots, drawn by the road's chunk (5.41) |
| 77 | Nothing stood on a roundabout's middle whatever a spawn file said: a guard kept every placed spot off a monument | CityWorld: a market island is let through for `market` files (5.40) |
| 78 | A seat that is an entity could not be sat on: an entity type that does not save cannot be mounted | The mod's own: the seat's type saves, and an empty seat removes itself |
| 79 | A pyramid three chunks square fitted in half the districts that rolled one, and the rest got one two chunks square, a third the height | CityWorld: the width rolled is tried everywhere before a narrower one, and never under the kind's least |
| 80 | A pack's bed for a field was laid in rows with earth between and water down the furrows, and crops tilled farmland under themselves through it | CityWorld: with a `farm/soil` palette the bed is whole (5.44) |
| 81 | A glasshouse had a doorway in every wall, most of them on to the next building, and stood to the lot's edge so the pavement stopped short of it | CityWorld: walls a cell in, a doorway only toward a road, a door part (5.45) |
| 82 | CityWorld hung one-block paintings only: a pack's big pictures were never seen | CityWorld: any size that fits the wall (5.48) |
| 83 | A pyramid's tiers could only be rooms in slots: no open floor | CityWorld: open plans as furnisher names (5.49) |
| 84 | A drive across the pavement was full blocks of road, half a step proud of a slab pavement | CityWorld: the road's own slab where it has one (5.50) |
| 85 | Water held by a waterlogged block drips under it | The mod's own: wet roots are wet by state alone, with no fluid in the cell |
| 86 | The look's swap of every wooden fence for a steel post reached the zoo: a habitat names its fence as a block, so pens were rings of posts and the animals walked out | CityWorld: a pool for a zoo's fence (5.52); ours is chain link. A swap is for posts; anything that must close needs a pool |
| 87 | Nothing let a pack change what flies: the balloon, the saucer and the airship were CityWorld's own drawings | CityWorld: `cityworld:airborne` (5.53), and pools for an airship's dress (5.55) |
| 88 | A spawn file's standing structure needed a floor under every cell, so nothing could hover | CityWorld: with a `lift` it hovers (5.54) |
| 89 | Nothing can ride a player: `startRiding` refuses a vehicle whose type does not save (the seat's lesson again, from the other side) | The mod's own: a rat on a shoulder holds itself there each tick |
| 90 | An airship needed two wild chunks side by side that stayed wild: in a world this built-up a road or a quay took one half, and none flew | CityWorld: airships along city streets (5.56) |
| 91 | The swap of every wooden fence for a post reached the bundled schematics too: a park's railing came out as a row of posts | CityWorld: a look's `joined` swaps (5.57); ours make a run of fence chain link and a wooden gate a chain-link gate |
| 92 | A patrol craft hovering over a roof wore neon signs: to a spawn file it is blocks, two high, with more beside them | CityWorld: spawn `grounded` (5.58), on our sign and screen files only |
| 93 | A rat on the shoulder walked its owner about: every living thing shoves what its box touches, and a rat held at the shoulder touches its owner | Ours: a perched rat pushes nobody (one named Remy still does, on the owner's word) |
| 94 | A screen showed the middle of its advert, as much as its shape had room for: an airship's 14 by 4 flank showed half a logo | Ours: the whole picture always: copies on a long screen, a stretch of up to a fifth, dark edges past that |
| 95 | Farm districts had bare road (no line, no kerb) each side of some crossroads | CityWorld's own, since 5.16: a farm district removes a roundabout but left its arms marked as a ring's. Fixed there for worlds made with 7.4 |
| 96 | Twelve one-block paintings were the middle square of a wide or tall advert, and two tall ones lost their sides at one by two | Ours: an advert hangs only at its own shape (the tall ones two by three); the equaliser painting is animated (a painting's picture is a sprite: a strip and an .mcmeta) |
| 97 | Every 16:9 video showed with a dark strip at each side once clips were shown whole | Ours, from a fact about WATERMeDIA: its texture is not the picture's shape (each side is fitted to 512 separately); the shape is read from the player's source size |
| 98 | A villager driving stood on the seat with its head through the roof, and rode backwards when it looked at someone | The game has no sitting pose for a villager. Ours: a mixin on the villager model (legs forward, no skirt) for one marked as riding a hover car; a lower seat for a rider who is not a player; the rider held to the car's heading |
| 99 | A car park's lamp posts stood in its aisle: nothing wider than two blocks could drive it, or back out of the bay beside a post | CityWorld: the posts on the lines between bays (5.61) |
| 100 | A multi-storey's decks are sized for a block car two by four: a hover car fills more than its bay and its aisle | Not solved: car parks are driven, multi-storeys are not. It wants CityWorld's decks laid out for a real vehicle (the owner's call) |
| 101 | A car that found its kerb place taken planned a new drive and sat five minutes behind the parked car | Ours: it waits for what is before its nose, and that was the parked car's corner. It goes sideways to its lane first |
| 102 | A drive given up left its car in the lane, and the cars behind queued and gave up too; a villager standing in an aisle held a car in its bay | Ours: a given-up drive ends at the kerb; a waiting car edges aside whoever is in its way (never a player, never a car) |
| 103 | Stray blocks a step above a roadway stopped a car: the plan says where the streets are, not what stands on one | Ours: every leg of a drive is swept for blocks when it is planned |
| 104 | The searchlight's beam ended in a hard rim however it was faded, and ending it where it met a roof left it short of what it pointed at (owner, twice) | Ours, from a fact about the game: the render type behind a name tag (`textBackground`) throws away every pixel fainter than a tenth, so a fade drawn with it is cut off. The beam is drawn as added light (`dragonRays`), always its full length, fading to nothing; under half as bright by day |
| 105 | A car driven by a villager moved in judders (owner) | Measured in the dev client: on the server its speed is even (0.291 a tick, to a thousandth), but a watching client's copy was not, and the nose pitched with every hitch (a nod of up to 6 degrees, all the way down a straight street). Ours: its place sent every tick, not every third; the pitch taken from a smoothed speed, more heavily where the car is only watched; its body held to its heading on every side (a turn on the spot was not shown, then jumped) |
| 106 | Patched sheet metal read as plates across a wall: each version darkened toward its lower right corner | Ours: `art.py flatten` takes the slow shading off and sets the four versions to one level; grain, patches and rust stay |
| 107 | A multi-storey's decks were sized for a block car: no real vehicle could park in a bay, pass along the aisle or reach a ramp but through a bay | CityWorld: the decks laid out again for worlds made with 7.4 (5.62). Ours: `traffic/Decks`, with a sideways move and a turn on the spot for the ramps |
| 108 | A car stuck at the foot of a ramp, going up and coming down | CityWorld: a vehicle is longer than a cell and rides as high as the step under its tail; the opening over a ramp runs two cells past its foot |
| 109 | A crowded city could not keep up: the server spent most of its time in villagers looking for beds and jobs | A fact about the game: every villager without a bed, a job or a meeting place searches 48 blocks round for each about every thirty ticks. Ours: that wait grows with the crowd (`Crowds`, a mixin on the game's `AcquirePoi`); 165 ms a tick to 68 with 408 villagers |
| 110 | A car drawn through a mirror (`pose.scale(-1, 1, 1)`) is dark | The first way the cars were mirrored. The game's entity shader lights the back of a face as facing away (per-face lighting on the no-cull types), and a mirror makes every face a back face. | Mirrored MESHES, generated (`cars.py mirrored()`), drawn the ordinary way. Seen side by side: the white Executive grey through the mirror, white as a mesh. |
| 111 | The subway and the railways read the same track pools, so one track could not be laid above ground and another below | CityWorld 8.2: `#cityworld:fittings/subway_rail*`, read first and by the subway only. (8.1's "electric" pools would have done it, but they are Railcraft's: a battery in each station and no carriages) |
| 112 | The train pools were entity tags read in every world, the same for the subway and a railway: a pack's trains stood in every world, and a maglev in the subway | CityWorld 8.2: `#cityworld:railway/locomotive|carriage` for a railway, and a look's copy of each train tag (`look/<look>/...`) |
| 113 | A train stands only where a track ends, and in a city that covers the map a line seldom ends: no maglev train in 84 chunks of line | CityWorld 8.2: `roads.kinds.railways.throughTrains`. Its first draw at 0.5 put a train on none of four platforms: an `Odds` made from seeds a few bits apart agrees on its first draws, so the chance is read from a hash |
| 114 | A guideway on gravel ballast | CityWorld 8.2: `#cityworld:rail/bed` |
| 115 | A tag that names an entity type no mod has registered is thrown away whole (seen with a jar built before the trains: all three train tags, Choo Choo's entries with them) | A fact about the game: an entry for another mod's type is `"required": false`; our own are plain, and ship with the entity |
| 116 | The dev tool's `cmd` runs from the world's origin, not the player: `@e[sort=nearest]` picked a train 170 blocks from the player | Ours (devtools): write `execute at @p run ...`; and `near <type> <blocks>` logs what stands round the player |
| 117 | Raised track lay flat along every smoothed run (owner) | Slash Rails draws a run as a flat ribbon of the block's picture. Ours: `client/SmoothTrack` (6z) |
| 22 | Blocks placed during generation never get neighbour updates, so connecting blocks stay unconnected | The spawn pass runs vanilla's `updateFromNeighbourShapes` over what it placed, so a modder's connecting block needs nothing special |

## 9. Decided (owner, 2026-11-24)

1. **Name and id:** CityWorld: Cyberpunk, `cityworld_cyberpunk`.
2. **Licence:** GPL-3.0-only, like CityWorld: "we want people free to reuse and open it up to look".
3. **Minecraft versions:** all six lines. Built on 1.21.11 so far; the other five follow once the shape settles
   (the block generator already writes resources from tables, so the per-version model keys go there).
4. **Art:** generated by the scripts, then refined by hand (he will pass textures through an image tool). A
   texture replaced by hand is marked `"art": "hand"` in the generator's table so a re-run leaves it alone.
5. **Land:** CityWorld's own land, so the city can be dialled up. A vanilla-land option later, maybe.
6. **Condition:** neglected but not yet ruined; in the worst slums the odd decayed or destroyed building.
   (Needs hook 5.5, condition by district.)
