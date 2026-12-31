#!/usr/bin/env python3
"""Every item of the mod, once: where it stands in the creative tab, and how it is made.

(Owner, 2026-12-04: "the item order in creative tab is a little haphazard - can we re-order things appropriately.
In jei too ... we have a cable recipe... but not cable bracket recipe. Can we make recipes for everything - well not
spawn eggs - everything that would normally get one".)

CATALOGUE below is the tab's order, section by section. Each line is an item and its recipe, or KEPT where another
script writes the recipe already (the ones made before this table), or NONE (a spawn egg). From it this writes

  data/<mod>/recipe/<item>.json        (and <item>_from_stonecutting.json where a line has a stonecutter's way too)
  data/<mod>/advancement/recipes/...   what puts each recipe in the recipe book (holding what it is made of)
  CyberOrder.java                      the order, which the creative tab reads; JEI lists a mod's items in its
                                       creative tab's order unless a player has re-sorted it

and refuses to finish if an item of the mod is missing from the table or in it twice, if a recipe names an item or
tag the game does not have, or if two recipes (ours, or one of ours and one of the game's) could be laid on the
same grid. It is run at the end of gen_blocks.py; alone, `python3 scripts/catalogue.py`.

A recipe is written short:
  shaped(rows, key, count)        rows of letters; key maps a letter to an item ("iron_ingot" is the game's,
                                  "@asphalt" ours, "#planks" a tag of the game's)
  shapeless([items], count)
and .cut(item, count) adds a stonecutter's recipe from that item.
"""
import glob, itertools, json, os, re, sys, zipfile

import dialect

import roadside

MODID = "cityworld_cyberpunk"
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
ASSETS = os.path.join(ROOT, "src/main/resources/assets", MODID)
DATA = os.path.join(ROOT, "src/main/resources/data", MODID)
JAVA = os.path.join(ROOT, "src/main/java/com/sablednah/cityworldcyberpunk/CyberOrder.java")

KEPT, NONE = "kept", "none"


class Recipe:
    def __init__(self, kind, rows, key, items, count):
        self.kind, self.rows, self.key, self.items, self.count, self.cuts = kind, rows, key, items, count, []

    def cut(self, item, count=1):
        self.cuts.append((item, count))
        return self


def shaped(rows, key, count=1):
    return Recipe("shaped", rows, key, None, count)


def shapeless(items, count=1):
    return Recipe("shapeless", None, None, items, count)


def cut_only(item, count=1):
    """Made in the stonecutter and nowhere else: a set of many (the road signs) no grid has room for."""
    return Recipe("cut", None, None, [item], count)


def ring(around, middle, count=8):
    """Eight of one thing round another: the game's way of making a batch of a block out of a plainer one."""
    return shaped(["AAA", "ABA", "AAA"], {"A": around, "B": middle}, count)


def rusty(base):
    return ring("@" + base, "raw_iron")


def worn(base):
    return ring("@" + base, "gravel")


def both(rows):
    """A room piece in its two looks: the gloss one as said, the worn one from it."""
    return [("gloss_" + i, r) for i, r in rows] + [("worn_" + i, shapeless(["@gloss_" + i, "gravel"])) for i, _ in rows]


# colour of neon -> the dye that makes it; in the order of the spectrum, white last
NEON = [("red", "red_dye"), ("amber", "orange_dye"), ("green", "lime_dye"), ("cyan", "cyan_dye"), ("blue", "blue_dye"),
        ("purple", "purple_dye"), ("pink", "pink_dye"), ("white", "white_dye")]
FAILING = [c for c, _ in NEON if c != "red"]  # (there is no failing red)

CATALOGUE = [
    ("Concrete, stone and tile", [
        ("dark_concrete", ring("gray_concrete", "black_dye")),
        ("grimy_concrete", ring("@dark_concrete", "vine")),
        ("stained_concrete", ring("@dark_concrete", "brown_dye")),
        ("grimy_tiles", ring("smooth_stone", "vine")),
        ("black_marble", ring("blackstone", "quartz")),
        ("polished_black_marble", shaped(["MM", "MM"], {"M": "@black_marble"}, 4).cut("@black_marble")),
        ("white_marble", ring("calcite", "quartz")),
        ("polished_white_marble", shaped(["MM", "MM"], {"M": "@white_marble"}, 4).cut("@white_marble")),
        ("green_marble", ring("@white_marble", "green_dye")),
    ]),
    ("Metal and panels", [
        ("dark_metal_panel", ring("iron_ingot", "black_dye", 16)),
        ("gunmetal_plating", ring("iron_ingot", "gray_dye", 16)),
        ("chrome_plating", ring("iron_ingot", "quartz", 16)),
        ("carbon_panel", ring("coal", "iron_ingot")),
        ("obsidian_panel", shaped(["OO", "OO"], {"O": "obsidian"}, 8)),
        ("white_composite_panel", ring("white_concrete", "iron_ingot")),
        ("ribbed_steel", ring("iron_ingot", "iron_bars", 16)),
        ("patched_sheet_metal", ring("iron_ingot", "iron_nugget", 16)),
        ("rusted_ribbed_steel", rusty("ribbed_steel")),
        ("rusted_panel", rusty("dark_metal_panel")),
    ]),
    ("Glass", [
        ("corporate_glass", ring("glass", "lapis_lazuli")),
        ("mirror_glass", ring("glass", "iron_ingot")),
        ("smoked_glass", ring("glass", "coal")),
        ("amber_glass", ring("glass", "honeycomb")),
        ("seamless_glass", KEPT),
        ("seamless_glass_pane", KEPT),
        ("glass_door", KEPT),
    ]),
    ("Streets", [
        ("asphalt", ring("gravel", "coal")),
        ("asphalt_slab", shaped(["AAA"], {"A": "@asphalt"}, 6).cut("@asphalt", 2)),
        ("asphalt_half_line", ring("@asphalt", "white_dye")),
        ("asphalt_half_broken_line", ring("@asphalt", "bone_meal")),
        ("asphalt_crosswalk", shaped(["AWA", "AWA", "AWA"], {"A": "@asphalt", "W": "white_dye"}, 6)),
        ("asphalt_manhole", shapeless(["@asphalt", "iron_trapdoor"])),
        ("asphalt_slab_half_broken_line", ring("@asphalt_slab", "bone_meal")),
        ("asphalt_slab_kerb", shapeless(["@asphalt_slab", "@sidewalk_step"])),
        ("asphalt_stop_line", shaped(["WWW", "AAA"], {"A": "@asphalt", "W": "white_dye"}, 3)),
        ("asphalt_pothole", shapeless(["@asphalt", "gravel"])),
        ("worn_asphalt", worn("asphalt")),
        ("worn_asphalt_slab", shaped(["AAA"], {"A": "@worn_asphalt"}, 6).cut("@worn_asphalt", 2)),
        ("worn_asphalt_half_broken_line", ring("@worn_asphalt", "bone_meal")),
        ("worn_asphalt_crosswalk", shaped(["AWA", "AWA", "AWA"], {"A": "@worn_asphalt", "W": "white_dye"}, 6)),
        ("worn_asphalt_stop_line", shaped(["WWW", "AAA"], {"A": "@worn_asphalt", "W": "white_dye"}, 3)),
        ("worn_asphalt_manhole", shapeless(["@worn_asphalt", "iron_trapdoor"])),
        ("worn_asphalt_crack", shapeless(["@worn_asphalt", "flint"])),
        ("worn_asphalt_pothole", shapeless(["@worn_asphalt", "gravel"])),
        ("sidewalk_step", shaped(["SGS"], {"S": "smooth_stone_slab", "G": "glow_ink_sac"}, 6)),
        ("paving_slabs", shaped(["SS", "SS"], {"S": "smooth_stone"}, 4)),
        ("paving_slab", shaped(["PPP"], {"P": "@paving_slabs"}, 6).cut("@paving_slabs", 2)),
        ("market_paving", shaped(["BB", "BB"], {"B": "bricks"}, 4)),
        ("market_paving_slab", shaped(["PPP"], {"P": "@market_paving"}, 6).cut("@market_paving", 2)),
        ("street_light", shaped(["G", "B", "B"], {"G": "glowstone", "B": "iron_bars"})),
        ("strip_light", shaped(["III", "GDG"], {"I": "iron_nugget", "G": "glass_pane", "D": "glowstone_dust"}, 2)),
        ("flickering_strip_light", shaped(["III", "GRG"], {"I": "iron_nugget", "G": "glass_pane", "R": "redstone"}, 2)),
        ("steel_post", shaped(["I", "I", "I"], {"I": "iron_ingot"}, 8)),
        ("rusty_post", rusty("steel_post")),
    ]),
    ("Road signs", [("roadsign_rod", shaped(["I", "N", "I"], {"N": "iron_nugget", "I": "iron_ingot"}, 6))]
     + [(bid, cut_only("@roadsign_rod")) for bid, *_ in roadside.SIGNS]),
    ("Trusses, ladders and fire escapes", [
        ("steel_truss", shaped(["I I", " I ", "I I"], {"I": "iron_ingot"}, 8)),
        ("rusty_truss", rusty("steel_truss")),
        ("light_truss", shapeless(["@steel_truss", "@steel_truss", "glowstone_dust"], 2)),
        ("metal_ladder", shaped(["B B", "BBB", "B B"], {"B": "iron_bars"}, 8)),
        ("rusty_metal_ladder", rusty("metal_ladder")),
        ("fire_escape_grate", shaped(["BBB"], {"B": "iron_bars"}, 6)),
        ("fire_escape_railing", shaped(["B B", "BBB"], {"B": "iron_bars"}, 6)),
        ("fire_escape_stairs", shaped(["B  ", "BB ", "BBB"], {"B": "iron_bars"}, 4)),
    ]),
    ("Stairwells", [
        ("lit_concrete_stairs", shaped(["C  ", "CC ", "CCG"], {"C": "@dark_concrete", "G": "glowstone_dust"}, 4)),
        ("lit_concrete_platform", shaped(["CC", "CC"], {"C": "@dark_concrete"}, 4)),
        ("lit_marble_stairs", shaped(["C  ", "CC ", "CCG"], {"C": "@polished_black_marble", "G": "glowstone_dust"}, 4)),
        ("lit_marble_platform", shaped(["CC", "CC"], {"C": "@polished_black_marble"}, 4)),
        ("worn_concrete_stairs", shaped(["C  ", "CC ", "CCC"], {"C": "@stained_concrete"}, 4)),
        ("worn_concrete_platform", shaped(["CC", "CC"], {"C": "@stained_concrete"}, 4)),
    ]),
    ("Fences and gates", [
        ("chainlink_fence", shaped(["BSB", "BSB"], {"B": "iron_bars", "S": "string"}, 6)),
        ("chainlink_fence_gate", shaped(["SBS", "SBS"], {"B": "iron_bars", "S": "string"})),
        ("worn_chainlink_fence", worn("chainlink_fence")),
        ("worn_chainlink_fence_gate", worn("chainlink_fence_gate")),
        ("rusty_chainlink_fence", rusty("chainlink_fence")),
        ("rusty_chainlink_fence_gate", rusty("chainlink_fence_gate")),
        ("corrugated_fence", shaped(["RRR", "RRR"], {"R": "@ribbed_steel"}, 6)),
        ("corrugated_fence_gate", shaped(["SRS", "SRS"], {"R": "@ribbed_steel", "S": "stick"})),
        ("worn_corrugated_fence", worn("corrugated_fence")),
        ("worn_corrugated_fence_gate", worn("corrugated_fence_gate")),
        ("rusty_corrugated_fence", rusty("corrugated_fence")),
        ("rusty_corrugated_fence_gate", rusty("corrugated_fence_gate")),
        ("sheet_fence", shaped(["PPP", "PPP"], {"P": "@patched_sheet_metal"}, 6)),
        ("sheet_fence_gate", shaped(["SPS", "SPS"], {"P": "@patched_sheet_metal", "S": "stick"})),
        ("worn_sheet_fence", worn("sheet_fence")),
        ("worn_sheet_fence_gate", worn("sheet_fence_gate")),
        ("rusty_sheet_fence", rusty("sheet_fence")),
        ("rusty_sheet_fence_gate", rusty("sheet_fence_gate")),
    ]),
    ("Neon", [(f"{c}_neon", shaped(["PPP", "GDG", "PPP"], {"P": "glass_pane", "G": "glowstone_dust", "D": dye}, 8))
              for c, dye in NEON]
     + [(f"failing_{c}_neon", shapeless([f"@{c}_neon", "redstone_torch"])) for c in FAILING]
     + [(f"{c}_neon_sign", shaped(["NNN", "NNN", " I "], {"N": f"@{c}_neon", "I": "iron_nugget"}, 6)) for c, _ in NEON]
     + [("neon_sign", shaped(["GGG", "GGG", " S "], {"G": "glowstone", "S": "stick"}, 3)),
        ("neon_hanging_sign", shaped(["C C", "GGG", "GGG"], {"G": "glowstone", "C": "iron_chain"}, 6))]),
    ("Lights", [
        ("warning_light", shaped(["G", "D", "I"], {"G": "red_stained_glass", "D": "glowstone_dust", "I": "iron_ingot"}, 2)),
        ("searchlight", KEPT),
    ]),
    ("Screens and holograms", [
        ("billboard", shaped(["PPP", "PRP", "III"], {"P": "glass_pane", "R": "redstone", "I": "iron_ingot"}, 6)),
        ("wall_screen", shaped(["PPP", "PRP"], {"P": "glass_pane", "R": "redstone"}, 2)),
        ("hologram", KEPT),
        ("holographic_plate", KEPT),
    ]),
    ("Computers and machines", [
        ("crt_terminal", shaped(["III", "IPI", "IRI"], {"I": "iron_ingot", "P": "glass_pane", "R": "redstone"})),
        ("desktop_computer", shaped(["T", "K"], {"T": "@crt_terminal", "K": "heavy_weighted_pressure_plate"})),
        ("laptop", shaped(["P", "R", "K"], {"P": "glass_pane", "R": "redstone", "K": "heavy_weighted_pressure_plate"})),
        ("workstation", shaped(["PPP", "IRI", "III"], {"I": "iron_ingot", "P": "glass_pane", "R": "redstone"})),
        ("server_rack", shaped(["IRI", "IRI", "IRI"], {"I": "iron_ingot", "R": "redstone"})),
        ("old_tv", shaped(["WWW", "WPW", "WRW"], {"W": "#planks", "P": "glass_pane", "R": "redstone"})),
        ("tv_stack", shapeless(["@old_tv", "@old_tv", "@old_tv"])),
        ("neon_atm", shaped(["GPG", "IRI", "IEI"], {"G": "glowstone_dust", "P": "glass_pane", "I": "iron_ingot", "R": "redstone", "E": "emerald"})),
        ("charging_post", shaped(["IPI", "IRL", "III"], {"P": "glass_pane", "I": "iron_ingot", "R": "redstone_block", "L": "lightning_rod"})),
        ("parcel_lockers", shaped(["IGI", "CPC", "IGI"], {"I": "iron_ingot", "G": "glowstone_dust", "C": "chest", "P": "paper"}, 2)),
        ("vending_machine", shaped(["IPI", "IRI", "ICI"], {"I": "iron_ingot", "P": "glass_pane", "R": "redstone", "C": "chest"})),
        ("wall_vending_machine", shaped(["IPI", "ICI"], {"I": "iron_ingot", "P": "glass_pane", "C": "chest"})),
    ]),
    ("On the walls", [
        ("air_conditioner", shaped(["IBI", "IRI", "III"], {"I": "iron_ingot", "B": "iron_bars", "R": "redstone"}, 2)),
        ("exhaust_fan", shaped([" B ", "BRB", " B "], {"B": "iron_bars", "R": "redstone"}, 2)),  # (in ingots it is a compass)
        ("vent_box", shaped(["III", "B B", "III"], {"I": "iron_ingot", "B": "iron_bars"}, 4)),
        ("vent_grille", shaped(["BBB", "BBB"], {"B": "iron_bars"}, 6)),
        ("vent_plate", shaped(["BB", "BB"], {"B": "iron_bars"}, 4)),
        ("wall_duct", shaped(["III", "   ", "III"], {"I": "iron_ingot"}, 8)),
        ("wall_pipe", shaped(["I", "I"], {"I": "iron_ingot"}, 6)),
        ("junction_box", shaped(["IRI", "IRI"], {"I": "iron_ingot", "R": "redstone"}, 2)),
        ("satellite_dish", shaped(["I I", " I ", " S "], {"I": "iron_ingot", "S": "stick"})),
        ("whip_aerial", shaped(["N", "N", "S"], {"N": "iron_nugget", "S": "stick"}, 2)),
        ("yagi_aerial", shaped(["NNN", " S ", " S "], {"N": "iron_nugget", "S": "stick"})),
    ]),
    ("Cables and cranes", [
        ("cable_spool", KEPT),
        ("cable_bracket", shaped(["I", "C"], {"I": "iron_ingot", "C": "copper_ingot"}, 4)),
        ("power_cable", shaped(["SSS"], {"S": "@cable_spool"}, 3)),
        ("festoon_bracket", shapeless(["@cable_bracket", "glowstone_dust"])),
        # the rail kit (scripts/rail_kit.py): the game's rail, re-laid as a guideway
        ("maglev_rail", ring("rail", "amethyst_shard")),
        ("maglev_booster", ring("powered_rail", "amethyst_shard")),
        ("monorail", ring("rail", "copper_ingot")),
        ("monorail_booster", ring("powered_rail", "copper_ingot")),
        # what a train in automatic mode stops over, laid under the rail (scripts/trains.py's STOPS)
        ("station_marker", shapeless(["@dark_concrete", "lapis_lazuli"])),
        ("terminus_marker", shapeless(["@dark_concrete", "gold_ingot"])),
        ("banner_bracket", shapeless(["@cable_bracket", "#wool"])),
        ("crane_cable", shaped(["C", "C", "C"], {"C": "iron_chain"}, 3)),
        ("crane_hook", shapeless(["iron_chain", "tripwire_hook"])),
        ("crane_magnet", shaped(["C", "B"], {"C": "iron_chain", "B": "iron_block"})),
        ("crane_grab", shaped([" C ", "B B", "B B"], {"C": "iron_chain", "B": "iron_bars"})),
    ]),
    ("Seats", [
        ("leather_sofa", shaped(["LLL", "WWW"], {"L": "leather", "W": "#planks"}, 2)),
        ("black_leather_sofa", shapeless(["@leather_sofa", "black_dye"])),
        ("worn_sofa", shapeless(["@leather_sofa", "gravel"])),
        ("office_chair", shaped(["L", "L", "I"], {"L": "leather", "I": "iron_ingot"})),
        ("black_office_chair", shapeless(["@office_chair", "black_dye"])),
        ("plastic_chair", shaped(["Q", "Q", "S"], {"Q": "quartz_slab", "S": "stick"}, 2)),
        ("red_plastic_chair", shapeless(["@plastic_chair", "red_dye"])),
        ("kiosk_stool", shaped(["L", "I"], {"L": "leather", "I": "iron_ingot"}, 2)),
        ("metal_bench", KEPT),
    ]),
    ("Tables and storage", [
        ("executive_desk", shaped(["WWW", "W W"], {"W": "dark_oak_planks"})),
        ("metal_desk", shaped(["KKK", "I I"], {"K": "heavy_weighted_pressure_plate", "I": "iron_ingot"})),
        ("glass_table", shaped(["PPP", "I I"], {"P": "glass_pane", "I": "iron_ingot"})),
        ("folding_table", shaped(["CCC", "S S"], {"C": "white_carpet", "S": "stick"})),
        ("sleek_cabinet", ring("white_concrete", "chest", 2)),
        ("grey_cabinet", ring("light_gray_concrete", "chest", 2)),
        ("dark_cabinet", ring("gray_concrete", "chest", 2)),
        ("metal_locker", shaped(["II", "IC", "II"], {"I": "iron_ingot", "C": "chest"})),
    ]),
    # what a bathroom, a kitchen and a shop are fitted out with (scripts/rooms.py): the gloss ones are made, a worn one is a
    # gloss one and a handful of gravel, as a worn sofa is
    ("Bathrooms", both([
        ("shower", shaped(["GIG", "G G", "III"], {"I": "iron_ingot", "G": "glass_pane"})),
        ("basin", shaped(["PBP", " P "], {"P": "polished_blackstone", "B": "bucket"})),
        ("toilet", shaped(["P  ", "PBP", " P "], {"P": "polished_blackstone", "B": "bucket"})),
        ("bath", shaped(["P P", "PBP", "N N"], {"P": "polished_blackstone", "B": "bucket", "N": "iron_nugget"})),
        ("towel_rack", shaped(["NNN", " W "], {"N": "iron_nugget", "W": "#wool"})),
        ("bathroom_cabinet", shaped(["NGN", "NCN"], {"N": "iron_nugget", "G": "glass_pane", "C": "chest"})),
        ("stall_panel", shaped(["CC", "CC", "NN"], {"C": "black_concrete", "N": "iron_nugget"}, 2)),
        ("stall_door", shaped(["CC", "CC", "CC"], {"C": "black_concrete"}, 3)),
        ("hand_dryer", shaped(["III", "IRI", " B "], {"I": "iron_ingot", "R": "redstone", "B": "iron_bars"})),
    ]) + [("privacy_glass", ring("glass", "amethyst_shard")),
          ("privacy_glass_pane", shaped(["GGG", "GGG"], {"G": "@privacy_glass"}, 16))]),
    ("Kitchens", both([
        ("kitchen_unit", shaped(["SSS", "WCW"], {"S": "polished_blackstone_slab", "W": "black_concrete", "C": "chest"})),
        ("kitchen_sink", shapeless(["@gloss_kitchen_unit", "bucket"])),
        ("wall_unit", shaped(["WWW", "WCW"], {"W": "black_concrete", "C": "chest"})),
        ("fridge_freezer", shaped(["III", "ICI", "IPI"], {"I": "iron_ingot", "C": "chest", "P": "packed_ice"})),
        ("washer", shaped(["III", "IBI", "IRI"], {"I": "iron_ingot", "B": "bucket", "R": "redstone"})),
        ("dryer", shaped(["III", "ICI", "IRI"], {"I": "iron_ingot", "C": "coal", "R": "redstone"})),
        ("oven", ring("iron_ingot", "smoker", 1)),
        ("oven_hood", shaped([" I ", "IBI"], {"I": "iron_ingot", "B": "iron_bars"})),
    ]) + [("gloss_toaster", shaped(["NBN", "NRN"], {"N": "iron_nugget", "B": "bread", "R": "redstone"})),
          ("gloss_kettle", shaped(["N N", "NRN"], {"N": "iron_nugget", "R": "redstone"})),
          ("gloss_blender", shaped(["G", "R", "N"], {"G": "glass", "R": "redstone", "N": "iron_nugget"})),
          ("gloss_jars", shaped(["B B"], {"B": "glass_bottle"})),
          ("gloss_spice_rack", shaped(["SBS", "SBS"], {"S": "stick", "B": "glass_bottle"})),
          ("gloss_knife_rack", shaped(["NNN", "SSS"], {"S": "stick", "N": "iron_nugget"}))]),
    ("Shops", both([
        ("checkout", shaped(["BBB", "CRC"], {"B": "black_carpet", "C": "black_concrete", "R": "redstone"})),
        ("till", shaped(["NGN", "NRN"], {"N": "iron_nugget", "G": "glass_pane", "R": "redstone"})),
        ("goods_shelf", shaped(["NNN", "GGG", "NNN"], {"N": "iron_nugget", "G": "glowstone_dust"}, 2)),
        ("peg_shelf", shaped(["CNC", "CNC"], {"C": "black_concrete", "N": "iron_nugget"}, 2)),
        ("tool_peg_shelf", shapeless(["@gloss_peg_shelf", "iron_ingot"])),
        ("clothes_rail", shaped(["NNN", "WWW", "N N"], {"N": "iron_nugget", "W": "#wool"}, 2)),
        ("round_clothes_rail", shaped(["NNN", "NWN", " N "], {"N": "iron_nugget", "W": "#wool"})),
        ("fridge_cabinet", shaped(["IGI", "IGI", "IPI"], {"I": "iron_ingot", "G": "glass_pane", "P": "packed_ice"})),
        ("drinks_cooler", shaped(["IGI", "IBI", "IPI"], {"I": "iron_ingot", "G": "glass_pane", "B": "glass_bottle", "P": "packed_ice"})),
        ("freezer_cabinet", shaped(["IGI", "IPI", "IPI"], {"I": "iron_ingot", "G": "glass_pane", "P": "packed_ice"})),
        ("chest_freezer", shaped(["GGG", "ICI", "IPI"], {"I": "iron_ingot", "G": "glass_pane", "C": "chest", "P": "packed_ice"})),
        ("serve_over", shaped(["GG ", "ICI", "IPI"], {"I": "iron_ingot", "G": "glass_pane", "C": "chest", "P": "packed_ice"})),
    ])),
    ("Stores and works", both([
        ("rack_upright", shaped(["I I", "INI", "I I"], {"I": "iron_ingot", "N": "iron_nugget"}, 4)),
        ("rack_beam", shaped(["III", "NNN"], {"I": "iron_ingot", "N": "iron_nugget"}, 3)),
        ("pallet", shaped(["SSS", "N N"], {"S": "#wooden_slabs", "N": "iron_nugget"}, 2)),
        ("boxed_pallet", shapeless(["@gloss_pallet", "paper", "paper"])),
        ("sack_pallet", shapeless(["@gloss_pallet", "string", "string"])),
        ("drum_pallet", shapeless(["@gloss_pallet", "bucket"])),
        ("control_desk", shaped(["GGG", "RCR", "I I"], {"I": "iron_ingot", "G": "glass_pane", "C": "comparator", "R": "redstone"})),
        ("control_cabinet", shaped(["ILI", "IRI", "III"], {"I": "iron_ingot", "L": "lever", "R": "redstone"})),
        ("conveyor", shaped(["KKK", "IRI"], {"K": "black_carpet", "I": "iron_ingot", "R": "redstone"}, 3)),
        ("factory_press", shaped(["IPI", "IRI", "BBB"], {"I": "iron_ingot", "P": "piston", "R": "redstone", "B": "iron_block"})),
    ]) + [(f"chemical_{c}_bucket", shapeless(["bucket", dye, "glowstone_dust"])) for c, dye in (
        ("green", "lime_dye"), ("yellow", "yellow_dye"), ("orange", "orange_dye"), ("red", "red_dye"), ("pink", "pink_dye"),
        ("purple", "purple_dye"), ("blue", "blue_dye"), ("cyan", "cyan_dye"))]),
    ("Cells", both([
        ("cell_bars", shaped(["BBB", "NNN"], {"B": "iron_bars", "N": "iron_nugget"}, 3)),
        ("cell_door", shaped(["BB", "BN", "BB"], {"B": "iron_bars", "N": "iron_nugget"}, 2)),
    ])),
    ("Offices", both([
        ("partition", shaped(["NNN", "GGG", "GGG"], {"N": "iron_nugget", "G": "gray_stained_glass_pane"}, 6)),
        ("meeting_table", shaped(["BGB", "N N"], {"B": "polished_blackstone_slab", "G": "glowstone_dust", "N": "iron_ingot"}, 2)),
        ("whiteboard", shaped(["NNN", "PGP", "NNN"], {"N": "iron_nugget", "P": "glass_pane", "G": "glowstone_dust"}, 2)),
        ("water_cooler", shaped(["G", "B", "I"], {"G": "glass", "B": "water_bucket", "I": "iron_ingot"})),
        ("photocopier", shaped(["IGI", "IRI", "IPI"], {"I": "iron_ingot", "G": "glass_pane", "R": "redstone", "P": "paper"})),
        ("filing_cabinet", shaped(["II", "CI", "II"], {"I": "iron_nugget", "C": "chest"})),
    ]) + [
        ("gloss_coffee_machine", shaped(["III", "RC ", "III"], {"I": "iron_nugget", "R": "redstone", "C": "cocoa_beans"})),
        ("gloss_desk_phone", shaped(["NN", "CR"], {"N": "iron_nugget", "C": "black_concrete", "R": "redstone"})),
        ("gloss_conference_phone", shaped([" N ", "NRN", " C "], {"N": "iron_nugget", "C": "black_concrete", "R": "redstone"})),
    ]),
    ("Markets", [
        ("market_stall", shaped(["CCC", "S S", "WWW"], {"C": "red_wool", "S": "stick", "W": "#planks"})),
        ("market_stall_blue", shaped(["CCC", "S S", "WWW"], {"C": "blue_wool", "S": "stick", "W": "#planks"})),
        ("market_stall_green", shaped(["CCC", "S S", "WWW"], {"C": "green_wool", "S": "stick", "W": "#planks"})),
        ("market_stall_yellow", shaped(["CCC", "S S", "WWW"], {"C": "yellow_wool", "S": "stick", "W": "#planks"})),
        ("kiosk", shaped(["III", "PXP", "III"], {"I": "iron_ingot", "P": "glass_pane", "X": "bowl"})),
        ("kiosk_tea", shaped(["III", "PXP", "III"], {"I": "iron_ingot", "P": "glass_pane", "X": "glass_bottle"})),
        ("kiosk_news", shaped(["III", "PXP", "III"], {"I": "iron_ingot", "P": "glass_pane", "X": "paper"})),
        ("kiosk_parts", shaped(["III", "PXP", "III"], {"I": "iron_ingot", "P": "glass_pane", "X": "redstone"})),
        ("food_truck", shaped(["IPI", "ISI", "B B"], {"I": "iron_ingot", "P": "glass_pane", "S": "smoker", "B": "black_concrete"})),
        ("food_truck_red", shapeless(["@food_truck", "red_dye"])),
        ("food_truck_white", shapeless(["@food_truck", "white_dye"])),
    ]),
    ("Rubbish and boxes", [
        ("dumpster", shaped(["IDI", "III"], {"I": "iron_ingot", "D": "green_dye"})),
        ("garbage_can", shaped(["N N", "NNN"], {"N": "iron_nugget"})),
        ("rubbish_bags", shapeless(["black_wool", "string"], 2)),
        ("cardboard_boxes", shaped(["PP", "PP"], {"P": "paper"}, 2)),
        ("flattened_cardboard", shaped(["PPP"], {"P": "paper"}, 3)),
        # a spray can's worth: paint on paper, any of the dozen tags as it lands on the wall
        ("graffiti", shapeless(["paper", "magenta_dye", "lime_dye", "light_blue_dye"], 4)),
        ("crate_stack", shaped(["WSW", "S S", "WSW"], {"W": "#planks", "S": "stick"}, 2)),
    ]),
    ("Gardens and statues", [
        ("raked_sand", KEPT),
        ("stepping_stone", KEPT),
        ("wet_roots", KEPT),
        ("statue_plinth", shaped(["SSS", " S ", "SSS"], {"S": "smooth_stone"}, 2)),
    ]),
    ("Rats and cars", [
        ("rat_cage", KEPT),
        ("rat_bed", KEPT),
        ("rat_tube", KEPT),
        ("hover_car", KEPT),  # (and, as for the two below, the item and a dye: the car in that paint)
        ("hover_car_executive", KEPT),
        ("hover_car_outrider", KEPT),
        # (cars of blocks, that go nowhere: scripts/hover_shells.py)
        ("parked_hover_car", shaped(["IGI", "INI"], {"I": "iron_ingot", "G": "glass_pane", "N": "iron_nugget"})),
        ("wrecked_hover_car", shapeless(["@parked_hover_car", "gravel"])),
        # the trains (scripts/trains.py): a carriage is a minecart glazed and walled in iron over a floor of what
        # its line runs on; a driving car is a carriage with something to drive it
        ("maglev_train", shapeless(["@maglev_car", "redstone_block"])),
        ("maglev_car", shaped(["IGI", "IMI", "AAA"], {"I": "iron_ingot", "G": "glass_pane", "M": "minecart", "A": "amethyst_shard"})),
        ("metro_train", shapeless(["@metro_car", "redstone_block"])),
        ("metro_car", shaped(["IGI", "IMI", "CCC"], {"I": "iron_ingot", "G": "glass_pane", "M": "minecart", "C": "copper_ingot"})),
        ("rat_spawn_egg", NONE),
    ]),
]


# ---- writing ----------------------------------------------------------------------------------------------------

def full(name):
    return ("#minecraft:" + name[1:]) if name.startswith("#") else (f"{MODID}:{name[1:]}" if name.startswith("@") else "minecraft:" + name)


def as_json(item, recipe, category):
    result = {"id": f"{MODID}:{item}", "count": recipe.count}
    if recipe.kind == "cut":
        return {"type": "minecraft:stonecutting", "ingredient": full(recipe.items[0]), "result": result}
    if recipe.kind == "shaped":
        return {"type": "minecraft:crafting_shaped", "category": category, "pattern": recipe.rows,
                "key": {k: full(v) for k, v in recipe.key.items()}, "result": result}
    return {"type": "minecraft:crafting_shapeless", "category": category, "ingredients": [full(i) for i in recipe.items],
            "result": result}


def unlock(name, recipe):
    """What puts a recipe in the recipe book: holding the thing it is mostly made of (one of the mod's own, where
    it takes one; else the ingredient it takes most of), as the game's own recipes do. None for a recipe of a kind
    of our own."""
    kind = recipe.get("type", "")
    if kind == "minecraft:crafting_shaped":
        used = [recipe["key"][ch] for row in recipe["pattern"] for ch in row if ch != " "]
    elif kind == "minecraft:crafting_shapeless":
        used = list(recipe["ingredients"])
    elif kind == "minecraft:stonecutting":
        used = [recipe["ingredient"]]
    else:
        return None
    used = [u for u in used if isinstance(u, str)]
    if not used:
        return None
    own = [u for u in used if u.startswith(MODID + ":")]
    key = max(own or used, key=lambda u: (used.count(u), -used.index(u)))
    has = "has_" + key.split(":")[1].replace("/", "_")
    return {"parent": "minecraft:recipes/root",
            "criteria": {has: {"conditions": {"items": [{"items": key}]}, "trigger": "minecraft:inventory_changed"},
                         "has_the_recipe": {"conditions": {"recipe": name}, "trigger": "minecraft:recipe_unlocked"}},
            "requirements": [["has_the_recipe", has]],
            "rewards": {"recipes": [name]}}


# ---- checking ---------------------------------------------------------------------------------------------------

def game():
    """The game's items, item tags and crafting recipes, from the jar of the game's own files that the build keeps
    (NeoForge's jar beside it re-states some recipes with its shared tags, which take the same plain items and
    more; the game's own are what is checked against); None where the jar is not there."""
    jars = glob.glob(os.path.join(ROOT, "build/moddev/artifacts/*-client-extra*.jar"))
    if not jars:
        # 26.x: the build keeps the game whole in one patched jar, so the game's own from the build's cache
        jars = glob.glob(os.path.expanduser(f"~/.gradle/caches/neoformruntime/artifacts/minecraft_{dialect.PROPERTIES['minecraft_version']}_client.jar"))
    if not jars:
        return None
    items, tags, recipes = set(), {}, {}
    with zipfile.ZipFile(jars[0]) as z:
        for n in z.namelist():
            m = re.fullmatch(r"assets/minecraft/items/(\w+)\.json", n)
            if m:
                items.add("minecraft:" + m.group(1))
            m = re.fullmatch(r"data/minecraft/tags/item/([\w/]+)\.json", n)
            if m:
                tags["#minecraft:" + m.group(1)] = json.loads(z.read(n))["values"]
            m = re.fullmatch(r"data/minecraft/recipe/(\w+)\.json", n)
            if m:
                recipes["minecraft:" + m.group(1)] = json.loads(z.read(n))
    return items, tags, recipes


def spread(entry, tags, seen=()):
    """The items an ingredient stands for."""
    if isinstance(entry, list):
        return set().union(*(spread(e, tags, seen) for e in entry))
    if isinstance(entry, dict):
        entry = entry.get("id") or entry.get("item") or ("#" + entry["tag"] if "tag" in entry else "")
    if entry.startswith("#"):
        if entry in seen or entry not in tags:
            return set()
        return set().union(*(spread(e, tags, seen + (entry,)) for e in tags[entry])) if tags[entry] else set()
    return {entry}


def grid(recipe, tags):
    """A crafting recipe as rows of the items each cell takes (None an empty cell), trimmed; and whether it is
    shaped."""
    kind = recipe.get("type", "")
    if kind == "minecraft:crafting_shaped":
        rows = recipe["pattern"]
        cells = [[None if ch == " " else frozenset(spread(recipe["key"][ch], tags)) for ch in row.ljust(max(map(len, rows)))] for row in rows]
        while cells and all(c is None for c in cells[0]):
            cells = cells[1:]
        while cells and all(c is None for c in cells[-1]):
            cells = cells[:-1]
        while cells and all(r[0] is None for r in cells):
            cells = [r[1:] for r in cells]
        while cells and all(r[-1] is None for r in cells):
            cells = [r[:-1] for r in cells]
        return cells, True
    if kind == "minecraft:crafting_shapeless":
        return [[frozenset(spread(i, tags)) for i in recipe["ingredients"]]], False
    return None, False


def same_grid(a, b):
    """Whether one grid of items could be both recipes (shaped against shaped, a mirror counted)."""
    def fits(x, y):
        return len(x) == len(y) and all(len(r) == len(s) and all((p is None) == (q is None) and (p is None or p & q) for p, q in zip(r, s)) for r, s in zip(x, y))
    return fits(a, b) or fits(a, [r[::-1] for r in b])


def same_heap(a, b):
    """Whether one heap of items could be both (a shapeless recipe against any other): each of the one's
    ingredients paired with a different one of the other's."""
    xs = [c for r in a for c in r if c is not None]
    ys = [c for r in b for c in r if c is not None]
    if len(xs) != len(ys):
        return False
    return any(all(x & y for x, y in zip(xs, perm)) for perm in itertools.permutations(ys)) if len(xs) <= 6 else \
        sorted(map(sorted, xs)) == sorted(map(sorted, ys))


def check(written, known):
    items, tags, vanilla = known
    ours = {f"{MODID}:{i}" for _, lines in CATALOGUE for i, _ in lines}
    bad = []
    grids = {}
    for name, recipe in list(written.items()) + [(n, r) for n, r in vanilla.items()]:
        cells, is_shaped = grid(recipe, tags)
        if cells is not None:
            grids[name] = (cells, is_shaped)
    for name, recipe in written.items():
        used = list(recipe.get("key", {}).values()) + recipe.get("ingredients", []) + ([recipe["ingredient"]] if "ingredient" in recipe else [])
        for u in used:
            if u.startswith("#"):
                if u not in tags:
                    bad.append(f"{name}: no such tag {u}")
            elif u not in items and u not in ours:
                bad.append(f"{name}: no such item {u}")
    names = list(grids)
    for i, a in enumerate(names):
        if a not in written:
            continue
        for b in names:
            if b == a or (b in written and names.index(b) < i):
                continue
            (ga, sa), (gb, sb) = grids[a], grids[b]
            if (sa and sb and same_grid(ga, gb)) or ((not sa or not sb) and same_heap(ga, gb)):
                bad.append(f"{a} and {b} can be laid on the same grid")
    return bad


def main():
    order, written, kept, beside = [], {}, [], []
    for section, lines in CATALOGUE:
        for item, recipe in lines:
            order.append(item)
            if recipe == KEPT:
                kept.append(item)
            elif recipe != NONE:
                written[f"{MODID}:{item}"] = as_json(item, recipe, "building" if section in (
                    "Concrete, stone and tile", "Metal and panels", "Glass", "Streets", "Trusses, ladders and fire escapes",
                    "Fences and gates") else "misc")
                for n, (source, count) in enumerate(recipe.cuts):
                    written[f"{MODID}:{item}_from_stonecutting" + ("" if n == 0 else str(n + 1))] = {
                        "type": "minecraft:stonecutting", "ingredient": full(source), "result": {"id": f"{MODID}:{item}", "count": count}}
    have = sorted(f[:-5] for f in os.listdir(os.path.join(ASSETS, "items")))
    problems = [f"{i} is in the table {order.count(i)} times" for i in sorted(set(order)) if order.count(i) > 1]
    problems += [f"{i} is an item of the mod and not in the table" for i in have if i not in order]
    problems += [f"{i} is in the table and is no item of the mod" for i in order if i not in have]
    recipe_dir = os.path.join(DATA, "recipe")
    for item in kept:
        path = os.path.join(recipe_dir, item + ".json")
        if not os.path.exists(path):
            problems.append(f"{item} is marked as having its recipe written elsewhere, and has none")
        else:
            written_elsewhere = json.load(open(path))
            if written_elsewhere.get("type", "").startswith("minecraft:"):
                written[f"{MODID}:{item}"] = written_elsewhere  # checked with the rest, written by its own script
        # and any more its script wrote beside it (<item>_<something>.json: a hover car and a dye)
        for more in sorted(glob.glob(os.path.join(recipe_dir, item + "_*.json"))):
            stem = os.path.basename(more)[:-5]
            if stem in order or "_from_stonecutting" in stem or f"{MODID}:{stem}" in written:
                continue
            written[f"{MODID}:{stem}"] = json.load(open(more))
            beside.append(stem)
    known = game()
    if known:
        problems += check(written, known)
    else:
        print("catalogue: the game's jars are not built here (build/moddev/artifacts): recipes written unchecked")
    if problems:
        sys.exit("catalogue: " + "\n           ".join(problems))
    count = 0
    for name, recipe in written.items():
        item = name.split(":")[1]
        if item in kept or item in beside:
            continue
        with open(os.path.join(recipe_dir, item + ".json"), "w") as f:
            json.dump(recipe, f, indent=2)
            f.write("\n")
        count += 1
    # the recipe book: every recipe, the ones other scripts write too, is unlocked by holding what it is made of
    unlock_dir = os.path.join(DATA, "advancement/recipes")
    os.makedirs(unlock_dir, exist_ok=True)
    wanted = set()
    for name, recipe in written.items():
        found = unlock(name, recipe)
        if found:
            wanted.add(name.split(":")[1] + ".json")
            with open(os.path.join(unlock_dir, name.split(":")[1] + ".json"), "w") as f:
                json.dump(found, f, indent=2)
                f.write("\n")
    for stale in set(os.listdir(unlock_dir)) - wanted:
        os.remove(os.path.join(unlock_dir, stale))
    lines = ['package com.sablednah.cityworldcyberpunk;', '', 'import java.util.List;', '',
             '/**', ' * GENERATED by scripts/catalogue.py: do not edit. The mod\'s items in the order of the creative tab, section by',
             ' * section (the sections are the table\'s, in scripts/catalogue.py).', ' */', 'public final class CyberOrder {', '',
             '    private CyberOrder() {', '    }', '', '    public static final List<String> ITEMS = List.of(']
    body = []
    for section, entries in CATALOGUE:
        body.append(f'            // {section}')
        body += [f'            "{item}",' for item, _ in entries]
    body[-1] = body[-1].rstrip(',')
    lines += body + ['    );', '}', '']
    open(JAVA, "w").write("\n".join(lines))
    print(f"catalogue: {len(order)} items in {len(CATALOGUE)} sections; {count} recipes written, {len(kept) + len(beside)} kept, {len(wanted)} unlocks, "
          + ("checked against the game's" if known else "unchecked"))


if __name__ == "__main__":
    main()
