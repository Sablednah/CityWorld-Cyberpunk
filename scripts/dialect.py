#!/usr/bin/env python3
"""What the generated files say differently on this Minecraft line. The generators' tables stay in the form of `main`
(1.21.11) on every line, so one table serves them all and a change to one is carried by a merge; the generators call this
at their end, and it goes over what was written and puts it in the form this line's game reads. Which line and which mod
that is, it reads from gradle.properties: CityWorld: City Kit and CityWorld: Cyberpunk have THE SAME FILE, on both lines
(change it in one and copy it). Run by itself it does the same over what is on disk, and a second run changes nothing:

    python3 scripts/dialect.py
    python3 scripts/dialect.py --from <a checkout of main>   first takes every generated file from there (a change made
                                                             on main, carried here without running the generators)

1.21.1 and older:
- an item's definition (assets/<ns>/items/<id>.json, 1.21.4 and later) is the item model models/item/<id>.json: the model
  it names as a parent, or two of them drawn together (the wrecks and parked vehicles, their glass see-through) as the
  loader's "composite". A definition's fixed tint is the Java's to give (client/ChemicalLooks, the chemicals' buckets). One
  that picks a model by what the item carries (a hover car's paint) wears its fallback, always.
- a model element may turn about one axis, by 22.5 or 45 degrees: the car shells' (models/block/car) are turned freely.
  Those models keep their boxes under "turned_elements" and are read by the mod's own model loader (client/TurnedModel),
  which turns them as 1.21.11 does. Every other model is in the game's own steps already.
- an element's "light_emission" is the loader's "neoforge_data" ("forge_data" on 1.20.1).
- a multipart blockstate is read the same, but baked once PER BLOCK STATE, every part each time (1.21.4 and later: once).
  Past MULTIPART_LIMIT state-part bakes it becomes variants, each state naming whole models: a loader's composite of the parts
  that state draws, each with its own render type and glow (models/block/_mp/). Cyberpunk's neon signs (6,144 states of 400
  parts, eight of them) ran a client out of memory at 6.7 GB on 2026-12-05; none of the kit's is over the limit.
- a recipe's ingredient is {"item"} or {"tag"}.
- a painting has no title or author in its file: they are lines of the language file.
- a villager's title is the villager's own key and the profession's whole id.
- pale oak (1.21.4) is not in the game, nor are the kit's eight stairs and rails made of it: ABSENT. The iron chain has its
  name from before the copper ones: OLDER_NAMES.
- a mob that does not drown is one in the tag can_breathe_under_water (1.21.1).
- the resource pack inside the jar (steady lights) names this line's pack format.
- the generated Java: the registers of compat/Registers, the old names of a few of the game's things.

1.20.1 (MinecraftForge) besides:
- a datapack's folders have their old names (recipes, advancements, loot_tables, structures, tags/blocks ...).
- a recipe's result is {"item"}, a stonecutting one its name with "count" beside it; an advancement's items are a list.
- there are no data components: what a recipe's result or a loot table gives an item is in its tag, where the Java keeps the
  same thing (COMPONENT_TAG).
- the loader's conditions and common tags are Forge's (forge:conditions; forge:glass for c:glass_blocks).
- a painting is no data at all: it is registered in code (KitPaintings.java or CyberPaintings.java, written here).
- the generated Java says Forge's names, and this line's order of a door's and a gate's arguments.
"""
import itertools
import json
import os
import re
import shutil
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
PROPERTIES = dict(re.findall(r"^(\w+)=(.*?)\s*$", open(os.path.join(ROOT, "gradle.properties"), encoding="utf-8").read(), re.M))
MODID = PROPERTIES["mod_id"]
JAVA = "com.sablednah." + MODID.replace("_", "")
PACKAGE = "src/main/java/" + JAVA.replace(".", "/")
RESOURCES = "src/main/resources"
# the resource pack format of each line
PACK_FORMAT = {(1, 21, 1): 34, (1, 20, 1): 15}
# What the two mods call the same thing, and the Java each one's generators write (1.20.1 has one more, the paintings,
# written here); "swims": the mobs that do not drown.
MOD = {
    "cityworld_citykit": {
        "main": "CityKitMod", "blocks": "KitBlocks", "options": "KitOptions", "paintings": "KitPaintings", "swims": ("car", "van"),
        "java": ("KitBlocks.java", "client/CarMeshes.java", "client/TrainMeshes.java", "client/ChemicalLooks.java",
                 "fluid/Chemicals.java", "entity/TrainSizes.java", "entity/VanPaints.java")},
    "cityworld_cyberpunk": {
        "main": "CyberpunkMod", "blocks": "CyberBlocks", "options": "ServerOptions", "paintings": "CyberPaintings", "swims": ("hover_car",),
        "java": ("CyberBlocks.java", "CyberOrder.java", "RoomBlocks.java", "client/RailTrainMeshes.java", "client/ChemicalLooks.java",
                 "fluid/Chemicals.java", "entity/RailTrainSizes.java")},
}[MODID]
GENERATED_JAVA = MOD["java"]
# blocks of a thing the game does not have yet on 1.21.1 and older
ABSENT = "pale_oak_"
# the game's things that had another name here
OLDER_NAMES = {"minecraft:iron_chain": "minecraft:chain"}
# 1.20.1: a data component, and where in an item's tag the Java keeps the same thing
COMPONENT_TAG = {f"{MODID}:shown": "BlockEntityTag.shown",  # the block a hologram shows
                 "minecraft:entity_data": "EntityTag"}      # a hover car's design and paint
# how many times a multipart's parts may be baked (its states times its parts) before it is written out as variants
MULTIPART_LIMIT = 100_000
CAR_MODELS = f"assets/{MODID}/models/block/car/"
TURNED = f"{MODID}:turned"
# a datapack's folders as 1.20.1 names them, and Forge's names for the common tags the kit's blocks are in
OLD_FOLDERS = (("recipe", "recipes"), ("advancement", "advancements"), ("loot_table", "loot_tables"), ("structure", "structures"),
               ("tags/block", "tags/blocks"), ("tags/item", "tags/items"), ("tags/entity_type", "tags/entity_types"),
               ("tags/fluid", "tags/fluids"))
FORGE_TAGS = {"glass_blocks": "glass", "glass_panes": "glass_panes", "sands": "sand"}


def line(root):
    """This line's Minecraft version as numbers: (1, 21, 1)."""
    text = open(os.path.join(root, "gradle.properties"), encoding="utf-8").read()
    return tuple(int(n) for n in re.search(r"^minecraft_version=([\d.]+)", text, re.M).group(1).split("."))


# ---- models --------------------------------------------------------------------------------------------------------

def loader(version):
    """The mod loader's own name, as its data keys and its model loaders have it."""
    return "neoforge" if version >= (1, 21, 1) else "forge"


def allowed(turn):
    return "axis" in turn and turn.get("angle", 0) in (-45, -22.5, 0, 22.5, 45)


def model(o, version, name):
    """A model: its glow, and a car's freely turned boxes."""
    data = loader(version) + "_data"
    boxes = o.get("elements", o.get("turned_elements", []))
    for box in boxes:
        if "light_emission" in box:
            glow = box.pop("light_emission")
            box[data] = {"block_light": glow, "sky_light": glow}
    if any("rotation" in box and not allowed(box["rotation"]) for box in o.get("elements", [])):
        if not name.startswith(CAR_MODELS):
            raise SystemExit(f"dialect: {name} turns a box as only a car's model may (see client/TurnedModel)")
        o = {("turned_elements" if k == "elements" else k): v for k, v in o.items()}
        o["loader"] = TURNED
    if name.endswith("models/item/glass_door.json"):  # its panes are solid in the hand and in a slot here unless it says so; 1.21.11 needs no word
        o["render_type"] = "minecraft:translucent"
    return o


def item_model(definition, version, name):
    """The item model that does what an item's definition does, or None: the item's own model is there already."""
    if set(definition) != {"model"}:
        raise SystemExit(f"dialect: {name}: an item definition with {sorted(definition)}")
    wears = definition["model"]
    if wears["type"] == "minecraft:model":
        if wears["model"] == f"{MODID}:item/{name}":
            return None
        return {"parent": wears["model"]}
    if wears["type"] == "minecraft:composite":
        parts = [part["model"] for part in wears["models"]]
        return {"parent": parts[0], "loader": loader(version) + ":composite",
                "children": {f"part{i}": {"parent": part} for i, part in enumerate(parts)}}
    if wears["type"] == "minecraft:select" and wears["fallback"]["type"] == "minecraft:model":
        return {"parent": wears["fallback"]["model"]}
    raise SystemExit(f"dialect: {name}: an item definition of type {wears['type']} has no form here yet")


def matches(when, state):
    if "OR" in when:
        return any(matches(one, state) for one in when["OR"])
    if "AND" in when:
        return all(matches(one, state) for one in when["AND"])
    return all(state.get(key) in str(want).split("|") for key, want in when.items())


def named(when, into):
    """The states a multipart's conditions name, by property."""
    for one in when.get("OR", []) + when.get("AND", []):
        named(one, into)
    for key, want in when.items():
        if key not in ("OR", "AND"):
            into.setdefault(key, set()).update(str(want).split("|"))


def multipart(o, version, block, folder):
    """A multipart that would be baked too many times, as variants over composite models written into that folder; else as it is."""
    if "multipart" not in o:
        return o
    parts, states = o["multipart"], {}
    for part in parts:
        named(part.get("when", {}), states)
    for values in states.values():
        if values <= {"true", "false"}:
            values.update(("true", "false"))
    keys, bakes = sorted(states), len(parts)
    for key in keys:
        bakes *= len(states[key])
    if bakes < MULTIPART_LIMIT:
        return o
    parts = [(p.get("when", {}), p["apply"] if isinstance(p["apply"], list) else [p["apply"]]) for p in parts]
    # A part may have versions, one of them picked by the place it stands at; every part of a block is given the same luck
    # there, so the parts that have versions wear the same one of them. The variants pick between whole blocks.
    versions = max(len(worn) for _, worn in parts)
    if {len(worn) for _, worn in parts} - {1, versions} or any("weight" in a for _, worn in parts for a in worn):
        raise SystemExit(f"dialect: {block} is baked {bakes} times, and its parts' versions do not go together")
    made, variants = {}, {}
    for values in itertools.product(*(sorted(states[k]) for k in keys)):
        state, whole = dict(zip(keys, values)), []
        for version_of in range(versions):
            drawn = [worn[version_of % len(worn)] for when, worn in parts if matches(when, state)]
            turns = {(a.get("x", 0), a.get("y", 0), a.get("uvlock", False)) for a in drawn}
            if len(turns) != 1:
                raise SystemExit(f"dialect: {block} is baked {bakes} times, and {state} draws nothing or turns its parts each its own way")
            x, y, uvlock = turns.pop()
            models = tuple(a["model"] for a in drawn)
            if len(models) > 1:
                made.setdefault(models, f"{MODID}:block/_mp/{block}/{len(made)}")
            one = {"model": made.get(models, models[0]), **({"x": x} if x else {}), **({"y": y} if y else {}),
                   **({"uvlock": True} if uvlock else {})}
            if one not in whole:
                whole.append(one)
        variants[",".join(f"{k}={v}" for k, v in state.items())] = whole if len(whole) > 1 else whole[0]
    shutil.rmtree(folder, ignore_errors=True)
    os.makedirs(folder)
    for models, name in made.items():
        with open(os.path.join(folder, name.rsplit("/", 1)[1] + ".json"), "w", encoding="utf-8") as f:
            # (the first part is the parent for its textures: the composite's particle is that one's)
            json.dump({"parent": models[0], "loader": loader(version) + ":composite",
                       "children": {f"p{i}": {"parent": m} for i, m in enumerate(models)}}, f, separators=(",", ":"))
    return {"variants": variants}


# ---- data ----------------------------------------------------------------------------------------------------------

def ingredient(v):
    if isinstance(v, list):
        return [ingredient(one) for one in v]
    if isinstance(v, str):
        return {"tag": v[1:]} if v.startswith("#") else {"item": v}
    return v


def tag_of(components):
    """1.20.1: components as the item's tag."""
    out = {}
    for name, value in components.items():
        if name not in COMPONENT_TAG:
            raise SystemExit(f"dialect: the component {name} has no place in an item's tag yet (COMPONENT_TAG)")
        *way, last = COMPONENT_TAG[name].split(".")
        at = out
        for step in way:
            at = at.setdefault(step, {})
        at[last] = value
    return out


def loot(o):
    """1.20.1: a loot table's functions that give an item its components."""
    if isinstance(o, list):
        return [loot(v) for v in o]
    if not isinstance(o, dict):
        return o
    o = {k: loot(v) for k, v in o.items()}
    if o.get("function") == "minecraft:copy_components":
        # (the block entity saves the thing under its own last name)
        o = {"function": "minecraft:copy_nbt", "source": "block_entity", "ops": [
            {"source": COMPONENT_TAG[one].split(".")[-1], "target": COMPONENT_TAG[one], "op": "replace"} for one in o["include"]]}
    elif o.get("function") == "minecraft:set_components":
        o = {"function": "minecraft:set_nbt", "tag": json.dumps(tag_of(o["components"]))}
    return o


def recipe(o, version):
    if "key" in o:
        o["key"] = {k: ingredient(v) for k, v in o["key"].items()}
    if "ingredients" in o:
        o["ingredients"] = [ingredient(v) for v in o["ingredients"]]
    if "ingredient" in o:
        o["ingredient"] = ingredient(o["ingredient"])
    if version < (1, 21) and isinstance(o.get("result"), dict) and "id" in o["result"]:
        made = o["result"]
        if set(made) - {"id", "count", "components"} or "components" in made and o["type"] == "minecraft:stonecutting":
            raise SystemExit(f"dialect: a recipe's result with {sorted(made)} has no form here yet")
        if o["type"] == "minecraft:stonecutting":
            o["result"], o["count"] = made["id"], made.get("count", 1)
        elif o["type"] in ("minecraft:crafting_shaped", "minecraft:crafting_shapeless"):
            o["result"] = {"item": made["id"], **({"count": made["count"]} if "count" in made else {}),
                           **({"nbt": tag_of(made["components"])} if "components" in made else {})}
        else:
            raise SystemExit(f"dialect: a recipe of type {o['type']} has no form here yet")
    return o


def advancement(o):
    """1.20.1: what an item must be is a list of items, or one tag."""
    for one in o["criteria"].values():
        for wanted in one.get("conditions", {}).get("items", []):
            items = wanted.get("items")
            if isinstance(items, str):
                if items.startswith("#"):
                    del wanted["items"]
                    wanted["tag"] = items[1:]
                else:
                    wanted["items"] = [items]
    return o


def conditions(o):
    """1.20.1: the loader's conditions on a file are Forge's."""
    if isinstance(o, dict):
        return {k.replace("neoforge:conditions", "forge:conditions"): conditions(v) for k, v in o.items()}
    if isinstance(o, list):
        return [conditions(v) for v in o]
    return o.replace("neoforge:", "forge:") if isinstance(o, str) and o in ("neoforge:not", "neoforge:mod_loaded") else o


def old_folders(data):
    """1.20.1: the datapack's folders by their old names, and the common tags under Forge's."""
    moved = 0
    for space in sorted(os.listdir(data)):
        for new, old in OLD_FOLDERS:
            was, now = os.path.join(data, space, new), os.path.join(data, space, old)
            if os.path.isdir(was):
                # (a generator run again over what was put in this line's form before: what it wrote stands)
                for path in list(files(was, "")):
                    there = os.path.join(now, os.path.relpath(path, was))
                    os.makedirs(os.path.dirname(there), exist_ok=True)
                    os.replace(path, there)
                shutil.rmtree(was)
                moved += 1
    common = os.path.join(data, "c/tags")
    if os.path.isdir(common):
        for path in list(files(common)):
            kind, name = os.path.split(os.path.relpath(path, common))
            put(os.path.join(data, "forge/tags", kind, FORGE_TAGS[name[:-5]] + ".json"), json.load(open(path, encoding="utf-8")))
        shutil.rmtree(os.path.join(data, "c"))
    return moved


def paintings(root, data):
    """1.20.1: the paintings registered in code, from the files the later lines read (which go)."""
    folder = os.path.join(data, MODID, "painting_variant")
    if not os.path.isdir(folder):
        return 0
    sizes = {os.path.basename(p)[:-5]: json.load(open(p, encoding="utf-8")) for p in files(folder)}
    for name, o in sizes.items():
        if o["asset_id"] != f"{MODID}:{name}":
            raise SystemExit(f"dialect: the painting {name} shows another's picture ({o['asset_id']}): not to be had here")
    lines = "".join(f'        PAINTINGS.register("{name}", () -> new PaintingVariant({o["width"] * 16}, {o["height"] * 16}));\n'
                    for name, o in sorted(sizes.items()))
    with open(os.path.join(root, PACKAGE, MOD["paintings"] + ".java"), "w", encoding="utf-8") as f:
        f.write(f"""package {JAVA};

import {JAVA}.compat.DeferredRegister;

import net.minecraft.core.registries.Registries;
import net.minecraft.world.entity.decoration.PaintingVariant;

/** GENERATED by scripts/dialect.py: do not edit. The mod's paintings (1.20.1 registers them in code; later lines read data). */
public final class {MOD["paintings"]} {{

    private {MOD["paintings"]}() {{
    }}

    public static final DeferredRegister<PaintingVariant> PAINTINGS =
            DeferredRegister.create(Registries.PAINTING_VARIANT, {MOD["main"]}.MODID);

    static {{
{lines}    }}
}}
""")
    shutil.rmtree(folder)
    return len(sizes)


def without_absent(o):
    """A tag without the blocks that are not on this line."""
    o["values"] = [v for v in o["values"] if ABSENT not in (v if isinstance(v, str) else v["id"])]
    return o


# ---- the generated Java ----------------------------------------------------------------------------------------------

def java(text, name, version):
    if version < (1, 21) and ("net.minecraftforge." in text or JAVA + ".compat.Deferred" in text):
        return text  # (in this line's words already)
    text = re.sub(r"\bIdentifier\b", "ResourceLocation", text)
    text = text.replace(".noCollision()", ".noCollission()").replace(".useBlockDescriptionPrefix()", "")
    if name == MOD["blocks"] + ".java":
        for kind, has in (("Blocks", "BLOCKS"), ("Items", "ITEMS")):
            text = text.replace(f"DeferredRegister.{kind} {has} = DeferredRegister.create{kind}(",
                                f"{JAVA}.compat.Registers.{kind} {has} =\n"
                                f"            new {JAVA}.compat.Registers.{kind}(")
        text = text.replace("import net.neoforged.neoforge.registries.DeferredRegister;\n", "")
        text = re.sub(rf'^        add\("{ABSENT}.*(?:\n                .*)*\n', "", text, flags=re.M)
    if name == "client/ChemicalLooks.java":
        text = chemical_looks(text)
    return forge(text, name) if version < (1, 21) else text


def swap(text, name, pairs):
    for old, new in pairs:
        if old not in text:
            raise SystemExit(f"dialect: {name} has changed, no place for: {old.strip()[:70]}")
        text = text.replace(old, new)
    return text


def forge(text, name):
    """1.20.1: MinecraftForge's names for NeoForge's, and what this older game calls otherwise."""
    for old, new in (("net.neoforged.neoforge.registries.Deferred", JAVA + ".compat.Deferred"),
                     ("net.neoforged.neoforge.fluids.BaseFlowingFluid", "net.minecraftforge.fluids.ForgeFlowingFluid"),
                     ("BaseFlowingFluid", "ForgeFlowingFluid"), ("net.neoforged.bus.api", "net.minecraftforge.eventbus.api"),
                     ("net.neoforged.neoforge.", "net.minecraftforge."), ("net.neoforged.fml.", "net.minecraftforge.fml."),
                     ("ResourceLocation.fromNamespaceAndPath(", "new ResourceLocation(")):
        text = text.replace(old, new)
    # (a listener by its event's class: Forge's bus wants its priority said too)
    text = re.sub(r"\.addListener\(([\w.]+)\.class,", r".addListener(EventPriority.NORMAL, false, \1.class,", text)
    if "EventPriority.NORMAL" in text and "eventbus.api.EventPriority;" not in text:
        text = text.replace("import net.minecraftforge.eventbus.api.IEventBus;\n",
                            "import net.minecraftforge.eventbus.api.EventPriority;\nimport net.minecraftforge.eventbus.api.IEventBus;\n")
    if name in (MOD["blocks"] + ".java", "RoomBlocks.java"):
        text = re.sub(r"new (DoorBlock|FenceGateBlock)\(([\w.]+), p\)", r"new \1(p, \2)", text)
        text = text.replace("TransparentBlock", "GlassBlock")
        # (no copper doors here: a set of the mod's own)
        text = text.replace("BlockSetType.COPPER", JAVA + ".compat.Doors.GLASS")
    if name == "fluid/Chemicals.java":
        text = swap(text, name, (
            ("import net.minecraft.core.dispenser.BlockSource;\n", "import net.minecraft.core.BlockSource;\n"),
            ("import net.minecraftforge.registries.NeoForgeRegistries;\n", "import net.minecraftforge.registries.ForgeRegistries;\n"),
            ("NeoForgeRegistries.Keys.FLUID_TYPES", "ForgeRegistries.Keys.FLUID_TYPES"),
            ("                .sound(SoundActions.BUCKET_EMPTY, SoundEvents.BUCKET_EMPTY)));\n",
             "                .sound(SoundActions.BUCKET_EMPTY, SoundEvents.BUCKET_EMPTY)) {\n"
             "            // 1.20.1: a fluid's kind is asked for its own looks, on a client only (no event for it)\n"
             "            @Override\n"
             "            public void initializeClient(\n"
             "                    java.util.function.Consumer<net.minecraftforge.client.extensions.common.IClientFluidTypeExtensions> looks) {\n"
             f"                looks.accept(new {JAVA}.client.ChemicalLooks(tint));\n"
             "            }\n"
             "        });\n"),
            ("        var type = TYPES.register(id,", "        DeferredHolder<FluidType, FluidType> type = TYPES.register(id,"),
            ("new LiquidBlock(made.still.get(), p)", "new LiquidBlock(made.still, p)"),
            ("new BucketItem(made.still.get(), p)", "new BucketItem(made.still, p)"),
            ("source.pos().relative(source.state().getValue(", "source.getPos().relative(source.getBlockState().getValue("),
            ("bucket.emptyContents(null, source.level(), before, null, stack)",
             "bucket.emptyContents(null, source.getLevel(), before, null, stack)"),
            ("? consumeWithRemainder(source, stack, new ItemStack(Items.BUCKET))",
             "? new ItemStack(Items.BUCKET) // (as the game's own do here: a full one never stacks)"),
            (f"return Math.clamp(8 / {MOD['options']}.chemicalFlowLoss(), 1, 4);",
             f"return net.minecraft.util.Mth.clamp(8 / {MOD['options']}.chemicalFlowLoss(), 1, 4);")))
    if name == "client/ChemicalLooks.java":
        text = swap(text, name, (
            ("import net.minecraftforge.client.extensions.common.IClientFluidTypeExtensions;\n"
             "import net.minecraftforge.client.extensions.common.RegisterClientExtensionsEvent;\n",
             "import net.minecraftforge.client.extensions.common.IClientFluidTypeExtensions; // (1.20.1: fluid/Chemicals gives it)\n"),
            ("    private ChemicalLooks(int tint) {", "    public ChemicalLooks(int tint) {"),
            ("    public static void init(IEventBus modEventBus) {\n"
             "        modEventBus.addListener(EventPriority.NORMAL, false, RegisterClientExtensionsEvent.class, event -> Chemicals.ALL\n"
             "                .forEach(one -> event.registerFluidType(new ChemicalLooks(one.tint()), one.type().get())));\n",
             "    public static void init(IEventBus modEventBus) {\n        // (1.20.1:"
             " which looks a fluid has is its kind's to say, in fluid/Chemicals)\n")))
    return text


def chemical_looks(text):
    """The murk by this line's calls, the liquid's own pass, and the tint a bucket's definition has on later lines."""
    for old, new in (
            ("import org.joml.Vector4f;\nimport org.jspecify.annotations.Nullable;\n", "import org.joml.Vector3f;\n"),
            (f"import {JAVA}.{MOD['main']};\n",
             "import com.mojang.blaze3d.shaders.FogShape;\nimport com.mojang.blaze3d.systems.RenderSystem;\n"
             f"import {JAVA}.{MOD['main']};\n"),
            ("import net.minecraft.client.renderer.ItemBlockRenderTypes;\n"
             "import net.minecraft.client.renderer.chunk.ChunkSectionLayer;\n"
             "import net.minecraft.client.renderer.fog.FogData;\n"
             "import net.minecraft.client.renderer.fog.environment.FogEnvironment;\n",
             "import net.minecraft.client.renderer.FogRenderer;\n"
             "import net.minecraft.client.renderer.ItemBlockRenderTypes;\n"
             "import net.minecraft.client.renderer.RenderType;\n"),
            ("import net.neoforged.neoforge.client.extensions.common.IClientFluidTypeExtensions;\n",
             "import net.neoforged.neoforge.client.event.RegisterColorHandlersEvent;\n"
             "import net.neoforged.neoforge.client.extensions.common.IClientFluidTypeExtensions;\n"),
            ("ChunkSectionLayer.TRANSLUCENT", "RenderType.translucent()"),
            ("        })));\n    }\n",
             "        })));\n"
             "        // 1.21.1: what is in a bucket is tinted here (on later lines the item's own definition says it)\n"
             "        modEventBus.addListener(RegisterColorHandlersEvent.Item.class, event -> Chemicals.ALL.forEach(one -> event\n"
             "                .register((stack, layer) -> layer == 1 ? 0xFF000000 | one.tint() : 0xFFFFFFFF, one.bucket().get())));\n"
             "    }\n"),
            ("    public Vector4f modifyFogColor(", "    public Vector3f modifyFogColor("),
            ("            Vector4f fluidFogColor) {", "            Vector3f fluidFogColor) {"),
            ("        return new Vector4f((tint", "        return new Vector3f((tint"),
            ("(tint & 255) / 255.0F * MURK, 1.0F);", "(tint & 255) / 255.0F * MURK);"),
            ("    public void modifyFogRender(Camera camera, @Nullable FogEnvironment environment, float renderDistance, float partialTick, "
             "FogData fog) {",
             "    public void modifyFogRender(Camera camera, FogRenderer.FogMode mode, float renderDistance, float partialTick,\n"
             "            float nearDistance, float farDistance, FogShape shape) {"),
            ("        fog.environmentalStart = 0.0F;\n        fog.environmentalEnd = sight;\n        fog.skyEnd = sight;\n"
             "        fog.cloudEnd = sight;\n",
             "        RenderSystem.setShaderFogStart(0.0F);\n        RenderSystem.setShaderFogEnd(sight);\n")):
        if new in text:
            continue  # (done already: some of the new hold the old within them)
        if old in text:
            text = text.replace(old, new)
        else:
            raise SystemExit(f"dialect: ChemicalLooks.java has changed, no place for: {old.strip()[:70]}")
    return text


# ---- the files -------------------------------------------------------------------------------------------------------

def files(folder, end=".json"):
    for where, _, names in os.walk(folder):
        for name in sorted(names):
            if name.endswith(end):
                yield os.path.join(where, name)


def put(path, o, ascii=False):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(o, f, indent=2, ensure_ascii=ascii)
        f.write("\n")


def rewrite(path, change):
    """Puts one JSON file through a change, and writes it only where that changed it."""
    text = open(path, encoding="utf-8").read()
    new = change(json.loads(text))
    if new == json.loads(text):
        return 0
    put(path, new, ascii="\\u" in text)  # (its letters as its generator writes them)
    return 1


def older_names(folder):
    """The game's things by the names they had, wherever a file of data says one."""
    done = 0
    for path in files(folder):
        text = new = open(path, encoding="utf-8").read()
        for later, older in OLDER_NAMES.items():
            new = new.replace(f'"{later}"', f'"{older}"').replace(f'"has_{later.split(":")[1]}"', f'"has_{older.split(":")[1]}"')
        if new != text:
            open(path, "w", encoding="utf-8").write(new)
            done += 1
    return done


def game_file(jar, name):
    """A file of this line's game as the generators' checks read it (scripts/catalogue.py): by the later names."""
    text = jar.read(name).decode()
    for later, older in OLDER_NAMES.items():
        text = text.replace(f'"{older}"', f'"{later}"')
    return json.loads(text)


def take(root, main):
    """Every generated file as that checkout of main has it."""
    res = os.path.join(root, RESOURCES)
    for folder in ("assets", "data", "resourcepacks"):
        shutil.rmtree(os.path.join(res, folder), ignore_errors=True)
        shutil.copytree(os.path.join(main, RESOURCES, folder), os.path.join(res, folder))
    for name in GENERATED_JAVA:
        shutil.copyfile(os.path.join(main, PACKAGE, name), os.path.join(root, PACKAGE, name))


def port_tree(root=ROOT):
    version, res = line(root), os.path.join(root, RESOURCES)
    assets, data, done = os.path.join(res, "assets", MODID), os.path.join(res, "data"), {}
    if version > (1, 21, 1):
        raise SystemExit("dialect: this file knows 1.21.1 and older (later lines: their own branches' scripts/dialect.py)")

    if version < (1, 21):
        done["folders by their old names"] = old_folders(data)
    recipes, advancements = (("recipe", "advancement") if version >= (1, 21) else ("recipes", "advancements"))

    gone = [p for end in (".json", ".nbt") for folder in (assets, data) for p in files(folder, end)
            if os.path.basename(p).startswith(ABSENT)]
    for path in gone:
        os.remove(path)
    done["files of pale oak left out"] = len(gone)

    definitions = os.path.join(assets, "items")
    if os.path.isdir(definitions):
        done["item models"] = 0
        for path in files(definitions):
            name = os.path.relpath(path, definitions)[:-len(".json")]
            worn, at = item_model(json.load(open(path, encoding="utf-8")), version, name), os.path.join(assets, "models/item", name + ".json")
            if worn is None:
                continue
            if os.path.exists(at) and json.load(open(at, encoding="utf-8")) != worn:
                raise SystemExit(f"dialect: models/item/{name}.json is there already and is another model")
            put(at, worn)
            done["item models"] += 1
        shutil.rmtree(definitions)
    done["multiparts written out"] = sum(rewrite(p, lambda o, p=p: multipart(
        o, version, os.path.basename(p)[:-5], os.path.join(assets, "models/block/_mp", os.path.basename(p)[:-5])))
        for p in files(os.path.join(assets, "blockstates")))
    done["models"] = sum(rewrite(p, lambda o, p=p: model(o, version, os.path.relpath(p, res).replace(os.sep, "/")))
                         for p in files(os.path.join(assets, "models")))

    done["older names"] = older_names(data)
    done["recipes"] = sum(rewrite(p, lambda o: recipe(o, version)) for p in files(os.path.join(data, MODID, recipes)))
    done["tags"] = sum(rewrite(p, without_absent) for p in files(data) if "/tags/" in p.replace(os.sep, "/"))
    names = {}
    for path in files(os.path.join(data, MODID, "painting_variant")):
        o = json.load(open(path, encoding="utf-8"))
        for said in ("title", "author"):
            if said in o:
                names[f"painting.{MODID}.{os.path.basename(path)[:-5]}.{said}"] = o.pop(said)["text"]
                put(path, o)
    trade = f"entity.{MODID}.villager."
    english = os.path.join(assets, "lang/en_us.json")
    done["languages"] = rewrite(english, lambda o: dict(sorted(
        {(f"entity.minecraft.villager.{MODID}." + k[len(trade):] if k.startswith(trade) else k): v
         for k, v in {**o, **names}.items() if f".{ABSENT}" not in k}.items())))
    # (the other languages have no line for a painting: main's players all read its title and author in English)
    painted = {k: v for k, v in json.load(open(english, encoding="utf-8")).items() if k.startswith("painting.")}
    done["languages"] += sum(rewrite(p, lambda o: dict(sorted(
        {k: v for k, v in {**painted, **o}.items() if f".{ABSENT}" not in k}.items())))
        for p in files(os.path.join(assets, "lang")) if p != english)
    if version == (1, 21, 1):
        put(os.path.join(data, "minecraft/tags/entity_type/can_breathe_under_water.json"),
            {"replace": False, "values": [f"{MODID}:{one}" for one in MOD["swims"]]})
    if version < (1, 21):
        done["advancements"] = sum(rewrite(p, advancement) for p in files(os.path.join(data, MODID, advancements)))
        done["loot"] = sum(rewrite(p, loot) for p in files(os.path.join(data, MODID, "loot_tables")))
        done["conditions"] = sum(rewrite(p, conditions) for p in files(os.path.join(data, MODID, "cityworld")))
        done["paintings in code"] = paintings(root, data)
    done["pack format"] = rewrite(os.path.join(res, "resourcepacks/steady_lights/pack.mcmeta"), lambda o: {
        "pack": {"description": o["pack"]["description"], "pack_format": PACK_FORMAT[version]}})

    done["java"] = 0
    for name in GENERATED_JAVA:
        path = os.path.join(root, PACKAGE, name)
        text = open(path, encoding="utf-8").read()
        new = java(text, name, version)
        if new != text:
            done["java"] += 1
            open(path, "w", encoding="utf-8").write(new)

    left = [p for folder in (assets, data) for p in files(folder) if ABSENT in open(p, encoding="utf-8").read()]
    if left:
        raise SystemExit(f"dialect: pale oak is still named in {left[:5]}")
    print(f"dialect: Minecraft {'.'.join(map(str, version))}: " + ", ".join(f"{n} {what}" for what, n in done.items()))


if __name__ == "__main__":
    if sys.argv[1:2] == ["--from"]:
        take(ROOT, sys.argv[2])
    sys.exit(port_tree())
