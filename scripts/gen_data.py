#!/usr/bin/env python3
"""Generate the datapack CityWorld reads: the palette set by district, the settings entry and the world type.
Run from the repo root:  python3 scripts/gen_data.py

Everything here is a PUBLIC CityWorld hook (see its wiki, "Building Palettes" and "Configuring CityWorld"):
  - a world type is a world preset whose overworld is CityWorld's generator with a settings entry of our own;
  - that entry names its look (world.look, CityWorld 7.4), so our palettes and spawn files apply to this world
    type only and a Modern world on the same install is untouched;
  - a palette is a block tag per building part, optionally per district:
      data/cityworld/tags/block/palette/look/<look>/<part>.json
      data/cityworld/tags/block/palette/look/<look>/district/<district>/<part>.json
  - street dressing is spawn files (data/<ns>/cityworld/spawn/<name>.json): a block or entity, the districts,
    where ("at": facade, alley, sidewalk, roof ...), odds and counts; "styles": [<look>] keeps them to us.
No base stones in a palette (stone, andesite, diorite, tuff, deepslate): vanilla's ore pass replaces them.
"""
import json
import os

import dialect
import furniture
import roadside

MODID = "cityworld_cyberpunk"
SET = "cyberpunk"
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
DATA = os.path.join(ROOT, "src/main/resources/data")
ASSETS = os.path.join(ROOT, "src/main/resources/assets", MODID)


def m(*ids):
    return [f"{MODID}:{i}" for i in ids]


def v(*ids):
    return [f"minecraft:{i}" for i in ids]


# The look, by district. A part left out falls back to the set's general palette, then to CityWorld's own.
GENERAL = {
    "building/wall": m("dark_concrete", "grimy_concrete", "gunmetal_plating", "dark_metal_panel")
                     + v("deepslate_bricks", "polished_blackstone_bricks", "gray_concrete"),
    "building/foundation": m("dark_concrete") + v("polished_blackstone", "deepslate_tiles"),
    "building/floor": m("dark_concrete", "grimy_tiles") + v("polished_deepslate"),
    "building/roof": m("dark_metal_panel", "ribbed_steel", "dark_concrete"),
    "building/column": m("gunmetal_plating", "ribbed_steel", "dark_metal_panel"),
    "building/window": m("smoked_glass", "amber_glass") + v("gray_stained_glass", "tinted_glass"),
    # the course at every floor line: one pick per building, so some are lit and most are not
    "building/trim": m("ribbed_steel", "gunmetal_plating", "dark_metal_panel", "amber_neon"),
    # corner posts and roof aerials: steel, not CityWorld's spruce fence
    "building/post": m("steel_post", "rusty_post"),
    "government/wall": m("dark_concrete", "gunmetal_plating", "grimy_tiles"),
    "government/foundation": m("dark_concrete") + v("polished_blackstone"),
    "government/floor": m("grimy_tiles", "dark_concrete"),
    "government/roof": m("dark_metal_panel", "ribbed_steel"),
    "government/column": m("gunmetal_plating", "carbon_panel"),
    "house/wall": m("stained_concrete", "grimy_concrete", "patched_sheet_metal", "rusted_ribbed_steel")
                  + v("mud_bricks", "brown_terracotta"),
    "house/floor": m("grimy_tiles", "stained_concrete"),
    "house/ceiling": m("stained_concrete", "patched_sheet_metal"),
    "house/roof": m("rusted_ribbed_steel", "ribbed_steel", "patched_sheet_metal"),
    "house/window": m("amber_glass", "smoked_glass") + v("brown_stained_glass"),
    # a hydroponics house: steel frames, clear glass, grow lamps in purple and pink
    # ...and no soil in it: every bed is the mod's wet roots, a tray of water crops grow on (CityWorld 7.4 farm/soil)
    "farm/soil": m("wet_roots"),
    "farm/greenhouse_frame": m("gunmetal_plating", "ribbed_steel"),
    "farm/greenhouse_glass": v("glass"),
    "farm/greenhouse_light": m("purple_neon", "pink_neon"),
    # doors a player can walk through (owner, 2026-11-28): the mod's glass door, a pair toward each road
    "farm/greenhouse_door": m("glass_door"),
    # the hay barns (cities.lots.barns): sheds of ribbed steel, sheet walls, a rusted roof
    "farm/barn_frame": m("ribbed_steel", "gunmetal_plating"),
    "farm/barn_wall": m("patched_sheet_metal", "rusted_ribbed_steel"),
    "farm/barn_roof": m("rusted_panel", "rusted_ribbed_steel"),
    # the zen gardens: raked sand all over (CityWorld turns it the way the rake ran), stones laid on it
    "park/zen_ground": m("raked_sand"),
    "park/zen_rake": m("raked_sand"),
    "park/zen_step": m("stepping_stone"),
    "shack/wall": m("patched_sheet_metal", "rusted_panel", "rusted_ribbed_steel"),
    "shack/floor": m("stained_concrete"),
    "shack/roof": m("rusted_ribbed_steel"),
    "shed/wall": m("rusted_ribbed_steel", "patched_sheet_metal"),
    "shed/roof": m("rusted_ribbed_steel", "ribbed_steel"),
    "factory/wall": m("rusted_panel", "ribbed_steel", "grimy_concrete", "rusted_ribbed_steel"),
    "factory/office": m("grimy_concrete", "dark_concrete", "grimy_tiles"),
    "factory/support": m("gunmetal_plating", "ribbed_steel"),
    "factory/smokestack": m("dark_concrete", "rusted_panel", "gunmetal_plating"),
}

DISTRICTS = {
    # the corporate core: dark, clean, glass; some towers carry a lit corner column
    "highrise": {
        # sleek (owner, 2026-11-26: "more sleek building designs for the wealthy apartments and offices, so the
        # zoning is a bit clearer"): white composite, chrome and obsidian panels, mirror glass, thin white and
        # cyan light, and none of the sprawl's boxes, ducts and cables on the walls (see the spawn files)
        "building/wall": m("white_composite_panel", "chrome_plating", "obsidian_panel", "carbon_panel",
                           "polished_white_marble", "polished_black_marble"),
        "building/window": m("mirror_glass", "corporate_glass"),
        "building/column": m("chrome_plating", "obsidian_panel", "white_composite_panel", "white_neon", "cyan_neon"),
        "building/roof": m("chrome_plating", "obsidian_panel", "carbon_panel"),
        "building/floor": m("polished_white_marble", "polished_black_marble") + v("polished_blackstone"),
        "building/trim": m("white_neon", "cyan_neon", "blue_neon", "chrome_plating", "white_composite_panel",
                           "obsidian_panel"),
        "building/foundation": m("obsidian_panel", "polished_black_marble"),
        "building/post": m("steel_post"),
    },
    # the working city: concrete and plating, more colour in the lights
    "midrise": {
        "building/wall": m("dark_concrete", "grimy_concrete", "gunmetal_plating", "dark_metal_panel")
                         + v("deepslate_bricks", "gray_concrete", "cyan_terracotta"),
        "building/window": m("smoked_glass", "amber_glass") + v("gray_stained_glass"),
        # (a failing tube among the lit corner columns: it stutters two or three times and holds)
        "building/column": m("ribbed_steel", "gunmetal_plating", "dark_metal_panel", "pink_neon", "green_neon",
                             "failing_pink_neon", "failing_green_neon"),
        # (a failing tube among them: the bands of one building in nine stutter and hold. Owner, 2026-11-26: the
        # flicker was "very rare" with it on the corner columns alone)
        "building/trim": m("pink_neon", "green_neon", "amber_neon", "failing_pink_neon", "gunmetal_plating",
                           "ribbed_steel", "dark_metal_panel", "grimy_tiles", "vent_grille"),
    },
    # the sprawl: run down, patched, rusted
    "lowrise": {
        "building/wall": m("grimy_concrete", "stained_concrete", "patched_sheet_metal", "rusted_panel",
                           "rusted_ribbed_steel") + v("mud_bricks", "brown_terracotta", "gray_terracotta"),
        "building/window": m("amber_glass", "smoked_glass") + v("brown_stained_glass", "gray_stained_glass"),
        "building/column": m("rusted_ribbed_steel", "ribbed_steel", "patched_sheet_metal", "amber_neon",
                             "failing_amber_neon"),
        "building/trim": m("rusted_ribbed_steel", "patched_sheet_metal", "rusted_panel", "ribbed_steel",
                           "red_neon", "amber_neon", "failing_amber_neon"),
        "building/roof": m("rusted_ribbed_steel", "patched_sheet_metal", "ribbed_steel"),
        "building/floor": m("stained_concrete", "grimy_tiles"),
    },
    "neighborhood": {
        "building/wall": m("stained_concrete", "grimy_concrete", "patched_sheet_metal", "rusted_ribbed_steel")
                         + v("mud_bricks", "brown_terracotta"),
        "building/window": m("amber_glass", "smoked_glass") + v("brown_stained_glass"),
        "building/roof": m("rusted_ribbed_steel", "patched_sheet_metal"),
    },
    "industrial": {
        "building/wall": m("rusted_panel", "ribbed_steel", "grimy_concrete", "rusted_ribbed_steel",
                           "gunmetal_plating"),
        "building/window": m("smoked_glass") + v("gray_stained_glass"),
        "building/column": m("gunmetal_plating", "ribbed_steel", "rusted_ribbed_steel"),
        "building/roof": m("rusted_ribbed_steel", "ribbed_steel"),
        # no light on the works: plain bands only (owner, first look: "pull the neon out of the industrial builds")
        "building/trim": m("rusted_ribbed_steel", "ribbed_steel", "gunmetal_plating", "vent_grille"),
    },
    # the shopping district: dark glass and plating, every band and column lit
    "shopping": {
        "building/wall": m("carbon_panel", "dark_metal_panel", "gunmetal_plating", "dark_concrete")
                         + v("polished_blackstone", "black_concrete"),
        "building/window": m("corporate_glass", "smoked_glass", "amber_glass"),
        "building/column": m("pink_neon", "cyan_neon", "purple_neon", "amber_neon", "white_neon", "blue_neon",
                             "green_neon", "failing_pink_neon", "failing_cyan_neon"),
        "building/trim": m("pink_neon", "cyan_neon", "purple_neon", "amber_neon", "green_neon", "blue_neon",
                           "white_neon", "red_neon", "failing_purple_neon", "failing_white_neon"),
        "building/roof": m("dark_metal_panel", "carbon_panel"),
        "building/floor": m("dark_concrete", "grimy_tiles") + v("polished_blackstone"),
        "building/post": m("steel_post"),
    },
    "municipal": {
        # the civic buildings: the city's metals and concretes, and now and then marble (owner, 2026-11-25)
        "building/wall": m("dark_concrete", "gunmetal_plating", "grimy_tiles", "white_marble", "polished_white_marble",
                           "black_marble") + v("polished_blackstone_bricks"),
        "building/window": m("smoked_glass", "corporate_glass"),
        "building/column": m("gunmetal_plating", "carbon_panel", "polished_black_marble", "green_marble", "blue_neon",
                             "white_neon"),
        "building/trim": m("polished_white_marble", "polished_black_marble", "gunmetal_plating"),
    },
}

# The look's own copy of CityWorld's other pools (CityWorld 7.4: #cityworld:look/<look>/<pool path>). Metal where
# CityWorld's defaults are wood: "wood should be rare" (owner, first look).
POOLS = {
    # the road kit: CityWorld finds asphalt_half_broken_line, asphalt_crosswalk, asphalt_manhole and the namespace's
    # sidewalk_step (the kerb) from this one block by name
    "fittings/road": m("asphalt"),
    # what the City Kit has and this look re-skins (scripts/roadside.py): a cash machine, a lobby's letter boxes
    "fittings/atm": m("neon_atm"),
    "furniture/mailbox": m("parcel_lockers"),
    # the track CityWorld lays (8.0's railways and the subway read these; scripts/rail_kit.py makes the blocks):
    # maglev guideway on every line above ground, and in the subway a monorail beam (the subway's own pools,
    # CityWorld 8.2: read before the plain ones, by the subway only).
    "fittings/rail": m("maglev_rail"),
    "fittings/rail_booster": m("maglev_booster"),
    "fittings/subway_rail": m("monorail"),
    "fittings/subway_rail_booster": m("monorail_booster"),
    # what CityWorld lays under the rail where a train stops (CityWorld 8.2's fittings/rail_stop_marker and
    # rail_terminus_marker: with a block in the first, it marks every stop, at stations and in subway halls). The
    # look's copy, so in this look's worlds it is ours whatever else is installed (CityWorld: City Kit puts its own
    # in the plain pools), and our trains and the City Kit's both stop over either mod's (scripts/trains.py's STOPS).
    "fittings/rail_stop_marker": m("station_marker"),
    "fittings/rail_terminus_marker": m("terminus_marker"),
    # the viaduct a line runs on through the city (CityWorld 8.0's rail/* pools, the look's copy of each): dark
    # brick in place of red (the game's own: CityWorld finds a viaduct brick's stairs, wall and slab by its name,
    # and ours have none), plate girders of our metal, a footway of the street's own slabs laid whole, shutters of
    # sheet metal, and mesh and sheet along the line in industry
    "rail/viaduct_brick": v("deepslate_bricks", "polished_blackstone_bricks"),
    # a guideway lies on a slab of concrete, not on ballast (CityWorld 8.2's rail/bed: under the subway's beam too)
    "rail/bed": m("dark_concrete"),
    "rail/viaduct_girder": m("dark_metal_panel", "gunmetal_plating"),
    "rail/arch_footway": m("paving_slabs", "grimy_tiles"),
    "rail/arch_shutter": m("patched_sheet_metal", "rusted_panel", "dark_metal_panel"),
    "rail/industrial_fence": m("chainlink_fence", "sheet_fence", "corrugated_fence", "worn_sheet_fence"),
    # (no rail/industrial_panel: our graffiti is a flat tag on a wall's face, and a fence has no wall behind it)
    # a park's seats: metal benches, which turn corners as the stairs they stand in for do (CityWorld 7.4)
    "fittings/park_bench": m("metal_bench"),
    "light/street_lamp": m("street_light"),
    # every sign CityWorld writes (street names, plaques, station boards, shop boards) as a neon sign (CityWorld 7.4)
    "fittings/sign": m("neon_sign"),
    "fittings/hanging_sign": m("neon_hanging_sign"),
    "fittings/railing": m("sheet_fence", "chainlink_fence"),
    "fittings/fence": m("sheet_fence", "chainlink_fence", "corrugated_fence", "worn_sheet_fence",
                        "worn_chainlink_fence"),
    "fittings/farm_fence": m("worn_chainlink_fence", "rusty_chainlink_fence", "rusty_corrugated_fence"),
    # a zoo's pens (CityWorld 7.4's fittings/zoo_fence): chain link, which joins and is seen through. The look's
    # swap below turns every wooden fence into a free-standing post, and a pen of posts let the animals out
    # (owner, 2026-11-29); the pen's gate is the fence's own (<fence>_gate)
    "fittings/zoo_fence": m("chainlink_fence", "worn_chainlink_fence"),
    # an airship's dress (CityWorld 7.4): a screen down each flank, a strip of neon either side of its belly
    "fittings/airship_screen": m("billboard"),
    "light/airship": m("cyan_neon", "pink_neon", "white_neon", "amber_neon"),
    # the gate in a paddock, a pen or a yard: a metal fence's own gate
    "fittings/gate": m("chainlink_fence_gate", "worn_chainlink_fence_gate", "rusty_chainlink_fence_gate",
                       "rusty_corrugated_fence_gate", "worn_sheet_fence_gate"),
    "fittings/site_fence": m("rusty_chainlink_fence", "worn_chainlink_fence", "rusty_corrugated_fence",
                             "worn_corrugated_fence", "rusty_sheet_fence"),
    # cranes (CityWorld 7.4): what hangs from one (a pick for each crane), the cable it hangs by, and the slow
    # red lamp on a construction crane's head and a roof mast's tip (owner, 2026-11-25)
    "fittings/crane_hook": m("crane_hook", "crane_magnet", "crane_grab"),
    "fittings/crane_line": m("crane_cable"),
    "light/warning": m("warning_light"),
    # fluorescent strips (CityWorld 8.2's light/strip and light/strip_broken; empty as it ships): along a subway's
    # walls in place of end rods, and on the ceilings of offices, shops and works
    # a car park's cars of blocks: whole in a living city, wrecks in a ruin (CityWorld lays them; scripts/hover_shells.py). No
    # spawn file stands a wreck elsewhere: PLAN.md 6y says what was tried
    "fittings/block_car": m("parked_hover_car"),
    "fittings/block_car_wreck": m("wrecked_hover_car"),
    # what a works' vats, tanks and silos hold (scripts/chemicals.py): the glowing ones alone
    "build/chemicals": m(*(f"chemical_{c}" for c in ("green", "yellow", "orange", "red", "pink", "purple", "blue", "cyan"))),
    "build/chemical_fluids": m(*(f"chemical_{c}" for c in ("green", "yellow", "orange", "red", "pink", "purple", "blue", "cyan"))),
    "light/strip": m("strip_light"),
    "light/strip_broken": m("flickering_strip_light"),
}

# Block swaps for this look only (CityWorld 7.4, registry cityworld:look_swap): the catch-all. CityWorld stands a
# wooden fence post in a great many places it names itself (a sign's post, an aerial, a pit prop); here each one
# is steel, three times in four, or rusty.
WOODS = ["oak", "spruce", "birch", "jungle", "acacia", "dark_oak", "mangrove", "cherry", "bamboo", "crimson", "warped"]
SWAPS = {
    "look": SET,
    "swaps": dict({f"minecraft:{wood}_fence": [{"block": f"{MODID}:steel_post", "weight": 3},
                                                {"block": f"{MODID}:rusty_post", "weight": 1}] for wood in WOODS},
                  # every ladder CityWorld draws (mine shafts, towers, roofs, the vault) is metal
                  **{"minecraft:ladder": [{"block": f"{MODID}:metal_ladder", "weight": 3},
                                          {"block": f"{MODID}:rusty_metal_ladder", "weight": 1}]},
                  # ...and a wooden gate is a chain-link one
                  **{f"minecraft:{wood}_fence_gate": f"{MODID}:chainlink_fence_gate" for wood in WOODS}),
    # A fence in a run is no post (CityWorld 7.4's "joined"): a railing, a pen, a schematic's fenced yard is chain
    # link, which joins. The posts above stand alone. (Owner, 2026-11-30, of a schematic park: "getting posts
    # breaking its railing like zoo had".)
    "joined": {f"minecraft:{wood}_fence": f"{MODID}:chainlink_fence" for wood in WOODS},
}

# The street: one pick per world. The roadway is the mod's asphalt, through CityWorld's road kit (the look's
# fittings/road pool below), so its markings, manholes and kerb come with it; a street/surface palette here would
# set the kit aside. The pavement is paving slabs, and a pedestrian market street is laid in red setts.
STREET = {
    # slabs, as CityWorld's own pavement is: half a block over the road, so the step up is a half step
    "street/sidewalk": m("paving_slab"),
    "street/pedestrian": m("market_paving_slab"),
    # a bridge is road, not planks (CityWorld 7.4's street/bridge: a slab, for the ramps' half steps)
    "street/bridge": m("asphalt_slab"),
    # and its rails are mesh, not a spruce fence (CityWorld 7.4's street/bridge_rail). Its pavements are the
    # sidewalk's slabs, and CityWorld finds asphalt_slab_kerb and asphalt_slab_half_broken_line from the deck by name.
    "street/bridge_rail": m("chainlink_fence"),
    # the quay's derrick, in girders (CityWorld 7.4 palette parts)
    "quay/crane_mast": m("steel_truss", "rusty_truss"),
    "quay/crane_arm": m("steel_truss"),
}

# The world: city to the water's edge, mostly sprawl.
SETTINGS = {
    "features": {"includeSchematics": True, "includeAirborneStructures": True},
    # No mountains: every piece of land is flat enough to build on, so the city runs unbroken to the water. The
    # seas, lakes and rivers stay (docks, bridges, somewhere for the eye to rest).
    "terrain": {"windingCaves": True, "largeCaverns": True, "includeMountains": False},
    "world": {
        "maxBuildingFloors": 60,
        "wildDecoration": "VANILLA",
        "look": SET,
    },
    "overgrowth": {"enabled": False, "intensity": 2.0, "capVines": False},
    "shops": {"enabled": True},
    "cities": {
        "rivers": True,
        # one street in seven a boulevard (CityWorld 7.4): most of them of holographic trees (WRAPS)
        "boulevards": 0.15,
        # CityWorld's own rule reads flat land as downtown, and with no mountains nearly all of it is flat, so
        # "highrise" is re-dealt: mostly sprawl, the odd corporate core. Farm and outland become industry and
        # run-down lowrise; houses at the edge stay (the failed suburb). cities.districtMix, CityWorld 7.4.
        # ...and now and then a shopping district (CityWorld 7.4's "shopping": three buildings in four are stores),
        # which this look dresses as a square of screens
        # (owner, 2026-11-27: "more tall building - but not more rich - so if we can raise midrise, and lower
        # Neighborhood. bit less construction in favour of bit more industrial - and less park - and farms back BUT
        # with an overhaul": farm land is hydroponics now, fields under glass among the works that process them;
        # CityWorld's own neighborhood, construction and park districts are thinned the same way)
        "districtMix": {
            # (flat land hardly ever deals a farm of its own, so it is given a share here: farm came to 1% without)
            # (owner, 2026-11-28, of a view of glasshouses to the horizon: "i think we may have overdone farm!! drop it
            # down to 1.5 and split the rest between industrial, lowrise and highrise. Also too many parks - drop
            # that to 2% and move its allocation to the midrise": farm was 5.6% of districts and park 5.7%)
            "highrise": {"highrise": 11, "midrise": 18, "lowrise": 13, "industrial": 7, "municipal": 2,
                         "neighborhood": 2, "shopping": 6, "farm": 1},
            "farm": {"farm": 1, "industrial": 3, "lowrise": 3, "highrise": 2},
            "outland": {"lowrise": 2, "industrial": 1},
            "neighborhood": {"neighborhood": 1, "midrise": 1},
            "construction": {"construction": 1, "industrial": 1},
            "park": {"park": 2, "midrise": 5},
        },
        # hydroponics: every crop field under glass (frames, grow lamps: the farm/greenhouse_* palettes); and one
        # park chunk in three a zen garden ("can we have some 'zen garden' style parks"). CityWorld 7.4.
        # half the glasshouses of low crops are vertical farms: racks three to five beds high
        # ...and half the roundabouts hold a market in their middle, no statue (owner, 2026-11-27: "a market in a
        # roundabout's middle"): stalls round the island's edge, facing in (cities.lots.marketRoundabouts)
        "lots": {"greenhouses": 1.0, "zenGardens": 0.33, "verticalFarms": 0.5, "marketRoundabouts": 0.25,
                 # racks up to nine beds high (owner, 2026-11-28: "can they go even taller"), and the hay in barns
                 "verticalFarmTiers": 9, "barns": 1.0,
                 # a rare airship along a street between the towers (owner, 2026-11-30: "rare airships over city
                 # too please"): one district in twenty-five
                 "streetAirships": 0.04,
                 # no field left fallow: an empty glasshouse (owner, 2026-11-30: "skip fallow for cyberpunk")
                 "fallowFields": False,
                 # overhead lines (with a mod's poles: Yuushya's) in midrise too: CityWorld keeps them out of the
                 # districts that bury their cables, and midrise is a third of this city, so lines looked sporadic
                 # (owner, 2026-12-07: "saw 1 powerline on its own"; measured 17% of straight streets with one)
                 "utilityPoleDistricts": ["neighborhood", "farm", "lowrise", "industrial", "construction", "outland",
                                          "midrise"]},
        # in clumps two districts (320 blocks) a side, so a quarter of towers reads as one
        "districtGrain": 2,
        # neglected, not ruined: in the worst of the sprawl the odd building has fallen in (cities.districtRuin)
        "districtRuin": {"lowrise": 0.06, "industrial": 0.05, "neighborhood": 0.04, "construction": 0.08},
        # a street in five is a pedestrian market: paved over, stalls along both kerbs (cities.marketStreets); the
        # market files' odds are no more than this, so their stalls stand only there
        "marketStreets": 0.2,
        # Water, but less open sea (owner, 2026-11-26: "I like the bridges, so we want water, but less open sea
        # areas"): cities.oceans.seas raises the sea bed, so the shallows become city and the deeper water stays
        # as channels and basins to bridge. Measured over 8 km on the test seed (survey:seas): the ordinary seas
        # go from about 15% of the land to 5%. The deep oceans are made rarer too (about 2% from 6%).
        "oceans": {"seas": 0.8, "rarity": 0.62},
    },
    # hover cars are light (one small mob each), so more of them are parked than CityWorld's cautious default of
    # one a car-park chunk and one a district's kerbs, which was set for Immersive Vehicles' heavy ones. (With
    # one of the big vehicle mods installed as well, these numbers park its vehicles too.) At the kerbs: every
    # district tries for ten (owner, 2026-12-07: "raise the cyberpunk kerb cars, too rare"; three at 0.6 left 21
    # in 32 districts of his save, and villagers drive some of them off).
    # a crowded city: someone tried for on every road chunk (CityWorld's "People on streets: Many"; one chunk in
    # four as shipped). The streets want people, and so does the traffic: a hover car calls a villager who is
    # near (owner, 2026-12-01: "more villagers ... would help as well ... yes also set the defaults as you said")
    "spawns": {"residents": {"streets": 1.0}},
    # railways between the districts (CityWorld 8.0, on its own land: roads.kinds.railways; off unless asked for)
    "roads": {"skybridges": True, "vehicles": {"enabled": True, "carParkVehicles": 3, "oddsOfParkedVehicle": 0.6,
                                               "streetVehicles": 10, "oddsOfStreetVehicle": 1.0},
              # ...with a maglev train waiting at about half the platforms of a station the line runs on through
              # (CityWorld 8.2's throughTrains; as shipped a train stands only where a track ends, and in a city
              # that covers the map a line seldom ends)
              "kinds": {"railways": {"enabled": True, "throughTrains": 0.5}}},
    # a ruin smoulders in a spot or two rather than burning from end to end (decay.oddsOfDecayFire; CityWorld's
    # default is about one rubble pile in four)
    "decay": {"oddsOfDecayFire": 0.03},
}

# Street dressing, through CityWorld's spawn registry. Stand-ins until the mod has sign, clutter and stall blocks
# of its own: a lit cube for a sign, a barrel for a bin. Each is one file; "styles" keeps it to this world type.
def spawn(block, at, districts, odds, count, count_max=0, row=1, stack=1, lift=0, run=None, lots=None, fan=1,
          spread=0, per=0, whole=False, windows=False):
    out = {"block": block, "styles": [SET], "districts": districts, "at": at, "odds": odds, "count": count,
           "count_max": count_max}
    if lots:
        out["lots"] = lots
    if row > 1:
        out["row"] = row  # side by side along the wall (CityWorld 7.4); a dumpster pairs like a chest
    if stack > 1:
        out["stack"] = stack  # the row again, upward (CityWorld 7.4)
    if lift:
        out["lift"] = lift  # that many blocks above its spot (CityWorld 7.4)
    if run:
        out["run"] = run  # "across": the row runs away from the wall to the next thing (CityWorld 7.4)
    if fan > 1:
        out["fan"] = fan  # a span's wires from the one bracket (CityWorld 7.4)
    if spread:
        out["spread"] = spread  # how far off square a span's far end may stand (CityWorld 7.4)
    if per:
        out["per"] = per  # the odds and count are for each "per" blocks up the wall (CityWorld 7.4)
    if whole:
        out["whole"] = True  # the whole row and stack or none of it (CityWorld 7.4)
    if windows:
        out["windows"] = True  # glass counts as wall behind it: a screen over a tower's windows (CityWorld 7.4)
    return out


# What kind of thing a spawn file stands, by a name any pack may use (CityWorld 8.2's "group"). In a world of this
# look these files name the look under "styles", so another pack's files of the same group (CityWorld: City Kit's
# plainer cables and air conditioners, written for every city) stand aside here and nothing is hung twice. The
# first word found in the block's or the structure's name decides; what only this mod has (screens, signs,
# holograms, the sky) has no group. THE KIT'S GENERATOR HOLDS THE SAME TABLE: change both.
GROUPS = [
    ("wall_vending_machine", "vending"), ("vending_machine", "vending"),
    ("air_conditioner", "air_conditioner"), ("ac_riser", "air_conditioner"), ("ac_run", "air_conditioner"),
    ("ac_pair", "air_conditioner"),
    ("wall_duct", "duct"), ("vent_plate", "vent"), ("vent_box", "vent"), ("vent_riser", "vent"),
    ("exhaust_fan", "vent"), ("fan_run", "vent"),
    ("junction_box", "junction_box"), ("cable_bracket", "cable"), ("power_cable", "cable"),
    ("rusty_truss", "girder"), ("steel_truss", "girder"), ("steel_post", "girder"), ("rusty_post", "girder"),
    ("wall_pipe", "pipe"), ("fire_escape", "fire_escape"), ("metal_ladder", "fire_escape"),
    ("satellite_dish", "aerial"), ("yagi_aerial", "aerial"), ("whip_aerial", "aerial"), ("lightning_rod", "aerial"),
    ("warning_light", "warning_light"),
    ("dumpster", "rubbish"), ("garbage_can", "rubbish"), ("rubbish_bags", "rubbish"), ("cardboard_boxes", "rubbish"),
    ("flattened_cardboard", "rubbish"), ("crate_stack", "rubbish"), ("barrel", "rubbish"),
    ("festoon_bracket", "festoon"), ("banner_bracket", "banner"), ("graffiti", "graffiti"),
    ("market_stall", "market"), ("kiosk", "market"), ("smoker", "market"), ("stall", "market"),
]


def group_of(data):
    what = data.get("block") or data.get("structure") or ""
    for word, group in GROUPS:
        if word in what:
            return "dressing/" + group
    return None


def wall_piece(name, at, odds, districts=None, per=0):
    """A box joined to its duct, as one structure piece (scripts/wall_kit.py writes them)."""
    out = {"structure": f"{MODID}:wall/{name}", "styles": [SET], "districts": districts or SPRAWL, "at": at,
           "odds": odds, "count": 1, "count_max": 2}
    if per:
        out["per"] = per
    return out


def standing(name, at, districts, odds, count, count_max=0):
    """A structure template stood on the ground at a spot (CityWorld 7.4): a stall with a corner, a kiosk, a truck."""
    return {"structure": f"{MODID}:{name}", "styles": [SET], "districts": districts, "at": at, "odds": odds,
            "count": count, "count_max": count_max}


def bin_with(kind):
    """A bin that holds rubbish: its loot table in the block's data (CityWorld leaves a tabled container alone)."""
    return f'{MODID}:{kind}{{LootTable:"{MODID}:chests/{kind}"}}'


def fire_escape(at, odds, lots=None, narrow=False):
    """A fire escape up a wall: CityWorld 7.4's spawn "structure", a piece every four blocks while the wall lasts.
    The narrow one (a ladder and landings, one block deep) is for where the stairs have no room."""
    k = "narrow_" if narrow else ""
    out = {"structure": f"{MODID}:fire_escape/{k}middle", "structure_bottom": f"{MODID}:fire_escape/{k}bottom",
           "structure_top": f"{MODID}:fire_escape/{k}top", "every": 4, "stack": 16, "styles": [SET],
           "districts": ["midrise", "lowrise", "neighborhood", "industrial"], "at": at, "odds": odds, "count": 1,
           "count_max": 3}
    if lots:
        out["lots"] = lots
    return out


def junk(entries, rolls):
    """A rubbish loot table: (item, weight, min, max)."""
    return {"type": "minecraft:chest", "pools": [{
        "rolls": {"type": "minecraft:uniform", "min": rolls[0], "max": rolls[1]},
        "entries": [dict({"type": "minecraft:item", "name": item if ":" in item else f"minecraft:{item}", "weight": w},
                         **({"functions": [{"function": "minecraft:set_count",
                                            "count": {"type": "minecraft:uniform", "min": lo, "max": hi}}]}
                            if hi > 1 else {}))
                    for item, w, lo, hi in entries]}]}


RUBBISH = [("rotten_flesh", 20, 1, 3), ("paper", 16, 1, 5), ("glass_bottle", 12, 1, 3), ("bone", 8, 1, 2),
           ("string", 8, 1, 3), ("stick", 8, 1, 4), ("bowl", 6, 1, 2), ("poisonous_potato", 5, 1, 2),
           ("spider_eye", 3, 1, 1), ("leather", 4, 1, 2), ("iron_nugget", 6, 1, 4), ("redstone", 3, 1, 3),
           ("book", 2, 1, 1), ("gold_nugget", 2, 1, 3), ("leather_boots", 1, 1, 1), ("clock", 1, 1, 1),
           ("compass", 1, 1, 1), ("emerald", 1, 1, 1)]
LOOT = {"dumpster": junk(RUBBISH, (3, 8)), "garbage_can": junk(RUBBISH, (1, 4))}

# Kinds of shop (CityWorld 7.4's cityworld:shop_kind): a trade under another name, with its own counter, wares and
# stock. Owner's brief: "shops include street docs and the like, cyberdeck retailers and so on". Each is still
# its trade to CityWorld's API and the Compass.
SHOP_KINDS = {
    "street_doc": dict(trade="apothecary", name="Street Doc", wares=[f"{MODID}:metal_locker"],
                       mat="minecraft:red_carpet", loot=f"{MODID}:chests/shop_street_doc"),
    "noodle_bar": dict(trade="butcher", name="Noodle Bar", share=0.7, loot=f"{MODID}:chests/shop_noodle_bar",
                       wares=[f"{MODID}:folding_table"]),
    "cyberdecks": dict(trade="toolsmith", name="Cyberdecks", counter=f"{MODID}:metal_desk",
                       wares=[f"{MODID}:server_rack"], mat="minecraft:cyan_carpet",
                       loot=f"{MODID}:chests/shop_cyberdecks"),
    "datashards": dict(trade="bookshop", name="Datashards", share=0.6, counter=f"{MODID}:metal_desk",
                       wares=[f"{MODID}:server_rack"]),
    "arms_dealer": dict(trade="weaponsmith", name="Arms Dealer", wares=[f"{MODID}:metal_locker"]),
    "body_armour": dict(trade="armourer", name="Body Armour", share=0.7, wares=[f"{MODID}:metal_locker"]),
    "synth_threads": dict(trade="draper", name="Synth Threads", share=0.7),
    "screens": dict(trade="cartographer", name="Screens & Sets", share=0.7, counter=f"{MODID}:metal_desk",
                    wares=[f"{MODID}:tv_stack"], loot=f"{MODID}:chests/shop_cyberdecks"),
}
LOOT.update({
    "shop_street_doc": junk([("glass_bottle", 14, 1, 4), ("golden_carrot", 8, 1, 3), ("glistering_melon_slice", 8, 1, 3),
                             ("honey_bottle", 8, 1, 2), ("spider_eye", 6, 1, 3), ("fermented_spider_eye", 4, 1, 2),
                             ("paper", 8, 1, 4), ("shears", 3, 1, 1), ("golden_apple", 2, 1, 1), ("ghast_tear", 1, 1, 1),
                             ("string", 6, 1, 4), ("iron_nugget", 6, 2, 6)], (4, 8)),
    "shop_noodle_bar": junk([("bowl", 14, 1, 4), ("mushroom_stew", 8, 1, 1), ("rabbit_stew", 5, 1, 1),
                             ("beetroot_soup", 6, 1, 1), ("dried_kelp", 12, 2, 6), ("bread", 8, 1, 3),
                             ("cooked_chicken", 6, 1, 3), ("cooked_cod", 6, 1, 3), ("egg", 8, 1, 6),
                             ("brown_mushroom", 6, 1, 4), ("wheat", 6, 2, 6)], (4, 8)),
    "shop_cyberdecks": junk([("redstone", 14, 2, 8), ("repeater", 8, 1, 3), ("comparator", 6, 1, 2),
                             ("copper_ingot", 10, 2, 6), ("quartz", 8, 1, 5), ("amethyst_shard", 5, 1, 3),
                             ("observer", 3, 1, 1), ("redstone_torch", 8, 1, 4), ("iron_nugget", 8, 2, 8),
                             (f"{MODID}:holographic_plate", 5, 1, 2), (f"{MODID}:cable_spool", 8, 1, 6),
                             (f"{MODID}:laptop", 2, 1, 1), ("daylight_detector", 2, 1, 1)], (4, 8)),
})

SPRAWL = ["midrise", "lowrise", "neighborhood", "industrial", "construction"]
MARKET = ["midrise", "lowrise", "neighborhood", "shopping"]
SHOPPING = ["shopping"]
TOP = 250  # a wall band's top: above any tower (CityWorld stops at the wall's own top)


def sign(colour):
    return f"{MODID}:{colour}_neon_sign[design=*]"  # any of its designs (CityWorld 7.4)


SPAWNS = {
    # signs: lit, and in rows. A storey is four blocks (three of wall, one of floor), so 4, 8, 12 ... above the
    # street are the floor lines: a sign there sits on the band between two rows of windows, like a shop's fascia,
    # and a street of them lines up without being evenly spaced (owner, first look: "a bit haphazard").
    "sign_pink": spawn(sign("pink"), "facade:4", ["midrise", "lowrise"], 0.6, 1, 4),
    "sign_cyan": spawn(sign("cyan"), "facade:4", ["midrise", "lowrise", "highrise"], 0.5, 1, 3),
    "sign_amber": spawn(sign("amber"), "facade:4", ["lowrise", "neighborhood", "industrial"], 0.5, 1, 3),
    "sign_green": spawn(sign("green"), "facade:8", ["midrise", "lowrise", "neighborhood"], 0.4, 1, 2),
    "sign_red": spawn(sign("red"), "facade:4", ["lowrise", "industrial"], 0.3, 1, 2),
    "sign_purple": spawn(sign("purple"), "facade:8", ["midrise", "highrise"], 0.45, 1, 3),
    "sign_blue": spawn(sign("blue"), "facade:12", ["highrise"], 0.4, 1, 3),
    "sign_white": spawn(sign("white"), "facade:16", ["highrise", "municipal"], 0.3, 1, 2),
    # billboards: panels laid as a rectangle are one screen (the mod's renderer), showing an animation picked for
    # its shape: wide boards over the shopfronts and up the towers, square ones, and tall blades
    # (whole or not at all: a screen four by two is never a strip of three, nor one panel alone)
    "billboard_small": spawn(f"{MODID}:billboard", "facade:5-9", ["midrise", "lowrise", "neighborhood"], 0.2, 1, 0,
                             row=2, whole=True),
    "billboard_wide": spawn(f"{MODID}:billboard", "facade:6-20", ["midrise", "lowrise", "highrise"], 0.35, 1, 0,
                            row=4, stack=2, whole=True),
    "billboard_square": spawn(f"{MODID}:billboard", "facade:6-24", ["midrise", "highrise", "municipal"], 0.25, 1, 0,
                              row=3, stack=3, whole=True),
    "billboard_blade": spawn(f"{MODID}:billboard", "facade:5-30", ["midrise", "lowrise", "highrise"], 0.3, 1, 0,
                             row=2, stack=3, whole=True),
    "billboard_big": spawn(f"{MODID}:billboard", f"facade:12-{TOP}", ["highrise", "midrise"], 0.3, 1, 0, row=6,
                           stack=3, per=40, whole=True),
    "billboard_tower": spawn(f"{MODID}:billboard", f"facade:24-{TOP}", ["highrise"], 0.2, 1, 0, row=8, stack=4,
                             per=60, whole=True),
    "billboard_roof": standing("billboard/roof_4x2", "roof", ["midrise", "lowrise", "industrial"], 0.2, 1),
    "billboard_roof_big": standing("billboard/roof_6x3", "roof:20", ["midrise", "highrise"], 0.2, 1),
    "billboard_roof_square": standing("billboard/roof_3x3", "roof", ["lowrise", "neighborhood"], 0.15, 1),
    # The shopping district as a square of screens (owner, 2026-11-26: "can we go full Times Square sometimes"):
    # billboards of every shape from above the shopfronts to the roof, a few for every dozen blocks of wall
    # ("per"), sign boards between them, lights strung across the street, kiosks on the pavement, boards on the
    # roofs. Every one whole or not at all.
    # (over the windows too, CityWorld 7.4's "windows": these towers are mostly glass)
    # (2026-11-27, owner: "it is a bit much - still needs to be a lot - maybe 75% of whats there now": every
    # "per" below is four thirds of what it was)
    "square_wide": spawn(f"{MODID}:billboard", f"facade:5-{TOP}", SHOPPING, 0.95, 2, 4, row=4, stack=2, per=12,
                         whole=True, windows=True),
    "square_big": spawn(f"{MODID}:billboard", f"facade:7-{TOP}", SHOPPING, 0.9, 1, 3, row=6, stack=3, per=16,
                        whole=True, windows=True),
    "square_huge": spawn(f"{MODID}:billboard", f"facade:9-{TOP}", SHOPPING, 0.7, 1, 0, row=8, stack=4, per=32,
                         whole=True, windows=True),
    "square_tall": spawn(f"{MODID}:billboard", f"facade:5-{TOP}", SHOPPING, 0.9, 2, 3, row=2, stack=4, per=16,
                         whole=True, windows=True),
    "square_square": spawn(f"{MODID}:billboard", f"facade:6-{TOP}", SHOPPING, 0.85, 1, 3, row=3, stack=3, per=16,
                           whole=True, windows=True),
    "square_strip": spawn(f"{MODID}:billboard", "facade:4-6", SHOPPING, 0.8, 1, 3, row=2, whole=True),
    **{f"square_board_{c}": spawn(sign(c), f"facade:4-{TOP}", SHOPPING, 0.7, 1, 2, row=3, stack=2, per=21)
       for c in ("pink", "cyan", "amber", "purple")},
    **{f"square_blade_{c}": spawn(sign(c), f"facade:5-{TOP}", SHOPPING, 0.6, 1, 2, stack=5, per=27)
       for c in ("red", "green", "blue", "white")},
    "square_festoon": spawn(f"{MODID}:festoon_bracket", "facade:7-14", SHOPPING, 0.8, 2, 5, run="span",
                            lots=["RoadLot"]),
    "square_roof_big": standing("billboard/roof_6x3", "roof", SHOPPING, 0.6, 1, 2),
    "square_roof": standing("billboard/roof_4x2", "roof", SHOPPING, 0.6, 1, 2),
    "square_kiosk_food": standing("kiosk/food_pair", "sidewalk", SHOPPING, 0.35, 1),
    "square_kiosk_news": standing("kiosk/news_bare", "sidewalk", SHOPPING, 0.3, 1),
    "square_kiosk_tech": standing("kiosk/parts_single", "sidewalk", SHOPPING, 0.25, 1),
    "square_vending": spawn(f"{MODID}:vending_machine", "sidewalk", SHOPPING, 0.5, 1, 3),
    # behind the shops (owner, 2026-11-26: "more dumpsters and other clutter in the alleyways ... commerce is
    # wasteful"): dumpsters in pairs, bins, bags, boxes and flattened cardboard down every alley and gap
    "square_alley_dumpsters": spawn(bin_with("dumpster"), "alley", SHOPPING, 0.9, 1, 3, row=2),
    "square_gap_dumpsters": spawn(bin_with("dumpster"), "gap:6", SHOPPING, 0.9, 1, 3, row=2),
    "square_alley_dumpster": spawn(bin_with("dumpster"), "alley", SHOPPING, 0.7, 1, 2),
    "square_alley_cans": spawn(bin_with("garbage_can"), "alley", SHOPPING, 0.8, 1, 2, row=3),
    "square_alley_bags": spawn(f"{MODID}:rubbish_bags[bags=*]", "alley", SHOPPING, 0.95, 2, 6),
    "square_gap_bags": spawn(f"{MODID}:rubbish_bags[bags=*]", "gap:6", SHOPPING, 0.9, 2, 5),
    "square_alley_boxes": spawn(f"{MODID}:cardboard_boxes[boxes=*,crumpled=*,rotation=*]", "alley", SHOPPING, 0.95, 2, 6),
    "square_gap_boxes": spawn(f"{MODID}:cardboard_boxes[boxes=*,crumpled=*,rotation=*]", "gap:6", SHOPPING, 0.9, 2, 6),
    "square_alley_flat": spawn(f"{MODID}:flattened_cardboard", "alley", SHOPPING, 0.8, 1, 4),
    "square_alley_crates": spawn(f"{MODID}:crate_stack", "alley", SHOPPING, 0.6, 1, 3),
    "square_alley_vending": spawn(f"{MODID}:vending_machine", "alley", SHOPPING, 0.3, 1),
    "square_ac": spawn(f"{MODID}:air_conditioner", f"facade:4-{TOP}", SHOPPING, 0.3, 1, 2, per=30),
    "square_cable": spawn(f"{MODID}:cable_bracket[size=*]", "facade:8-20", SHOPPING, 0.6, 1, 4, run="span",
                          lots=["RoadLot"]),
    # boards: several signs of one colour joined into one (CityWorld 7.4's row and stack), and blades, a column
    # of them down a corner as on a Hong Kong street
    "board_pink": spawn(sign("pink"), "facade:4", ["midrise", "lowrise"], 0.35, 1, 0, row=3, stack=2),
    "board_cyan": spawn(sign("cyan"), "facade:8", ["midrise", "highrise"], 0.3, 1, 0, row=4),
    "board_amber": spawn(sign("amber"), "facade:4", ["lowrise", "neighborhood", "industrial"], 0.3, 1, 0, row=2, stack=2),
    "board_blue": spawn(sign("blue"), "facade:12", ["highrise"], 0.3, 1, 0, row=3, stack=3),
    "blade_red": spawn(sign("red"), "facade:5", ["midrise", "lowrise"], 0.3, 1, 0, row=1, stack=4),
    "blade_purple": spawn(sign("purple"), "facade:9", ["midrise", "highrise"], 0.25, 1, 0, row=1, stack=5),
    # the retrofit: boxes and ducts bolted to the walls
    # (thinned: a wall of bare units read as "AC acne"; now fewer, many on their ducts, among other boxes)
    # All the way up (owner, 2026-11-25: "building side decor seems to stop part way up. It's ok for signs"): the
    # band runs to the top of any tower, and "per" makes the count one for each 24 blocks or so of it.
    "wall_ac": spawn(f"{MODID}:air_conditioner", f"facade:4-{TOP}", SPRAWL, 0.4, 1, 2, per=24),
    "wall_vent_box": spawn(f"{MODID}:vent_box", f"facade:2-{TOP}", SPRAWL, 0.4, 1, 2, per=24),
    "wall_fan": spawn(f"{MODID}:exhaust_fan", f"facade:2-{TOP}", SPRAWL, 0.3, 1, 2, per=30),
    "wall_junction_box": spawn(f"{MODID}:junction_box", "facade:2-4", SPRAWL, 0.35, 1, 2),
    # vent plates: one, or a grille of them three wide and two high, joined into one panel
    # the wealthy core is mostly clean, with now and then a unit or a grille on a tower (owner, 2026-11-26:
    # "occasional decor ... just rare and some clean buildings would be fine")
    # (the same day, after a look: "slightly up the vents/ducts on corp building, tho some should remain clean":
    # three times as many, and a short riser of duct now and then)
    "wall_ac_highrise": spawn(f"{MODID}:air_conditioner", f"facade:10-{TOP}", ["highrise"], 0.06, 1, 2, per=40),
    "wall_vent_plate_highrise": spawn(f"{MODID}:vent_plate", f"facade:6-{TOP}", ["highrise"], 0.045, 1, 2, per=40),
    "wall_duct_riser_highrise": spawn(f"{MODID}:wall_duct", f"facade:8-{TOP}", ["highrise"], 0.05, 1, 1, stack=4, per=40,
                                      whole=True),  # all four on solid wall or none: one block of duct is a stub
    "roof_dish_highrise": spawn(f"{MODID}:satellite_dish[facing=*]", "roof", ["highrise"], 0.08, 1),
    "roof_aerial_highrise": spawn("minecraft:lightning_rod", "roof", ["highrise"], 0.15, 1),
    "wall_vent_plate": spawn(f"{MODID}:vent_plate", f"facade:3-{TOP}", SPRAWL, 0.35, 1, 2, per=24),
    "wall_vent_grille": spawn(f"{MODID}:vent_plate", f"facade:4-{TOP}", SPRAWL, 0.25, 1, 2,
                              row=3, stack=2, per=30),
    # boxes on their ducts (structure pieces, CityWorld 7.4): the duct joins the box it serves
    **{f"wall_{name}": wall_piece(name, f"facade:{low}-{TOP}", odds, SPRAWL, per=30)
       for name, low, odds in (("ac_riser", 4, 0.35), ("ac_riser_tall", 4, 0.2), ("ac_run", 4, 0.25),
                               ("ac_pair", 4, 0.2), ("vent_riser", 2, 0.25), ("fan_run", 2, 0.2))},
    # ducts: runs along the wall and risers up it; where one meets another they join (a T, a cross)
    "wall_duct": spawn(f"{MODID}:wall_duct", f"facade:2-{TOP}", SPRAWL, 0.35, 1, 2, row=5, per=24),
    "wall_duct_riser": spawn(f"{MODID}:wall_duct", f"facade:2-{TOP}", SPRAWL, 0.35, 1, 2, stack=6,
                             per=24),
    # alleys: bins, bags, a machine in the gap
    # fire escapes: from the ground of an alley, and up a building's street front from the pavement
    "fire_escape_alley": fire_escape("alley", 0.45),
    "fire_escape_street": fire_escape("facade:2", 0.3, lots=["RoadLot"]),
    "fire_escape_alley_narrow": fire_escape("alley", 0.35, narrow=True),
    "alley_dumpster": spawn(bin_with("dumpster"), "alley", SPRAWL, 0.35, 1),
    "alley_dumpster_pair": spawn(bin_with("dumpster"), "alley", SPRAWL, 0.3, 1, 0, row=2),
    "alley_cans": spawn(bin_with("garbage_can"), "alley", SPRAWL, 0.4, 1, 0, row=3),
    "street_can": spawn(bin_with("garbage_can"), "sidewalk", SPRAWL, 0.25, 1),
    "wall_vending": spawn(f"{MODID}:wall_vending_machine", "facade:3", ["midrise", "lowrise"], 0.2, 1),
    "alley_bags": spawn(f"{MODID}:rubbish_bags[bags=*]", "alley", SPRAWL, 0.6, 1, 4),
    "alley_barrel": spawn("minecraft:barrel[facing=up]", "alley", SPRAWL, 0.3, 1, 2),
    "alley_vending": spawn(f"{MODID}:vending_machine", "alley", ["midrise", "lowrise"], 0.25, 1),
    # the gaps between buildings (CityWorld 7.4's "gap": a wall facing the alley a few blocks across): boxes,
    # flattened cardboard, a bin or two, and overhead the power cables strung from wall to wall and pipes along it
    "gap_boxes": spawn(f"{MODID}:cardboard_boxes[boxes=*,crumpled=*,rotation=*]", "gap", SPRAWL, 0.7, 1, 5),
    "gap_flat_cardboard": spawn(f"{MODID}:flattened_cardboard", "gap", SPRAWL, 0.4, 1, 3),
    "gap_bags": spawn(f"{MODID}:rubbish_bags[bags=*]", "gap", SPRAWL, 0.6, 1, 4),
    "gap_cans": spawn(bin_with("garbage_can"), "gap", SPRAWL, 0.4, 1, 0, row=2),
    "gap_dumpster": spawn(bin_with("dumpster"), "gap", SPRAWL, 0.3, 1, 0, row=2),
    # cables slung from wall to wall with a sag (CityWorld 7.4's "run": "span": a bracket at each end, the cable
    # drawn by the bracket's renderer); a few still run straight and taut
    # All overhead (owner, 2026-11-25: "a lot of cables are connecting below head height ... would be ok if it was
    # all overhead"): no bracket under 8 above the street on a street, 6 in an alley; a wire 16 long sags one block.
    "gap_cable_span": spawn(f"{MODID}:cable_bracket[size=*]", "gap:6", SPRAWL, 0.9, 2, 5, lift=6,
                            run="span"),
    "gap_cable_span_high": spawn(f"{MODID}:cable_bracket[size=*]", "gap:6", SPRAWL, 0.7, 1, 4, lift=10,
                                 run="span"),
    "street_cable_span": spawn(f"{MODID}:cable_bracket[size=*]", "facade:8-20", SPRAWL, 0.9, 2, 6,
                               run="span", lots=["RoadLot"]),
    # bundles: several wires from one bracket to brackets close together on the far side, at an angle as often
    # as square
    "street_cable_bundle": spawn(f"{MODID}:cable_bracket[size=*]", "facade:9-18", SPRAWL, 0.6, 1, 3,
                                 run="span", lots=["RoadLot"], fan=4, spread=3),
    "gap_cable_bundle": spawn(f"{MODID}:cable_bracket[size=*]", "gap:6", SPRAWL, 0.6, 1, 3, lift=7,
                              run="span", fan=3, spread=2),
    # slung on the one building: bracket to bracket along a wall, level, sloping or near straight down
    "wall_cable_drape": spawn(f"{MODID}:cable_bracket[size=*]", f"facade:7-{TOP}", SPRAWL, 0.5, 1, 3,
                              row=8, run="drape", fan=2, spread=6, per=24),
    # more of it round the works (owner, 2026-11-27: "few more cables in the industrial districts"): the sprawl's
    # share and these besides, across its streets and yards and slung along its walls
    "industrial_cable_span": spawn(f"{MODID}:cable_bracket[size=*]", "facade:8-24", ["industrial"], 0.8, 2, 5,
                                   run="span", lots=["RoadLot"]),
    "industrial_cable_gap": spawn(f"{MODID}:cable_bracket[size=*]", "gap:8", ["industrial"], 0.8, 2, 4, lift=8,
                                  run="span"),
    "industrial_cable_bundle": spawn(f"{MODID}:cable_bracket[size=*]", "facade:9-20", ["industrial"], 0.6, 1, 3,
                                     run="span", lots=["RoadLot"], fan=4, spread=3),
    "industrial_cable_drape": spawn(f"{MODID}:cable_bracket[size=*]", f"facade:7-{TOP}", ["industrial"], 0.6, 1, 3,
                                    row=8, run="drape", fan=2, spread=6, per=20),
    "street_cable_span_low": spawn(f"{MODID}:cable_bracket[size=0]", "facade:7-10", ["lowrise", "neighborhood", "midrise"],
                                   0.5, 1, 3, run="span", lots=["RoadLot"]),
    # strings of lights (the same span, bulbs on the wire): across the alleys and the poorer streets, overhead
    # (dialled back a little, owner 2026-11-26)
    "gap_festoon": spawn(f"{MODID}:festoon_bracket", "gap:6", ["lowrise", "neighborhood", "midrise"], 0.6, 1, 3, lift=5,
                         run="span"),
    "street_festoon": spawn(f"{MODID}:festoon_bracket", "facade:7-12", ["lowrise", "neighborhood", "midrise"], 0.65, 2, 5,
                            run="span", lots=["RoadLot"]),
    "street_festoon_swag": spawn(f"{MODID}:festoon_bracket", "facade:7-11", ["lowrise", "neighborhood", "midrise"], 0.4,
                                 1, 2, run="span", lots=["RoadLot"], fan=3, spread=4),
    "gap_cable_taut": spawn(f"{MODID}:power_cable", "gap:6", SPRAWL, 0.3, 1, 2, row=16, lift=8, run="across"),
    # girders across the gaps, and now and then across a street: somewhere for a sign or a billboard
    # (owner, 2026-11-25: "not seen much horizontal truss": more of them, and at more heights)
    # "gap:6": an alley up to six across, its far wall in this chunk or the next. A street's beam is up to twenty
    # long: sixteen of street and the few cells a building on the far side is set back.
    "gap_beam": spawn(f"{MODID}:rusty_truss", "gap:6", ["lowrise", "industrial", "neighborhood", "construction"], 0.7, 1,
                      3, row=16, lift=7, run="across"),
    "gap_beam_steel": spawn(f"{MODID}:steel_truss", "gap:6", ["midrise", "highrise", "lowrise"], 0.5, 1, 2, row=16,
                            lift=12, run="across"),
    "gap_beam_low": spawn(f"{MODID}:rusty_truss", "gap:6", SPRAWL, 0.35, 1, 1, row=16, lift=4, run="across"),
    # "overstreet" (CityWorld 7.4): a street with a wall either side of it, each up to four cells back from the
    # road's chunk; the road's chunk draws the beam from wall to wall. ("facade" from a road lot found only a
    # wall flush with its chunk's edge: most buildings stand a cell or two in, and went without.)
    "street_beam": spawn(f"{MODID}:steel_truss", "overstreet:10-18", SPRAWL, 0.45, 1, 2, row=24,
                         run="across", lots=["RoadLot"]),
    "street_beam_rusty": spawn(f"{MODID}:rusty_truss", "overstreet:8-14", ["lowrise", "industrial", "neighborhood"], 0.45, 1,
                               2, row=24, run="across", lots=["RoadLot"]),
    # lines of banners over the streets (owner, 2026-11-27: "banners and beams that cross into the next chunk"):
    # a bracket on one wall, its wire to the wall across the street, cloth hung from it (the mod's renderer)
    "street_banners": spawn(f"{MODID}:banner_bracket", "facade:7-11", ["lowrise", "neighborhood", "midrise", "shopping"],
                            0.5, 1, 3, run="span", lots=["RoadLot"]),
    "market_banners": spawn(f"{MODID}:banner_bracket", "facade:6-9", MARKET, 0.2, 2, 4, run="span", lots=["RoadLot"]),
    "gap_ac": spawn(f"{MODID}:air_conditioner", "facade:2-14", SPRAWL, 0.25, 1, 2),
    "gap_ac_riser": wall_piece("ac_riser", "alley", 0.3),
    "gap_fan_run": wall_piece("fan_run", "alley", 0.2),
    "gap_vent_box": spawn(f"{MODID}:vent_box", "facade:2-10", SPRAWL, 0.3, 1, 2),
    # ...and more of them over the works (owner, 2026-11-27, of an industrial street under three girders and a
    # sheaf of cables: "more truss as well as cable in industrial too - this looks great")
    "industrial_beam": spawn(f"{MODID}:rusty_truss", "overstreet:8-16", ["industrial"], 0.7, 1, 3, row=24,
                             run="across", lots=["RoadLot"]),
    "industrial_beam_steel": spawn(f"{MODID}:steel_truss", "overstreet:11-22", ["industrial"], 0.55, 1, 2, row=24,
                                   run="across", lots=["RoadLot"]),
    "industrial_gap_beam": spawn(f"{MODID}:rusty_truss", "gap:8", ["industrial"], 0.7, 1, 3, row=16, lift=7,
                                 run="across"),
    # slums: pipes run along the walls, girders braced up the corners of the poorest blocks
    "slum_pipes": spawn(f"{MODID}:wall_pipe", "facade:2-10", ["lowrise", "industrial", "neighborhood"], 0.5, 1, 2,
                        row=6),
    "slum_pipes_high": spawn(f"{MODID}:wall_pipe", f"facade:6-{TOP}", ["lowrise", "industrial"], 0.3, 1, 2, row=8,
                             per=24),
    # (from the pavement or the alley's ground, up a wall that is there all the way: CityWorld 7.4 wants the wall
    # behind every cell of a stack, so none stands against a park's low wall or a kerb any more)
    "slum_girders": spawn(f"{MODID}:rusty_truss", "facade:2", ["lowrise", "industrial", "construction"], 0.35, 1, 2,
                          stack=6),
    # graffiti (owner, 2026-12-07: "more in the cyberpunk slums ... our own graffiti ... even without yuu"): the
    # mod's flat tags, a run of them along a ground-floor wall (each block a tag of the dozen by where it stands), in
    # the alleys a pair at head height, and a little on the midrise streets
    "slum_graffiti": spawn(f"{MODID}:graffiti", "facade:1-3", ["lowrise", "industrial", "neighborhood"], 0.6, 1, 3,
                           row=4),
    "slum_graffiti_high": spawn(f"{MODID}:graffiti", "facade:1-3", ["lowrise", "industrial"], 0.3, 1, 1, row=3,
                                stack=2),
    "alley_graffiti": spawn(f"{MODID}:graffiti", "alley", SPRAWL, 0.5, 1, 2, row=2, lift=1),
    "midrise_graffiti": spawn(f"{MODID}:graffiti", "facade:1-2", ["midrise", "shopping"], 0.15, 1, 1, row=2),
    "alley_boxes": spawn(f"{MODID}:cardboard_boxes[boxes=*,crumpled=*,rotation=*]", "alley", SPRAWL, 0.5, 1, 3),
    # pavements: machines and stalls
    "street_vending": spawn(f"{MODID}:vending_machine", "sidewalk", ["midrise", "lowrise", "highrise"], 0.2, 1, 2),
    "street_bags": spawn(f"{MODID}:rubbish_bags[bags=*]", "sidewalk", ["lowrise", "neighborhood", "industrial"], 0.3, 1, 2),
    "stall_smoker": spawn("minecraft:smoker", "sidewalk", ["midrise", "lowrise"], 0.2, 1, 2),
    # market streets: one street in five in the poorer districts is given over to stalls. "market" files agree on
    # which streets (the roll is the street's), so stalls, crates and cooking fires share them.
    # Stalls: rows of three whose canopies join into one, mostly red, the lucky colour, with blue, green and yellow
    # for variety, and now and then one with a corner in it (owner, 2026-11-25). A market file's odds is the share
    # of streets, so how many stand in a chunk is the count's business.
    "market_stall": spawn(f"{MODID}:market_stall", "market", MARKET, 0.2, 1, 2, row=3),
    **{f"market_stall_{c}": spawn(f"{MODID}:market_stall[color={c}]", "market", MARKET, 0.2, 0, 1, row=3)
       for c in ("blue", "green", "yellow")},
    "market_stall_pair": spawn(f"{MODID}:market_stall", "market", MARKET, 0.2, 0, 1, row=2),
    "market_stall_l_left": standing("stall/red_l_left_1", "market", MARKET, 0.2, 0, 1),
    "market_stall_l_right": standing("stall/red_l_right_1", "market", MARKET, 0.2, 0, 1),
    "market_stall_l_long": standing("stall/red_l_left_2", "market", ["lowrise"], 0.2, 0, 1),
    "market_stall_l_blue": standing("stall/blue_l_right_1", "market", ["midrise"], 0.2, 0, 1),
    "market_stall_l_green": standing("stall/green_l_left_1", "market", ["neighborhood"], 0.2, 0, 1),
    "market_stall_l_yellow": standing("stall/yellow_l_right_2", "market", ["lowrise"], 0.2, 0, 1),
    # kiosks and food trucks (owner, 2026-11-25): booths with a counter, stools and a name board, singly and in
    # pairs, in the markets and on the pavements; a truck parked among the stalls, its hatch to the street
    # (tea and eats never stand alone, owner 2026-11-26: a pair, three in a row, or a bar round a corner; the
    # parts and news booths may)
    **{f"market_kiosk_{n}": standing(f"kiosk/{n}", "market", MARKET, 0.2, 0, 1)
       for n in ("noodle_pair", "food_pair", "food_corner", "tea_pair", "noodle_triple", "parts_single", "news_bare")},
    **{f"street_kiosk_{n}": standing(f"kiosk/{n}", "sidewalk", d, 0.12, 1)
       for n, d in (("noodle_pair", ["midrise", "lowrise"]), ("news_bare", ["midrise", "highrise", "municipal"]),
                    ("food_pair", ["lowrise", "neighborhood"]), ("tea_pair", ["neighborhood", "midrise"]),
                    ("parts_bare", ["lowrise", "industrial"]))},
    **{f"market_truck_{c}": standing(f"truck/{c}", "market", MARKET, 0.2, 0, 1) for c in ("blue", "red", "white")},
    "market_crates": spawn(f"{MODID}:crate_stack", "market", ["midrise", "lowrise", "neighborhood"], 0.2, 1, 3),
    "market_boxes": spawn(f"{MODID}:cardboard_boxes[boxes=*,rotation=*]", "market", ["midrise", "lowrise", "neighborhood"],
                          0.2, 1, 3),
    "market_smoker": spawn("minecraft:smoker", "market", ["midrise", "lowrise", "neighborhood"], 0.2, 1, 2),
    "market_vending": spawn(f"{MODID}:vending_machine", "market", ["midrise", "lowrise"], 0.15, 1),
    "market_bags": spawn(f"{MODID}:rubbish_bags[bags=*]", "market", ["midrise", "lowrise", "neighborhood"], 0.2, 1, 2),
    # roofs: dishes and aerials
    "roof_dish": spawn(f"{MODID}:satellite_dish[facing=*]", "roof", ["midrise", "lowrise", "neighborhood"],
                       0.5, 1, 3),
    "roof_whip_aerial": spawn(f"{MODID}:whip_aerial[facing=*]", "roof", SPRAWL, 0.45, 1, 3),
    "roof_yagi_aerial": spawn(f"{MODID}:yagi_aerial[facing=*]", "roof", ["midrise", "lowrise", "neighborhood"], 0.4, 1, 3),
    "roof_fan": spawn(f"{MODID}:vent_box[facing=*]", "roof", SPRAWL, 0.3, 1, 3),
    "roof_aerial": spawn("minecraft:lightning_rod", "roof", ["midrise", "lowrise", "industrial"], 0.5, 1,
                         3),
    # a slow red lamp on any roof forty blocks up (CityWorld 7.4's roof:n), as on a crane's head
    # (Counted over 51 by 51 chunks, 720 of them shops and towers: 6 figures at 0.012 before the planet fitted a
    # roof, about 14 at 0.02 with it. Kept at 0.012: about one to a district of shops or towers.)
    # In the sky (owner, 2026-11-29; templates: scripts/sky.py). A giant hologram on its emitter, stood on a roof:
    # mostly over the shops and the towers, the odd one over industry ("the odd 3 over industry would be cool too").
    **{f"sky_{name}": standing(f"sky/{name}", "roof:12", ["shopping", "highrise"], 0.012, 1)
       for name in ("holo_koi", "holo_cat", "holo_planet")},
    **{f"sky_{name}_industry": standing(f"sky/{name}", "roof:8", ["industrial"], 0.008, 1)
       for name in ("holo_koi", "holo_cat", "holo_planet")},
    # ...and a patrol craft hovering over a roof with its searchlight going round (a standing piece with a lift
    # hovers: CityWorld 7.4)
    # (two designs, each at half the odds the one had: owner, 2026-11-30, "a second design to randomly pick from")
    "sky_spinner": dict(standing("sky/spinner", "roof:8", SPRAWL + ["highrise", "municipal", "shopping"], 0.006, 1),
                        lift=14),
    "sky_spinner_twin": dict(standing("sky/spinner_twin", "roof:8", SPRAWL + ["highrise", "municipal", "shopping"],
                                      0.006, 1), lift=14),
    "roof_warning_light": spawn(f"{MODID}:warning_light", "roof:40", SPRAWL + ["highrise", "municipal", "shopping"], 0.7, 1, 2),
}

# A screen is for looking at (owner, 2026-11-26: "a lot of billboards face towards a wall. Another building or the
# 'box' walls on top. Might need a sanity check for facing there"): every billboard file asks for eight cells of
# open air in front of it (CityWorld 7.4's "view"). On a wall one is not hung in a gap to face the next building;
# on a roof the board turns to a side that has the view, and is left out where none has.
for _name, _data in SPAWNS.items():
    if _data.get("block", "").startswith(f"{MODID}:billboard") or _data.get("structure", "").startswith(f"{MODID}:billboard/"):
        _data["view"] = 8

# ...and for a building: no sign or screen on what flies (CityWorld 7.4's "grounded"; owner, 2026-11-30: "the police
# spinners get signs on them lol ... the odd bit of cable, ducting, vent on spinners and blimps was actually kinda
# cool. So just signs/billboards that needed to hold off them").
for _name, _data in SPAWNS.items():
    if ("_neon_sign" in _data.get("block", "") or _data.get("block", "").startswith(f"{MODID}:billboard")
            or _data.get("structure", "").startswith(f"{MODID}:billboard/")):
        _data["grounded"] = True

# A wire across a street is strung by the street (CityWorld 7.4's "overstreet": the road's chunk sees the walls on
# both sides, each up to four cells back from its edge; "facade" from a road lot found only a wall flush with the
# chunk's edge, so most streets went without their cables, lights and banners).
for _name, _data in SPAWNS.items():
    if _data.get("run") == "span" and _data.get("lots") == ["RoadLot"] and _data.get("at", "").startswith("facade:"):
        _data["at"] = "overstreet:" + _data["at"][len("facade:"):]

# How much is strung, district by district (owner, 2026-11-28, of the first night with "overstreet": "immediately
# obvious too many cables - so need to reduce so it's similar to what it was before. But then raise cables (not
# festoons or banners) in industrial by 50% over the baseline", and "about half as many banners - but same level in
# shopping areas ... so we'll need per-district cable levels"). Each level is a share of what the file above would
# place at full strength, and each was set by counting wires over 51 by 51 chunks of the test seed, before the
# change and after it (CityWorld's probe; wires 15 blocks or longer are a street's). At full strength a street's
# cables came to about six and a half times what they had been: 151 wires before, 987 after, outside industry.
# (shopping: a quarter of what crosses its streets is cable, a quarter banners, half lights: his second look)
STREET_CABLES = {"midrise": 0.16, "construction": 0.22, "lowrise": 0.15, "neighborhood": 0.15, "shopping": 1.0,
                 # industry: half as many again as before, across its streets (229 wires before, 484 at full strength)
                 "industrial": 0.71}
# ...and along its walls and across its gaps, which the change never touched (1.6 asked for places 1.5 times
# as many: a wall has only so many places for a bracket)
OTHER_CABLES = {"industrial": 1.6}
# His second look (2026-11-28 late, pictures on the task list): "just festoons in most places - and a lot of
# banners. i think like 1 in 5 cables with lights on - and 1 in 10 banners. except in shops where like 25% banners
# and 50% festoons". So of the wires across a street: seven in ten plain cable, two strings of lights, one line of
# banners; in a shopping district a quarter, a half and a quarter. Counted at full strength on the same ground:
# midrise 730 cables, 268 strings of lights, 150 banner lines; shopping 16, 43 and 14.
# Counted again with these levels (2026-11-29, the district mix changed under it): midrise 46 cables, 12 strings
# of lights, 6 banner lines (72%, 19%, 9%); shopping at 1.1 and 0.72 gave 84, 111 and 113, so its lights went up
# by half and its banners down by a quarter.
STREET_BANNERS = {"shopping": 0.83}
BANNERS_ELSEWHERE = 0.1
STREET_FESTOONS = {"shopping": 1.08}
FESTOONS_ELSEWHERE = 0.115


def _level(data, f):
    """The file at a share f of its strength: fewer at a time first, then less often (a share of 0.14 as one or
    two wires on a street in three reads better than five wires on one street in eight)."""
    lo, hi = data["count"], max(data["count"], data.get("count_max", 0))
    mean = (lo + hi) / 2 or 1
    root = f ** 0.5 if f < 1 else f
    new_lo, new_hi = max(1 if lo else 0, round(lo * root)), max(1, round(hi * root))
    new_hi = max(new_lo, new_hi)
    odds = data["odds"] * f * mean / ((new_lo + new_hi) / 2)
    return dict(data, odds=round(min(1.0, odds), 4), count=new_lo, count_max=new_hi)


def _by_district(name, data, levels, otherwise):
    """One file for each level its districts are strung at (districts at the same level share a file)."""
    groups = {}
    for d in data["districts"]:
        groups.setdefault(levels.get(d, otherwise), []).append(d)
    if len(groups) == 1:  # every district at the one level: the file keeps its name
        f = next(iter(groups))
        return {name: data if f == 1.0 else _level(data, f)}
    # (the districts left at full strength keep the file's own name, and with it its dice: nothing moves there)
    return {(name if f == 1.0 else name + "_" + "_".join(ds)):
            (data if f == 1.0 else _level(dict(data, districts=ds), f)) | {"districts": ds} for f, ds in groups.items()}


for _name, _data in list(SPAWNS.items()):
    _block = _data.get("block", "")
    _street = _data.get("lots") == ["RoadLot"] and _data.get("run") == "span"
    if _block.startswith(f"{MODID}:banner_bracket"):
        _split = _by_district(_name, _data, STREET_BANNERS, BANNERS_ELSEWHERE)
    elif _block.startswith(f"{MODID}:festoon_bracket") and _street:
        _split = _by_district(_name, _data, STREET_FESTOONS, FESTOONS_ELSEWHERE)
    elif _block.startswith(f"{MODID}:cable_bracket") and _street:
        _split = _by_district(_name, _data, STREET_CABLES, 0.15)
    elif _block.startswith(f"{MODID}:cable_bracket") or _block.startswith(f"{MODID}:power_cable"):
        _split = _by_district(_name, _data, OTHER_CABLES, 1.0)
    else:
        continue
    del SPAWNS[_name]
    SPAWNS.update(_split)

# A roundabout's market (cities.lots.marketRoundabouts) stands wherever the roundabout does: the market files that
# keep to the market districts get a twin for every other district, for that island alone ("RoundaboutMarket").
_CITY = ["highrise", "midrise", "lowrise", "neighborhood", "municipal", "industrial", "construction", "park", "shopping",
         "farm", "outland"]
for _name, _data in list(SPAWNS.items()):
    if _data.get("at") == "market" and not _data.get("lots"):
        _rest = [d for d in _CITY if d not in _data["districts"]]
        if _rest:
            SPAWNS["round_" + _name] = dict(_data, districts=_rest, lots=["RoundaboutMarket"])

# Rats (owner's brief: "alleys with dumpsters and garbage piles (rat mobs?)"): one to three in an alley or a gap
# between buildings, in the sprawl and behind the shops. They are placed here and nowhere else: none spawns by
# itself.
for _at, _odds in (("alley", 0.35), ("gap:6", 0.3)):
    SPAWNS["rat_" + _at.split(":")[0]] = {"entity": f"{MODID}:rat", "styles": [SET], "districts": SPRAWL + SHOPPING,
                                           "at": _at, "odds": _odds, "count": 1, "count_max": 3}

# Statues of the people who have played here stand as monuments now: a schematic of the Roundabout and Park families
# (scripts/hologram.py: player_statue), not a spawn (they stood "scattered (everywhere!) like decoration ... on the
# corner of a park wall", owner 2026-11-27).

# Holographic trees (scripts/hologram.py): a projector and a tree of light, in the plazas and parks of the towers
# and the shops, and on a pavement where there is room for the crown.
# (They stood by spawn files, here and there in plazas and on pavements: "a bit everywhere. It's not looking right",
# owner 2026-11-27. Now they are CityWorld's own trees, some of them: WRAPS below.)

# Things CityWorld draws, stood as holograms (CityWorld 7.4's cityworld:wrap): some of the trees it plants in
# parks ("intercept some of the trees in parks and redraw them"), most boulevards whole ("if a road section 'rolls'
# it - it gets holotrees all along it"), and some of the sculpture in its plazas and on its monuments ("these
# municipal decorations and concrete lot statues and ornaments - can sometimes be holographic").
WRAPS = {
    "holo_tree": {"target": "tree", "block": f"{MODID}:hologram", "odds": 0.3, "under": f"{MODID}:cyan_neon", "looks": [SET]},
    "holo_street_tree": {"target": "street_tree", "block": f"{MODID}:hologram", "odds": 0.75,
                         "under": f"{MODID}:cyan_neon", "looks": [SET]},
    "holo_art": {"target": "art", "block": f"{MODID}:hologram", "odds": 0.4, "looks": [SET]},
}

# One sign in six has a failing tube: it stutters two or three times and holds (owner, 2026-11-26: "can we make 1 in
# 6 signs blinkers"). Every sign file has a twin, the same but for that state, and the file's odds are shared
# between them, so the count of signs is what it was and the share holds in every district, colour and shape of
# sign. The twin takes a fifth, not a sixth: its file is read after the steady one, which has the first pick of
# the spots (a sixth came to one sign in seven when counted, 117 of 818). Seven files of their own at odds of
# 0.15 had come to one sign in fifty-six.
for _name, _data in list(SPAWNS.items()):
    _block = _data.get("block", "")
    if _block.endswith("_neon_sign[design=*]"):
        SPAWNS[_name + "_failing"] = dict(_data, block=_block[:-1] + ",failing=true]", odds=round(_data["odds"] / 5, 4))
        _data["odds"] = round(_data["odds"] * 4 / 5, 4)

# The roads (CityWorld 8.0: a road kind says what a road is made of somewhere; of the kinds that fit, one that
# names a look beats every kind that does not, so CityWorld's own dirt tracks, concrete yards and grass-verged
# lanes never reach this world). The first is every road as it was before road kinds: the look's asphalt, through
# CityWorld's road kit (the fittings/road pool), with its markings, manholes and kerb. The others are the same
# city seen from its back streets: a yard road of stained concrete among the factories, and a narrow street with
# a strip of grimy tiles each side among the houses of the sprawl.
# ... and, from the City Kit (scripts/roadside.py; owner, 2026-12-29), a pothole now and then in a side street, and the
# worn road with its cracks and holes on the main roads of the works and the sprawl, in the sprawl's back streets, and in
# half the works' and half the lowrise's side streets (a district draws one of its kinds, by weight).
WORN_ROAD = {f"{MODID}:worn_asphalt": 10, f"{MODID}:worn_asphalt_pothole": 1, f"{MODID}:worn_asphalt_crack": 1}
ROADS = {
    "asphalt": {"where": {"looks": [SET]}},
    "holed_street": {
        "where": {"looks": [SET], "tiers": ["side"], "districts": ["lowrise", "midrise"]},
        "surface": {f"{MODID}:asphalt": 80, f"{MODID}:asphalt_pothole": 1},
    },
    "worn_road": {
        "where": {"looks": [SET], "tiers": ["main"], "districts": ["industrial", "neighborhood"]}, "surface": WORN_ROAD,
    },
    "industrial_yard": {
        "where": {"looks": [SET], "tiers": ["side"], "districts": ["industrial"]},
        "surface": {f"{MODID}:grimy_concrete": 5, f"{MODID}:stained_concrete": 2, f"{MODID}:dark_concrete": 1},
        "markings": False, "signals": False,
    },
    "worn_yard": {
        "where": {"looks": [SET], "tiers": ["side"], "districts": ["industrial"]},
        "surface": WORN_ROAD, "markings": False, "signals": False,
    },
    "worn_street": {
        "where": {"looks": [SET], "tiers": ["side"], "districts": ["lowrise"]}, "surface": WORN_ROAD,
    },
    "back_street": {
        "where": {"looks": [SET], "tiers": ["side"], "districts": ["neighborhood"]},
        "width": 6, "verge": f"{MODID}:grimy_tiles", "markings": False, "signals": False, "surface": WORN_ROAD,
    },
}

PRESET = {
    "dimensions": {
        "minecraft:overworld": {
            "type": "minecraft:overworld",
            "generator": {
                "type": "cityworld:city",
                "made_with": 82,
                "settings": f"{MODID}:{SET}",
                "style": "modern",
                "biome_source": {"type": "cityworld:climate"},
            },
        },
        "minecraft:the_nether": {
            "type": "cityworld:ruined_nether",
            "generator": {
                "type": "cityworld:city", "twin_of": "minecraft:overworld", "style": "apocalypse",
                "decayed": True, "environment": "nether", "biome_source": {"type": "cityworld:nether"},
            },
        },
        "minecraft:the_end": {
            "type": "minecraft:the_end",
            "generator": {
                "type": "cityworld:city", "twin_of": "minecraft:overworld", "style": "floating",
                "decayed": False, "environment": "the_end", "biome_source": {"type": "cityworld:end"},
            },
        },
    }
}


# Kinds of building (CityWorld 7.4's cityworld:building registry): the wealthy districts' own towers, so the
# zoning reads from the skyline as well as the walls (owner, 2026-11-26: "more sleek building designs for the
# wealthy apartments and offices"). Infill: each takes a share of the highrise district's building picks.
KINDS = {
    # a market square (CityWorld 7.4's "cityworld:square"): an open paved lot beside a road, which every market
    # file above dresses as it does a market street: stalls, kiosks and trucks in two rows across it
    "market_square": {
        "type": "cityworld:square",
        "title": "Market square",
        "districts": ["midrise", "lowrise", "shopping", "neighborhood"],
        "looks": [SET],
        "placement": {"kind": "site", "odds": 0.4, "width": [1, 2]},
        "palette": {"floor": m("market_paving_slab")},
    },
    # the corporate pyramid, as a kind (CityWorld 7.4's "cityworld:pyramid"; it was a schematic drawn by
    # scripts/gen_pyramid.py, its inside put there block by block): a stepped pyramid three chunks square, dark
    # panel and glass, a lit slit up each face; CityWorld furnishes, lights and names it (owner, 2026-11-27: "the
    # pyramid as a data kind rather than a schematic"). Nothing of the street is hung on it (walls.dressed).
    "corporate_pyramid": {
        "type": "cityworld:pyramid",
        "title": "Corporate pyramid",
        "name": "{place} Arcology",
        "districts": ["highrise"],
        "looks": [SET],
        "placement": {"kind": "site", "odds": 0.25, "count": 1, "width": 3},
        "floors": {"height": 5},
        "walls": {"inset": 2, "dressed": False},
        "palette": {"wall": m("carbon_panel"), "window": m("corporate_glass"), "floor": m("dark_concrete"),
                    "foundation": m("polished_black_marble"), "roof": m("gunmetal_plating"), "trim": m("cyan_neon"),
                    "post": m("ribbed_steel"), "door": m("glass_door"),
                    "stairs": ["minecraft:polished_deepslate_stairs"]},
        # as the schematic it replaced was laid out (owner, 2026-11-28: "the open lobby and rows of working desks -
        # I liked that layout inside"): CityWorld 7.4's open plans for a pyramid, the stairs kept
        "interior": {"ground": ["cityworld:lobby"], "floors": ["cityworld:desk_rows"],
                     "top": ["cityworld:boardroom"]},
        "ruins": False,
    },
    "corporate_spire": {
        "title": "Corporate spire",
        "districts": ["highrise"],
        "looks": [SET],
        "placement": {"kind": "infill", "odds": 0.3, "floods": True, "beside_road": False},
        "floors": {"above": [28, 60], "height": 5, "ground_height": 8},
        "walls": {"inset": 1, "flat": True, "rounded": False, "corners": ["filled"],
                  "taper": ["big_to_small", "big_to_small", "straight"], "pattern": ["same"],
                  "across": ["glass"], "up": ["band", "glass"]},
        "roof": {"styles": ["flat", "edged"], "features": ["helipad", "skylight", "plain"]},
        "palette": {"wall": m("chrome_plating", "obsidian_panel", "white_composite_panel"),
                    "window": m("mirror_glass"),
                    "trim": m("white_neon", "cyan_neon", "chrome_plating"),
                    "floor": m("polished_black_marble", "polished_white_marble"),
                    "roof": m("obsidian_panel", "chrome_plating")},
        "interior": {"ground": ["cityworld:lounges"], "floors": ["cityworld:cubicles", "cityworld:offices"],
                     "top": ["cityworld:lounges"], "layout": "columns"},
    },
    # the megabuilding: a whole block of the sprawl under one roof, forty floors of flats over shops, the colour of
    # wet concrete (the research's "megastructure"; owner's brief: "sun-down urban apartment sprawl")
    "megabuilding": {
        "title": "Megabuilding",
        "districts": ["midrise"],
        "looks": [SET],
        # a site three or four chunks along its road: one slab of a building, a block long (as infill it came out
        # a slim tower one chunk square: a district's picks flood by luck)
        "placement": {"kind": "site", "odds": 0.3, "count": 1, "width": [3, 4]},
        "floors": {"above": [30, 46], "height": 4, "ground_height": 7},
        "walls": {"inset": 1, "flat": False, "rounded": False, "corners": ["filled"], "taper": ["straight"],
                  "pattern": ["same"], "across": ["wwgg", "wwg", "wg"], "up": ["sill", "band"]},
        "roof": {"styles": ["flat", "edged"], "features": ["conditioners", "plain", "antennas"]},
        "palette": {"wall": m("dark_concrete", "grimy_concrete", "stained_concrete"),
                    "window": m("amber_glass", "smoked_glass"),
                    "trim": m("pink_neon", "amber_neon", "grimy_tiles", "vent_grille"),
                    "floor": m("grimy_tiles"),
                    "roof": m("dark_concrete")},
        "interior": {"ground": ["cityworld:shop", "cityworld:cafe"], "floors": ["cityworld:flats"],
                     "top": ["cityworld:storage"], "layout": "walls"},
    },
    "executive_apartments": {
        "title": "Executive apartments",
        "districts": ["highrise"],
        "looks": [SET],
        "placement": {"kind": "infill", "odds": 0.2, "floods": True, "beside_road": False},
        "floors": {"above": [16, 36], "height": 4, "ground_height": 6},
        "walls": {"inset": 1, "flat": True, "rounded": True, "corners": ["filled"], "taper": ["straight"],
                  "pattern": ["same"], "across": ["wgg", "wwgg"], "up": ["glass"]},
        "roof": {"styles": ["flat", "edged"], "features": ["skylight", "plain", "tile"]},
        "palette": {"wall": m("white_composite_panel", "polished_white_marble"),
                    # (seamless glass in one of three: a tower of unbroken sheets; owner, 2026-11-28, "not seen in a building yet")
                    "window": m("corporate_glass", "corporate_glass", "seamless_glass"),
                    "trim": m("blue_neon", "white_neon"),
                    "floor": m("polished_white_marble")},
        # (CityWorld 8.2: one large home a chunk on every floor, a front door off its own landing)
        "interior": {"ground": ["cityworld:lobby"], "floors": ["cityworld:grand_flats"], "layout": "walls"},
    },
}


# (not the dragon: its lot's walls and grass went holographic with it, owner 2026-11-27)
STATUES = ["carasamara", "joster", "judgement", "knife", "l88t", "richard", "sablednah", "spiritwind"]
FURNITURE_TIERS = {"highrise": ["sleek"], "municipal": ["sleek", "worn"], "shopping": ["sleek", "worn"],
                   "midrise": ["worn", "sleek"], "lowrise": ["worn"], "neighborhood": ["worn"],
                   "industrial": ["worn"], "construction": ["worn"]}
# a pool a district draws in place of its tiers' (an empty one would fall back to the look's, which has it all):
# the dented locker is fine in a flat or a works and looks wrong in a house (owner, 2026-12-05)
HOUSE_STORAGE = ["#cityworld:furniture/cabinet", "sleek_cabinet", "grey_cabinet", "dark_cabinet"]
DISTRICT_POOLS = {"neighborhood": {"furniture/cabinet": HOUSE_STORAGE,
                                   "furniture/wardrobe": ["#cityworld:furniture/wardrobe"] + HOUSE_STORAGE[1:]},
                  # a works' stairwell is as often the fire escape's steel
                  "industrial": {"fittings/stairwell": ["worn_concrete_stairs", "fire_escape_stairs"]},
                  "construction": {"fittings/stairwell": ["worn_concrete_stairs", "fire_escape_stairs"]}}


def write(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        json.dump(obj, f, indent=2)
        f.write("\n")


def tag(path, values):
    write(os.path.join(DATA, "cityworld/tags/block/palette/look", SET, path + ".json"),
          {"replace": False, "values": values})


def main():
    n = 0
    for part, values in GENERAL.items():
        tag(part, values)
        n += 1
    for district, parts in DISTRICTS.items():
        for part, values in parts.items():
            tag(f"district/{district}/{part}", values)
            n += 1
    for part, values in STREET.items():
        tag(part, values)
        n += 1
    for pool, values in POOLS.items():
        write(os.path.join(DATA, "cityworld/tags/block/look", SET, pool + ".json"), {"replace": False, "values": values})
    # Furniture and what stands on it, by district (CityWorld 7.4: a pool's copy for a district of the look). Worn
    # in the sprawl, sleek in the towers, both where the two meet; the look's own copy (both) is what a room
    # gets anywhere else.
    def pooled(tiers):
        out = {}
        for tier in tiers:
            for pool, ids in furniture.FURNITURE_POOLS[tier].items():
                for i in ids:
                    value = i if i.startswith("#") else f"{MODID}:{i}"
                    if value not in out.setdefault(pool, []):
                        out[pool].append(value)
        return out

    for pool, values in pooled(["worn", "sleek"]).items():
        write(os.path.join(DATA, "cityworld/tags/block/look", SET, pool + ".json"), {"replace": False, "values": values})
    for district, tiers in FURNITURE_TIERS.items():
        pools = pooled(tiers)
        for pool, ids in DISTRICT_POOLS.get(district, {}).items():
            pools[pool] = [i if i.startswith("#") else f"{MODID}:{i}" for i in ids]
        for pool, values in pools.items():
            write(os.path.join(DATA, "cityworld/tags/block/look", SET, "district", district, pool + ".json"),
                  {"replace": False, "values": values})
    # Holographic statues (owner, 2026-11-24: "statues, monuments and the 'player' schematics ... sometimes/often be
    # holographic versions"): CityWorld's own statue schematics, in this look, stood as holograms six times in
    # ten (CityWorld 7.4's fit-out "wrap"; the hologram block reads the block it was told it stands in for).
    for statue in STATUES:
        write(os.path.join(DATA, MODID, "cityworld/schematic_fitout", f"hologram_{statue}.json"),
              {"schematic": statue, "wrap": {"block": f"{MODID}:hologram", "odds": 0.6, "looks": [SET]}})
    for name, wrap in WRAPS.items():
        write(os.path.join(DATA, MODID, "cityworld/wrap", name + ".json"), wrap)
    # In place of CityWorld's hot-air balloon (registry cityworld:airborne, 7.4): a sensor blimp on a cable from
    # its winch on the ground (owner, 2026-11-29: "balloons. any ideas what we can replace with that's a bit
    # cyberpunk?" - the tethered aerostat).
    write(os.path.join(DATA, MODID, "cityworld/airborne/aerostat.json"), {
        "stands_for": "balloon", "structure": f"{MODID}:sky/aerostat", "height": [26, 44],
        "base": f"{MODID}:sky/aerostat_station", "tether": f"{MODID}:crane_cable", "title": "Aerostat",
        "looks": [SET]})
    # ...and every statue CityWorld builds from a skin (7.4: statue_<name>), from the feet up: its plinth stays stone
    write(os.path.join(DATA, MODID, "cityworld/schematic_fitout", "hologram_skin_statues.json"),
          {"schematic": "statue_*", "wrap": {"block": f"{MODID}:hologram", "odds": 0.6, "looks": [SET], "from_layer": 3}})
    # ...and the gas stations' pumps are charging posts here (CityWorld 8.2: a fit-out for the worlds of one look)
    for name, fit in roadside.fit_outs(SET).items():
        write(os.path.join(DATA, MODID, "cityworld/schematic_fitout", name + ".json"), fit)
    # CityWorld's bundled fields of crops are open earth: not in a city that farms under glass (7.4's "leave_out";
    # owner, 2026-11-30: "there's some crop schematics as well, those can be switched off for cyberpunk")
    write(os.path.join(DATA, MODID, "cityworld/schematic_fitout", "no_open_fields.json"),
          {"schematic": "crops_*", "leave_out": [SET]})
    write(os.path.join(DATA, MODID, "cityworld/look_swap/no_wood.json"), SWAPS)
    for name, table in LOOT.items():
        write(os.path.join(DATA, MODID, "loot_table/chests", name + ".json"), table)
    # the spawn folder is this table's alone: a file the table no longer names is taken away (a renamed or
    # split file left behind would go on placing its things beside the new ones)
    spawn_dir = os.path.join(DATA, MODID, "cityworld/spawn")
    if os.path.isdir(spawn_dir):
        for stale in sorted(os.listdir(spawn_dir)):
            if stale.endswith(".json") and stale[:-5] not in SPAWNS:
                os.remove(os.path.join(spawn_dir, stale))
                print("removed stale spawn file", stale)
    for name, data in SPAWNS.items():
        group = group_of(data)
        if group:
            data = dict(data, group=group)
        write(os.path.join(DATA, MODID, "cityworld/spawn", name + ".json"), data)
    for name, kind in SHOP_KINDS.items():
        write(os.path.join(DATA, MODID, "cityworld/shop_kind", name + ".json"), dict(kind, looks=[SET]))
    for name, kind in KINDS.items():
        write(os.path.join(DATA, MODID, "cityworld/building", name + ".json"), kind)
    write(os.path.join(DATA, MODID, "cityworld/world_settings", SET + ".json"), SETTINGS)
    write(os.path.join(DATA, MODID, "worldgen/world_preset", SET + ".json"), PRESET)
    for name, kind in ROADS.items():
        write(os.path.join(DATA, MODID, "cityworld/road", name + ".json"), kind)
    # the trains CityWorld parks at a station and in a subway hall (entity/RailTrainEntity.java). Its train pools
    # are entity type tags, and from 8.2 a railway has pools apart from the subway's and a look a copy of each, so
    # these stand in this look's worlds only: a maglev train at a station above ground, its cars behind it, and a
    # metro train in a subway hall.
    for name, ids in (("railway/locomotive", ["maglev_train"]), ("railway/carriage", ["maglev_car"]),
                      ("subway/locomotive", ["metro_train"]), ("subway/carriage", ["metro_car"])):
        write(os.path.join(DATA, "cityworld/tags/entity_type/look", SET, name + ".json"),
              {"replace": False, "values": m(*ids)})
    # listed among the create-world screen's world types
    write(os.path.join(DATA, "minecraft/tags/worldgen/world_preset/normal.json"),
          {"replace": False, "values": [f"{MODID}:{SET}"]})
    lang_path = os.path.join(ASSETS, "lang/en_us.json")
    lang = json.load(open(lang_path))
    lang[f"generator.{MODID}.{SET}"] = "CityWorld: Cyberpunk"
    write(lang_path, dict(sorted(lang.items())))
    print(f"{n} palette tags, {len(POOLS)} pools, {len(SPAWNS)} spawn files, 1 settings entry, 1 world preset")
    dialect.port_tree()  # what this Minecraft line's game reads differently


if __name__ == "__main__":
    main()
