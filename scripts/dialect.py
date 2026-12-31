#!/usr/bin/env python3
"""What the generated files say differently on this Minecraft line. The generators' tables stay in the form of `main`
(1.21.11) on every line, so one table serves them all and a change to one is carried by a merge; the generators call this at
their end, and it goes over what was written and puts it in the form this line's game reads. Which line and which mod that
is, it reads from gradle.properties: CityWorld: City Kit and CityWorld: Cyberpunk have THE SAME FILE, on every line (change
it in one and copy it). Run by itself it does the same over what is on disk, and a second run changes nothing:

    python3 scripts/dialect.py

26.1 and later:
- a model's "render_type" is read no longer: the game looks at the pixels of each face, and one partly clear pixel makes the
  whole face a blended one. A picture that a "cutout" model draws has its partly clear pixels settled here as the cutout
  settles them on 1.21.11 (under half: gone, else whole), so the graffiti looks as it does there. ("render_type" itself is
  left in the files: nothing minds it.)
- the resource pack inside the jar (steady lights) names this line's pack format.

26.3 (each read from the game's own files and codecs):
- loot tables: a pool's, an entry's and a function's "conditions" list is one "condition" (several: all_of with "terms");
  "functions" is "modifier"; a condition or a function names itself by "type"; block_state_property {block, properties} is
  match_block {blocks, state}. The old names are not an error there: they are not read, and the table drops everything.
- a villager trade's "given_item_modifiers" list is one "given_item_modifier", in the same form.
- recipe unlocks: the recipe_unlocked trigger's condition is "recipes" (it was "recipe").
- a model element's "shade": false is no longer read; the game's own models say "shade_direction_override": "up" where they
  said it (lit as a face that looks up is: fully).
- the generated Java: PushReaction.DESTROY is POPPED, and isViewBlocking's test is given a box as well.
- what blocks motion (rain and heightmaps, water and lava, suffocation, what a mob may teleport to) is not worked out from a
  block's shape any more: it is the tag #minecraft:blocks_motion_no_leaves, and what water carries off is
  #minecraft:washed_away_by_fluids, both of vanilla's blocks alone. Without ours in them it rains through every roof of
  them and water runs through their walls. scripts/blocks_motion.json has every block of the mod under what 26.2's own code
  (BlockState.blocksMotion, FlowingFluid.canHoldAnyFluid) says of it, asked state by state; the same question asked of
  vanilla's 1,196 blocks gives 26.3's tags, signs apart. A tag holds a block and not a state: one whose states differ
  ("by_state": how many of them block) is where most of its states are, and at a half, where its default is.
  A NEW block has to be put in that file: this stops with an error for one that is not.
"""
import json
import os
import re
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
# the resource pack format of each line (version.json in the game's jar: pack_version.resource_major)
PACK_FORMAT = {(26, 1): 84, (26, 2): 88, (26, 3): 97}
PROPERTIES = dict(re.findall(r"^(\w+)=(.*?)\s*$", open(os.path.join(ROOT, "gradle.properties"), encoding="utf-8").read(), re.M))
MODID = PROPERTIES["mod_id"]
# this line's Minecraft version as numbers, its first two: (26, 1), (1, 21)
LINE = tuple(int(n) for n in PROPERTIES["minecraft_version"].split(".")[:2])


# ---- 26.3 --------------------------------------------------------------------------------------------------------

def loot(o):
    if isinstance(o, list):
        return [loot(v) for v in o]
    if not isinstance(o, dict):
        return o
    out = {}
    for k, v in o.items():
        if k == "conditions":
            terms = [loot(c) for c in v]
            if terms:
                out["condition"] = terms[0] if len(terms) == 1 else {"type": "minecraft:all_of", "terms": terms}
        elif k == "functions":
            mods = [loot(f) for f in v]
            if mods:
                out["modifier"] = mods[0] if len(mods) == 1 else mods
        elif k in ("condition", "function") and isinstance(v, str):
            out["type"] = v
        else:
            out[k] = loot(v)
    if out.get("type") == "minecraft:block_state_property":
        out = {"type": "minecraft:match_block", "blocks": out["block"], "state": out.get("properties", {})}
    return out


def trade(o):
    if "given_item_modifiers" not in o:
        return o
    mods = [loot(f) for f in o["given_item_modifiers"]]
    o = {k: v for k, v in o.items() if k != "given_item_modifiers"}
    if mods:
        o["given_item_modifier"] = mods[0] if len(mods) == 1 else mods
    return o


def unlock(o):
    for criterion in o.get("criteria", {}).values():
        if criterion["trigger"] == "minecraft:recipe_unlocked" and "recipe" in criterion["conditions"]:
            criterion["conditions"] = {"recipes" if k == "recipe" else k: v for k, v in criterion["conditions"].items()}
    return o


def shade(o):
    for element in o.get("elements", []):
        if element.pop("shade", None) is False:
            element["shade_direction_override"] = "up"
    return o


def java(text):
    text = text.replace("PushReaction.DESTROY", "PushReaction.POPPED")
    return re.sub(r"isViewBlocking\(\((\w+), (\w+), (\w+)\) ->", r"isViewBlocking((\1, \2, \3, box) ->", text)


# ---- the files ---------------------------------------------------------------------------------------------------

def files(folder, end=".json"):
    for where, _, names in os.walk(folder):
        for name in sorted(names):
            if name.endswith(end):
                yield os.path.join(where, name)


def rewrite(path, change):
    """Puts one JSON file through a change, and writes it only where that changed it."""
    text = open(path, encoding="utf-8").read()
    new = change(json.loads(text))
    if new == json.loads(text):
        return 0
    with open(path, "w", encoding="utf-8") as f:
        json.dump(new, f, indent=2)
        f.write("\n" if text.endswith("\n") else "")
    return 1


def settle_cutouts(assets):
    """The pictures of ours that a cutout model draws: no pixel of them partly clear."""
    from PIL import Image
    cut, blended = set(), set()
    for path in files(os.path.join(assets, "models")):
        m = json.load(open(path, encoding="utf-8"))
        kind = m.get("render_type", "").split(":")[-1]
        if kind in ("cutout", "translucent"):
            (cut if kind == "cutout" else blended).update(v for v in m.get("textures", {}).values() if v.startswith(MODID + ":"))
    done = 0
    for name in sorted(cut):
        path = os.path.join(assets, "textures", name.split(":")[1] + ".png")
        image = Image.open(path)
        if image.mode not in ("RGBA", "LA", "P"):
            continue
        image = image.convert("RGBA")
        clear = image.getchannel("A")
        if not any(clear.histogram()[1:255]):
            continue
        if name in blended:
            raise SystemExit(f"dialect: {name} is drawn both cut out and see-through")
        image.putalpha(clear.point(lambda a: 255 if a >= 128 else 0))
        image.save(path)
        done += 1
    return done


def motion(root, res):
    """The two tags of scripts/blocks_motion.json. (No generator writes either.)"""
    says = json.load(open(os.path.join(root, "scripts/blocks_motion.json"), encoding="utf-8"))
    ours = {name[:-5] for name in os.listdir(os.path.join(res, "assets", MODID, "blockstates"))}
    listed = says["moves"] + says["washed"] + says["neither"]
    if set(listed) != ours or len(listed) != len(ours):
        raise SystemExit(f"dialect: scripts/blocks_motion.json lacks {sorted(ours - set(listed))}, has too many of "
                         f"{sorted(set(listed) - ours) + sorted({b for b in listed if listed.count(b) > 1})}")
    for tag, blocks in (("blocks_motion_no_leaves", says["moves"]), ("washed_away_by_fluids", says["washed"])):
        path = os.path.join(res, "data/minecraft/tags/block", tag + ".json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump({"replace": False, "values": [f"{MODID}:{b}" for b in blocks]}, f, indent=2)
            f.write("\n")
    return len(says["moves"]) + len(says["washed"])


def port_tree(root=ROOT):
    res = os.path.join(root, "src/main/resources")
    assets, data = os.path.join(res, "assets", MODID), os.path.join(res, "data")
    spaces = [os.path.join(data, space) for space in sorted(os.listdir(data))]
    done = {}
    if LINE >= (26, 1):
        done["pictures settled"] = settle_cutouts(assets)
        done["pack format"] = rewrite(os.path.join(res, "resourcepacks/steady_lights/pack.mcmeta"), lambda o: {
            "pack": dict(o["pack"], min_format=PACK_FORMAT[LINE], max_format=PACK_FORMAT[LINE])})
    if LINE >= (26, 3):
        done["loot tables"] = sum(rewrite(p, loot) for space in spaces for p in files(os.path.join(space, "loot_table")))
        done["villager trades"] = sum(rewrite(p, trade) for space in spaces for p in files(os.path.join(space, "villager_trade")))
        done["recipe unlocks"] = sum(rewrite(p, unlock) for space in spaces for p in files(os.path.join(space, "advancement")))
        done["models"] = sum(rewrite(p, shade) for p in files(os.path.join(assets, "models")))
        done["blocks in the motion tags"] = motion(root, res)
        done["java"] = 0
        for path in files(os.path.join(root, "src/main/java"), ".java"):
            text = open(path, encoding="utf-8").read()
            if "GENERATED by scripts/" in text and java(text) != text:
                done["java"] += 1
                open(path, "w", encoding="utf-8").write(java(text))
    print(f"dialect: Minecraft {PROPERTIES['minecraft_version']}: " + (", ".join(f"{n} {what}" for what, n in done.items()) or "as main"))


if __name__ == "__main__":
    sys.exit(port_tree())
