# CityWorld: Cyberpunk

A neon cyberpunk city for [CityWorld ReForged](https://github.com/Sablednah/CityWorld-ReForged): dark towers plastered
with signs, market streets of kiosks and food trucks, alleys full of bins and rats, cables and flags strung over the
road, corporate pyramids, holograms, and hover cars that the townsfolk drive.

![Neon on a tower wall](screenshots/neon-tower.jpg)

It is also a worked example for anyone who wants to restyle a CityWorld city. Every block is the mod's own, but how
those blocks are used, and how the city is shaped, goes through CityWorld's **public** datapack hooks. Whenever the
mod needed something CityWorld could not yet do, the hook was added to CityWorld for every modder, and the mod then
used it like anyone else would. [`PLAN.md`](PLAN.md) section 8 lists each of those obstacles and how it was solved.

## What you get

**A world type, "CityWorld: Cyberpunk".** Pick it on the Create World screen (More → World Type). Its Customize
button opens CityWorld's own settings, so every CityWorld option still works.

| | |
|---|---|
| ![](screenshots/maglev-viaduct.jpg) | ![](screenshots/monorail-station.jpg) |
| A maglev train on its viaduct | The monorail subway |
| ![](screenshots/maglev-station.jpg) | ![](screenshots/market-corner.jpg) |
| A maglev station | Tea and noodles under the towers |
| ![](screenshots/neon-canyon.jpg) | ![](screenshots/market-street-truck.jpg) |
| A street canyon after dark | A market street: kiosks, stools and a food truck |
| ![](screenshots/festoons-and-flags.jpg) | ![](screenshots/alley-bins.jpg) |
| Festoon lights and flags over a shopping street | An alley: bins, rubbish and the odd rat |
| ![](screenshots/corporate-pyramid.jpg) | ![](screenshots/hologram-statue.jpg) |
| A corporate pyramid | A holographic statue in a square |
| ![](screenshots/holo-koi-and-trees.jpg) | ![](screenshots/zen-garden.jpg) |
| Holographic trees and a koi over a park | A zen garden: raked sand and stepping stones |
| ![](screenshots/hover-car-corner.jpg) | ![](screenshots/industry-cranes.jpg) |
| A hover car at a street corner | Industry: cranes, truss and cables |

**The city**
- Districts dealt for a sprawl: midrise blocks, highrise towers, shopping streets lit by screens, messy industry, and
  only a little farmland and park. Every district wears its own palette.
- Neon signs in many colours, half of them pictograms. Some tubes are failing and flicker.
- Billboards and screens of any size. Any rectangle of panels is one screen, showing built-in adverts, your own GIFs
  or pictures, or video (see below).
- Wall kit up every building: fire escapes with drop ladders, air conditioners, ducts and vents, satellite dishes
  and aerials, and wires.
- Graffiti on the slums' walls and down the alleys: a dozen tags.
- Cables, banners, flags and festoon lights strung across the streets, and between buildings in industry.
- Market streets and market squares, with stalls whose canopies join, kiosks (tea, noodles, news, parts) and food
  trucks.
- New buildings: a corporate pyramid (furnished tier by tier), a corporate spire, executive apartments and a
  megabuilding. Shops trade as street docs, cyberdeck dealers, noodle bars, arms dealers and more.
- Rooms fitted out in two looks: black gloss with lit edges uptown, patched and rusted in the slums.
- Zen gardens, hydroponic glasshouses and vertical farms, holographic trees and statues, searchlights, aerostats,
  police spinners and the odd airship over the street.

**Things to use**
- **Hover cars** in three designs and five paints. Craft one, or dye one to repaint it. Ride one like a horse. Villagers
  drive them by day and night: down the street, round roundabouts, in and out of car parks and up the ramps of
  multi-storeys. They keep to the side of the road your world drives on.
- **Trains.** Maglev trains run on dark viaducts overground and monorail trains in the subway. They couple up, and drive by
  hand or by themselves, stopping at each station and opening their doors on the platform side.
- **Rats.** Tame one with food, have it ride on your shoulder, keep it in a cage that joins up into a run.
- **Furniture you can use.** Sofas and chairs to sit on, and cabinets, lockers and bins to store things in.
- **Kiosk jobs.** A jobless villager takes a kiosk and becomes a Noodle Vendor, Tea Seller, Newsagent or Parts Dealer,
  with trades to match.
- Over sixty paintings, and a recipe for every block and item. Everything is in its own creative tab.

| | |
|---|---|
| ![](screenshots/gloss-kitchen.jpg) | ![](screenshots/gloss-office.jpg) |
| ![](screenshots/slum-shop.jpg) | ![](screenshots/builders-shop.jpg) |
| ![](screenshots/control-room.jpg) | ![](screenshots/chemical-vats.jpg) |
| ![](screenshots/neon-stop-sign.jpg) | ![](screenshots/alley-door.jpg) |
| ![](screenshots/megabuilding.jpg) | ![](screenshots/pyramid-koi-billboard.jpg) |
| ![](screenshots/shopping-street.jpg) | ![](screenshots/aerial.jpg) |
| ![](screenshots/skyline.jpg) | ![](screenshots/tower-and-banners.jpg) |

More pictures are in [`screenshots/`](screenshots).

## Requirements

- **CityWorld ReForged 7.5 or newer**: the mod uses the hooks 7.4 added, and its worlds are made the 7.5 way (highways cross deep water in glass tubes on the sea bed).
- One of these:

  | Minecraft | Loader | Branch |
  |---|---|---|
  | 1.21.11 | NeoForge 21.11 | `main` |
  | 1.21.1 | NeoForge 21.1 | `mc1.21.1` |
  | 26.1, 26.2, 26.3 | NeoForge | `mc26.1`, `mc26.2`, `mc26.3` |
  | 1.20.1 | MinecraftForge 47 | `mc1.20.1` |

  The lines differ a little where the game does. On 1.21.1, for example, every player statue is a hologram, because
  that version has no mannequin to stand on the plinth.

**Optional**
- [Jade](https://www.curseforge.com/minecraft/mc-mods/jade): statues show no health bar.
- WATERMeDIA 3: billboards can play video. It is a separate download with its own licence, and the mod does not include it.
- [Yuushya Townscape](https://www.curseforge.com/minecraft/mc-mods/yuushya-townscape) (1.21.1, 26.1, 1.20.1): its
  blocks mix in, as they do in any CityWorld city.

## Options

- **Steady lights** (client, in the mod's config screen; on 1.20.1 in `config/cityworld_cyberpunk-client.toml`): no flickering tubes, blinking lamps or glitching screens,
  and billboards hold one frame. Turn it on if flashing lights bother you.
- **Statue players** (server): whose skins the holographic statues wear. Default: Sablednah and echurchill.
- **Your own adverts:** put GIF, PNG or JPG files in `config/cityworld_cyberpunk/billboards/` and press F3+T (or
  restart). A screen shows a picture close to its own shape.
- **Video:** with WATERMeDIA installed, list clips in `config/cityworld_cyberpunk/billboards/videos.txt`, one per
  line: a URL or a file name. Add a shape such as `16:9` or `1:1` to the end of a line, and a screen plays only clips
  close to its own shape.

## For modders and pack makers

Everything this mod puts in the city is data, under `src/main/resources/data/cityworld_cyberpunk/cityworld/`: a world
look, palettes by district, spawn files for the wall kit and street dressing, building kinds, shop kinds, wraps,
airborne craft, vehicles and look swaps. Each format is documented on CityWorld's wiki, and
[Make a city of your own](https://github.com/Sablednah/CityWorld-ReForged/wiki/Make-a-City-of-Your-Own) walks through
this mod's files one by one:
[Building Palettes](https://github.com/Sablednah/CityWorld-ReForged/wiki/Building-Palettes),
[Building Kinds](https://github.com/Sablednah/CityWorld-ReForged/wiki/Building-Kinds),
[Custom Schematics](https://github.com/Sablednah/CityWorld-ReForged/wiki/Custom-Schematics) and
[Configuring CityWorld](https://github.com/Sablednah/CityWorld-ReForged/wiki/Configuring-CityWorld).

Most of that data is written by scripts in [`scripts/`](scripts) from tables. To change something, edit the table and
run the script; don't edit the generated files. `scripts/gen_blocks.py` makes the blocks, models and textures, and
`scripts/gen_data.py` makes the palettes, spawns and settings. `scripts/catalogue.py` lists every item with its recipe
and creative-tab order, and stops the build if an item is missing from that list.

## Building

```bash
export JAVA_HOME=/path/to/jdk21     # JDK 21 for main and mc1.21.1, 25 for mc26.x, 17 for mc1.20.1
./gradlew build                     # -> build/libs/cityworld_cyberpunk-<version>+mc<version>.jar
./gradlew runClient                 # a dev client; put a CityWorld jar in run/mods
```

`devtools/` holds the test tools used while building the mod (a screenshot rig and measuring scripts). None of them
go into the jar.

## Licence and credits

GPL-3.0-only, like CityWorld. The art in [`art/`](art) (textures, signs, adverts, paintings, clips, car models and
logos) was made for this mod and is released under the same licence.

- One fan in four wears the side of the recycler from Threadwork (Sablednah, MIT).
- One advert is written in Aurebesh, drawn from the Aurebesh Pixel font, which is licensed for commercial use. The
  font file is not included.
- The mod was inspired by 1000 Cyberpunk City Signs, Neon Signs Unlimited and Neon Alley. It copies nothing from them
  and does not depend on them.
