#!/usr/bin/env python3
"""From a Forge line of this mod to its Fabric line: run after the mod's generators (or after a merge of the Forge
line's branch), in a Fabric worktree. Running it again changes nothing.

One file for two mods, CityWorld: City Kit and CityWorld: Cyberpunk (it reads in gradle.properties which it is in): keep the
two copies the same.

    python3 scripts/fabric.py            # converts this worktree
    python3 scripts/fabric.py --check    # changes nothing; stops with an error where something is left to convert

It does six things, and stops where one of its tables does not fit what it finds:
  * the shared classes import what they use of the loader from platform/ (IMPORTS), and the few lines of them that call
    something only Forge's Minecraft has are written the game's own way (LINES);
  * a data file's "forge:conditions" gets "fabric:load_conditions" beside it, saying the same;
  * platform/client/RenderLayers.java is written from the models: which layer a block is drawn in is said by the model
    on Forge ("render_type"), which the game itself does not read;
  * the access widener is written from the Forge line's access transformer (WIDER);
  * the common tags get Fabric's names (COMMON);
  * the tag of the mod's own liquids is written (data/<mod>/tags/fluids/chemicals.json), which the mixins swim by.
The entry points (OWN), client/TurnedModel, platform/ and mixin/ are the Fabric line's own and are left alone, but for the
mixins that the Forge line has too (those are in LINES).
"""
import json
import os
import re
import shutil
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROPERTIES = dict(line.strip().split("=", 1) for line in open(os.path.join(ROOT, "gradle.properties"), encoding="utf-8")
                  if "=" in line and not line.startswith("#"))
MOD = PROPERTIES["mod_id"]
PACKAGE = PROPERTIES["mod_group_id"]
JAVA = os.path.join(ROOT, "src/main/java", *PACKAGE.split("."))
RES = os.path.join(ROOT, "src/main/resources")
CHECK = "--check" in sys.argv
OWN = ("CityKitMod.java", "CityKitClient.java", "CyberpunkMod.java", "CyberpunkClient.java", "client/TurnedModel.java", "platform/", "mixin/")

# ---- the shared classes ----------------------------------------------------------------------------------------------
P, C = PACKAGE + ".platform.", PACKAGE + ".platform.client."
IMPORTS = {
    "net.minecraftforge.client.ForgeHooksClient": C + "ForgeHooksClient",
    "net.minecraftforge.client.event.RegisterColorHandlersEvent": C + "RegisterColorHandlersEvent",
    "net.minecraftforge.client.event.RenderLevelStageEvent": C + "RenderLevelStageEvent",
    "net.minecraftforge.client.extensions.common.IClientFluidTypeExtensions": C + "IClientFluidTypeExtensions",
    "net.minecraftforge.client.model.BakedModelWrapper": C + "BakedModelWrapper",
    "net.minecraftforge.client.model.data.ModelData": C + "ModelData",
    "net.minecraftforge.client.model.data.ModelProperty": C + "ModelProperty",
    "net.minecraftforge.common.BasicItemListing": P + "BasicItemListing",
    "net.minecraftforge.common.ForgeConfigSpec": P + "ForgeConfigSpec",
    "net.minecraftforge.common.ForgeSpawnEggItem": P + "ForgeSpawnEggItem",
    "net.minecraftforge.common.MinecraftForge": P + "MinecraftForge",
    "net.minecraftforge.common.SoundActions": P + "SoundActions",
    "net.minecraftforge.common.Tags": P + "Tags",
    "net.minecraftforge.event.TickEvent": P + "TickEvent",
    "net.minecraftforge.event.entity.EntityAttributeCreationEvent": P + "EntityAttributeCreationEvent",
    "net.minecraftforge.event.entity.living.LivingAttackEvent": P + "LivingAttackEvent",
    "net.minecraftforge.event.entity.player.PlayerInteractEvent": P + "PlayerInteractEvent",
    "net.minecraftforge.event.village.VillagerTradesEvent": P + "VillagerTradesEvent",
    "net.minecraftforge.eventbus.api.EventPriority": P + "EventPriority",
    "net.minecraftforge.eventbus.api.IEventBus": P + "IEventBus",
    "net.minecraftforge.fluids.FluidType": P + "FluidType",
    "net.minecraftforge.fluids.ForgeFlowingFluid": P + "ForgeFlowingFluid",
    "net.minecraftforge.fml.ModList": P + "ModList",
    "net.minecraftforge.fml.event.lifecycle.FMLClientSetupEvent": C + "FMLClientSetupEvent",
    "net.minecraftforge.fml.event.lifecycle.FMLCommonSetupEvent": P + "FMLCommonSetupEvent",
    "net.minecraftforge.fml.loading.FMLPaths": P + "FMLPaths",
    "net.minecraftforge.network.NetworkDirection": P + "NetworkDirection",
    "net.minecraftforge.network.NetworkRegistry": P + "NetworkRegistry",
    "net.minecraftforge.network.PacketDistributor": P + "PacketDistributor",
    "net.minecraftforge.network.simple.SimpleChannel": P + "SimpleChannel",
    "net.minecraftforge.registries.DeferredRegister": P + "DeferredRegister",
    "net.minecraftforge.registries.ForgeRegistries": P + "ForgeRegistries",
    "net.minecraftforge.registries.RegistryObject": P + "RegistryObject",
    "net.minecraftforge.server.ServerLifecycleHooks": P + "ServerLifecycleHooks",
}
RAIL = "((BaseRailBlock) state.getBlock()).getRailDirection(state, {}, pos, {})"
SHAPE = "state.getValue(((BaseRailBlock) state.getBlock()).getShapeProperty())"
# (the game's rails ask getMaxSpeed itself; mixin/AbstractMinecartMixin asks the second)
RIDDEN = [("    @Override\n    public double getMaxSpeedWithRail()", "    public double getMaxSpeedWithRail()"),
          ("    @Override\n    public boolean canBeRidden()", "    public boolean canBeRidden()"),
          ("railAt(getCurrentRailPosition())", f"railAt({P}Rails.under(this))")]
# (Forge does not draw one whose box is out of sight; the game draws all there are in a section that is in sight)
BOX = ("    @Override\n    public AABB getRenderBoundingBox(", "    public AABB getRenderBoundingBox(")
BOX_IN_FULL = tuple(line.replace("AABB", "net.minecraft.world.phys.AABB") for line in BOX)
# {file: [(Forge's line, or part of one, and the game's own way)]}: each must be there, once converted or not yet
LINES = {
    "block/MetalGateBlock.java": [
        ("super(properties, SoundEvents.IRON_TRAPDOOR_OPEN, SoundEvents.IRON_TRAPDOOR_CLOSE);", f"super(properties, {P}MetalGates.IRON);"),
    ],
    "client/ChemicalLooks.java": [
        # (the game's class has no way to add a liquid to it)
        ("import net.minecraft.client.renderer.ItemBlockRenderTypes;", f"import {C}ItemBlockRenderTypes;"),
    ],
    "compat/Registers.java": [
        # (by its name the game looks for how to read an older version's; a mod's is not among those, and it says so each time)
        (".build(name));", ".build(null));"),
    ],
    # (a block entity's box is its own to say on this line)
    "block/CableBlockEntity.java": [BOX if MOD == "cityworld_citykit" else BOX_IN_FULL],
    "fluid/Chemicals.java": [
        ("bucket.emptyContents(null, source.getLevel(), before, null, stack)", "bucket.emptyContents(null, source.getLevel(), before, null)"),
        # (the game takes the liquid itself, which is registered by then)
        ("new LiquidBlock(made.still, p)", "new LiquidBlock(made.still.get(), p)"),
        ("new BucketItem(made.still, p)", "new BucketItem(made.still.get(), p)"),
    ],
} | {
    "cityworld_citykit": {
        "entity/TrainItem.java": [(RAIL.format("level", "null"), SHAPE)],
        "entity/TrainEntity.java": [(RAIL.format("level()", "this"), SHAPE), *RIDDEN],
    },
    "cityworld_cyberpunk": {
        "sign/NeonSigns.java": [("WoodType.register(new WoodType(", f"{P}WoodTypes.register(new WoodType(")],
        "entity/RailTrainItem.java": [(RAIL.format("level", "null"), SHAPE)],
        "entity/RailTrainEntity.java": [(RAIL.format("level()", "this"), SHAPE), *RIDDEN],
        "block/SearchlightBlockEntity.java": [BOX_IN_FULL],
        "client/HologramRenderer.java": [
            ("import net.minecraftforge.client.model.data.ModelData;\n", ""),
            ("RandomSource.create(42L), ModelData.EMPTY, null)", "RandomSource.create(42L))"),
            # (the game's own has no word for how faint)
            ("vc.putBulkData(p, quad, 0.8F, 0.94F, 1.0F, a * 0.9F, 0xF000F0, OverlayTexture.NO_OVERLAY, false);",
             f"{C}Quads.put(vc, p, quad, 0.8F, 0.94F, 1.0F, a * 0.9F, 0xF000F0, OverlayTexture.NO_OVERLAY);"),
        ],
        "RailBlocks.java": [
            # (the game's class has no word for which of its two kinds of rail one is, and speeds carts on its own alone)
            ("new PoweredRailBlock(p, true)", f"new {P}BoosterRailBlock(p)"),
        ],
        "block/WetRootsBlock.java": [
            # (platform/WetBed asks these two; the game asks for its own earth by name)
            ("    @Override\n    public boolean canSustainPlant(", "    public boolean canSustainPlant("),
            ("    @Override\n    public boolean isFertile(", "    public boolean isFertile("),
            ("net.minecraftforge.common.IPlantable plantable) {", "BlockState plant) {"),
            ("plantable.getPlant(level, soilPosition.relative(facing)).getBlock()", "plant.getBlock()"),
        ],
        "RatThings.java": [
            ("net.minecraftforge.common.MinecraftForge.EVENT_BUS.addListener(RatThings::onPunch)",
             f"{P}MinecraftForge.EVENT_BUS.addListener(PlayerInteractEvent.LeftClickBlock.class, RatThings::onPunch)"),
        ],
        "CyberEntities.java": [
            ("                (net.minecraftforge.event.entity.living.LivingAttackEvent event) -> {",
             f"                {P}LivingAttackEvent.class, event -> {{"),
        ],
        "entity/RatEntity.java": [
            # (no other mod is asked whether it may be tamed: Fabric has no way to)
            ("random.nextInt(3) == 0 && !net.minecraftforge.event.ForgeEventFactory.onAnimalTame(this, player)", "random.nextInt(3) == 0"),
        ],
        "mixin/AcquirePoiMixin.java": [
            # (the same lambda, by the name it has in the game as Fabric runs it: scripts' own check is that it is there)
            ('method = {"lambda$create$6", "m_257163_"}', 'method = "method_46885"'),
        ],
        "client/SmoothTrack.java": [
            ("import net.minecraftforge.eventbus.api.EventPriority;\n", ""),
            ("import net.minecraftforge.client.event.ModelEvent;\n", f"import {C}PlainModels;\n"),
            ("import java.util.HashMap;\n", ""),
            ("import java.util.Map;\n", ""),
            ("import java.util.List;\n", "import java.util.List;\nimport java.util.function.Supplier;\n"),
            ("import net.minecraft.client.renderer.block.BlockModelShaper;\n", ""),
            ("import net.minecraft.client.resources.model.ModelResourceLocation;\n", ""),
            ("""        Map<BlockState, BakedModel> plain = new HashMap<>();
        modBus.addListener(EventPriority.HIGHEST, false, ModelEvent.ModifyBakingResult.class, event -> {
            plain.clear();
            for (var track : List.of(RailBlocks.MAGLEV_RAIL, RailBlocks.MAGLEV_BOOSTER, RailBlocks.MONORAIL, RailBlocks.MONORAIL_BOOSTER))
                for (BlockState state : track.get().getStateDefinition().getPossibleStates()) {
                    BakedModel model = event.getModels().get(BlockModelShaper.stateToModelLocation(state));
                    if (model != null)
                        plain.put(state, model);
                }
        });
        modBus.addListener(EventPriority.LOWEST, false, ModelEvent.ModifyBakingResult.class, event -> {
            for (BlockState state : plain.keySet()) {
                BlockState along = state.setValue(((BaseRailBlock) state.getBlock()).getShapeProperty(), RailShape.NORTH_SOUTH);
                ModelResourceLocation name = BlockModelShaper.stateToModelLocation(state);
                event.getModels().computeIfPresent(name, (n, model) -> new Bent(model, along, plain.get(along), runs));
            }
        });
""", """        PlainModels.over(List.of(RailBlocks.MAGLEV_RAIL.get(), RailBlocks.MAGLEV_BOOSTER.get(), RailBlocks.MONORAIL.get(),
                RailBlocks.MONORAIL_BOOSTER.get()), (state, model) -> {
            BlockState along = state.setValue(((BaseRailBlock) state.getBlock()).getShapeProperty(), RailShape.NORTH_SOUTH);
            return new Bent(model, along, () -> PlainModels.of(along), runs);
        });
"""),
            ("        private final BakedModel straight;\n", "        private final Supplier<BakedModel> straight;\n"),
            ("Bent(BakedModel model, BlockState along, BakedModel straight, Runs runs)", "Bent(BakedModel model, BlockState along, Supplier<BakedModel> straight, Runs runs)"),
            ("straight.getQuads(along, null, random, ModelData.EMPTY, type)", "straight.get().getQuads(along, null, random)"),
            ("straight.getQuads(along, each, random, ModelData.EMPTY, type)", "straight.get().getQuads(along, each, random)"),
            # (what Forge's faces carry besides)
            ("quad.isShade(), quad.hasAmbientOcclusion());", "quad.isShade());"),
        ],
    },
}[MOD]

# {the access transformer's line: the same for Fabric}
WIDER = {
    "public net.minecraft.world.entity.vehicle.AbstractMinecart m_38125_(Lnet/minecraft/world/level/block/state/properties/RailShape;)Lcom/mojang/datafixers/util/Pair;":
        "accessible method net/minecraft/world/entity/vehicle/AbstractMinecart exits (Lnet/minecraft/world/level/block/state/properties/RailShape;)Lcom/mojang/datafixers/util/Pair;",
    "public net.minecraft.world.entity.LivingEntity f_20899_": "accessible field net/minecraft/world/entity/LivingEntity jumping Z",
    "public-f net.minecraft.world.level.block.entity.BlockEntityType f_58915_":
        "accessible field net/minecraft/world/level/block/entity/BlockEntityType validBlocks Ljava/util/Set;\n"
        "mutable field net/minecraft/world/level/block/entity/BlockEntityType validBlocks Ljava/util/Set;",
}
# what Forge itself opens, and the mod uses
WIDER_TOO = ["extendable method net/minecraft/world/entity/vehicle/AbstractMinecart getDropItem ()Lnet/minecraft/world/item/Item;",
             "accessible method net/minecraft/world/level/block/state/properties/BlockSetType register "
             "(Lnet/minecraft/world/level/block/state/properties/BlockSetType;)Lnet/minecraft/world/level/block/state/properties/BlockSetType;"]

# {a common tag as Forge names it on this line: as Fabric does}
COMMON = {"glass": "glass_blocks", "glass_panes": "glass_panes", "sand": "sands"}

left = []


def put(path, text):
    old = open(path, encoding="utf-8", newline="").read() if os.path.exists(path) else None
    if old == text:
        return
    left.append(os.path.relpath(path, ROOT))
    if not CHECK:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        open(path, "w", encoding="utf-8", newline="").write(text)


def classes():
    found = set()
    for folder, _, names in os.walk(JAVA):
        for name in sorted(names):
            path = os.path.join(folder, name)
            rel = os.path.relpath(path, JAVA).replace(os.sep, "/")
            if not name.endswith(".java") or rel.startswith(OWN) and rel not in LINES:
                continue
            found.add(rel)
            text = open(path, encoding="utf-8", newline="").read()
            # (these first: a line may take an import away)
            for theirs, ours in LINES.get(rel, ()):
                if theirs in text and not (ours and ours in text and theirs in ours):
                    text = text.replace(theirs, ours)
                elif ours not in text:
                    sys.exit(f"{rel} has neither of (LINES):\n  {theirs}\n  {ours}")

            # (some are named in full where they are used: the import lines and those alike)
            def swap(m):
                if m.group(0) not in IMPORTS:
                    sys.exit(f"{rel} names {m.group(0)}, which platform/ has nothing for (IMPORTS)")
                return IMPORTS[m.group(0)]
            text = re.sub(r"net\.minecraftforge\.(?:[a-z]\w*\.)+[A-Z]\w*", swap, text)
            if "net.minecraftforge" in text:
                sys.exit(f"{rel} still names net.minecraftforge")
            put(path, text)
    if set(LINES) - found:
        sys.exit(f"no such classes any more (LINES): {sorted(set(LINES) - found)}")


def steps():
    """What listens for a step must be told of it: platform/ posts none by itself, and one that nobody posts is silence."""
    whole = "".join(open(path, encoding="utf-8").read() for path in sorted(
        os.path.join(folder, name) for folder, _, names in os.walk(JAVA) for name in names if name.endswith(".java")))
    asked = {name.split(".platform.")[-1].removeprefix("client.") for name in re.findall(r"addListener\(\s*([\w.]+)\.class", whole)}
    silent = [name for name in sorted(asked) if f"post(new {name}(" not in whole]
    if silent:
        sys.exit(f"listened for, and posted by nobody: {silent}")


# ---- the data --------------------------------------------------------------------------------------------------------
def condition(c):
    """A Forge condition, said Fabric's way."""
    kind = c["type"]
    if kind == "forge:not":
        return {"condition": "fabric:not", "value": condition(c["value"])}
    if kind == "forge:mod_loaded":
        return {"condition": "fabric:all_mods_loaded", "values": [c["modid"]]}
    sys.exit(f"a condition of type {kind}: say it Fabric's way in scripts/fabric.py")


def files(under, ending):
    for folder, _, names in os.walk(os.path.join(RES, under)):
        for name in sorted(names):
            if name.endswith(ending):
                yield os.path.join(folder, name)


def data():
    for path in files("data", ".json"):
        text = open(path, encoding="utf-8").read()
        if '"forge:conditions"' not in text:
            if "forge:" in text:
                sys.exit(f"{path} says something of Forge's that is no condition")
            continue
        out = {}
        for key, value in json.loads(text).items():
            if key != "fabric:load_conditions":
                out[key] = value
            if key == "forge:conditions":
                out["fabric:load_conditions"] = [condition(c) for c in value]
        put(path, json.dumps(out, indent=2, ensure_ascii=False) + ("\n" if text.endswith("\n") else ""))
    # the common tags have Fabric's names and folder
    forge = os.path.join(RES, "data", "forge")
    for path in list(files("data/forge", ".json")):
        kind, name = os.path.relpath(path, os.path.join(forge, "tags")).replace(os.sep, "/").rsplit("/", 1)
        if name[:-5] not in COMMON:
            sys.exit(f"{path}: say in COMMON what Fabric calls this tag")
        left.append(os.path.relpath(path, ROOT))
        if not CHECK:
            put(os.path.join(RES, f"data/c/tags/{kind}/{COMMON[name[:-5]]}.json"), open(path, encoding="utf-8").read())
            os.remove(path)
    if not CHECK and os.path.isdir(forge):
        shutil.rmtree(forge)
    colours = re.findall(r'^        add\("(\w+)", 0x', open(os.path.join(JAVA, "fluid/Chemicals.java"), encoding="utf-8").read(), re.M)
    if not colours:
        sys.exit("fluid/Chemicals.java: no liquids found")
    ids = [f"{MOD}:{way}chemical_{c}" for c in colours for way in ("", "flowing_")]
    put(os.path.join(RES, f"data/{MOD}/tags/fluids/chemicals.json"), json.dumps({"replace": False, "values": ids}, indent=2) + "\n")


def widener():
    asked = [line.strip() for line in open(os.path.join(RES, "META-INF/accesstransformer.cfg"), encoding="utf-8")]
    asked = [line.split("#")[0].strip() for line in asked if line and not line.startswith("#")]
    if set(asked) != set(WIDER):
        sys.exit(f"META-INF/accesstransformer.cfg and WIDER differ: {set(asked) ^ set(WIDER)}")
    put(os.path.join(RES, f"{MOD}.accesswidener"), "\n".join(["accessWidener v2 named",
        "# GENERATED by scripts/fabric.py from META-INF/accesstransformer.cfg, where it says why.", *(WIDER[line] for line in asked),
        "# (Forge opens these by itself: what a train leaves when it is broken, and a door set of the mod's own)", *WIDER_TOO]) + "\n")


# ---- which layer a block is drawn in ---------------------------------------------------------------------------------
def models_of(node):
    if isinstance(node, dict):
        for key, value in node.items():
            if key == "model" and isinstance(value, str):
                yield value
            else:
                yield from models_of(value)
    elif isinstance(node, list):
        for value in node:
            yield from models_of(value)


def model(ref):
    path = os.path.join(RES, "assets", *(ref.split(":")[0], "models", ref.split(":")[1] + ".json"))
    return json.load(open(path, encoding="utf-8")) if ref.startswith(MOD + ":") else None


def layer(ref):
    """What the model or the nearest of its parents says; the game's own models say nothing: solid."""
    m = model(ref)
    if m is None:
        return "solid"
    return m["render_type"].removeprefix("minecraft:") if "render_type" in m else layer(m["parent"]) if "parent" in m else "solid"


def parts(ref):
    """A model of the loader's that is several together, by its parts; any other by itself."""
    m = model(ref)
    if m is None or "loader" not in m or m["loader"].endswith(":turned"):
        return [ref]
    if m["loader"] != "forge:composite":
        sys.exit(f"{ref}: a block by the loader {m['loader']}")
    return [part["parent"] for part in m["children"].values()]


def layers():
    whole = {"cutout": [], "translucent": []}
    panes = []
    for path in files(f"assets/{MOD}/blockstates", ".json"):
        block = os.path.basename(path)[:-5]
        refs = {ref: layer(ref) for whole_ref in set(models_of(json.load(open(path, encoding="utf-8")))) for ref in parts(whole_ref)}
        kinds = set(refs.values())
        if not kinds <= {"solid", "cutout", "translucent"}:
            sys.exit(f"{block}: drawn in {kinds}")
        if kinds == {"solid"}:
            continue
        if "translucent" in kinds and len(kinds) > 1:
            # a car and its windows, a cage and its tubes: the panes alone are drawn see-through, each a model of its own
            for ref in sorted(r for r in refs if refs[r] == "translucent"):
                panes.append(ref.split(":")[1])
            kinds.remove("translucent")
        if kinds != {"solid"}:
            # (a picture with no holes looks the same in the layer of those with)
            whole["translucent" if "translucent" in kinds else "cutout"].append(block)

    # an item is drawn as its block is; where it is glass and its block is not (or not all), it is told the same way
    together = {}
    for path in files(f"assets/{MOD}/models/item", ".json"):
        name = os.path.basename(path)[:-5]
        o = json.load(open(path, encoding="utf-8"))
        if o.get("loader") == "forge:composite":
            together[f"item/{name}"] = [part["parent"] for part in o["children"].values()]
            panes.extend(ref.split(":")[1] for ref in together[f"item/{name}"] if layer(ref) == "translucent")
        elif "loader" in o:
            sys.exit(f"{path}: an item by the loader {o['loader']}")
        elif layer(f"{MOD}:item/{name}") == "translucent" and name not in whole["translucent"]:
            panes.append(f"item/{name}")

    def rows(names, indent):
        out, line = [], indent
        for n, name in enumerate(names):
            piece = f'"{name}"' + ("" if n == len(names) - 1 else ",")
            if len(line) + len(piece) > 122:
                out.append(line.rstrip())
                line = indent
            line += piece + " "
        return "\n".join(out + [line.rstrip()])
    pairs = ",\n".join(f'            Map.entry("{item}", List.of(' + ", ".join(f'"{ref.split(":")[1]}"' for ref in refs) + "))"
                       for item, refs in together.items())
    put(os.path.join(JAVA, "platform/client/RenderLayers.java"), f'''package {PACKAGE}.platform.client;

import java.util.List;
import java.util.Map;
import java.util.Set;

/**
 * GENERATED by scripts/fabric.py from the models: do not edit, run it again. Which layer of the world each block is drawn
 * in, where that is not the solid one. A model says so itself on Forge ("render_type"); the game does not read that.
 */
final class RenderLayers {{

    private RenderLayers() {{
    }}

    /** Blocks drawn with holes where their picture has none of itself. */
    static final Set<String> CUTOUT = Set.of(
{rows(whole["cutout"], "            ")});

    /** Blocks seen through. */
    static final Set<String> TRANSLUCENT = Set.of(
{rows(whole["translucent"], "            ")});

    /** The panes of a block that is otherwise not seen through (a car's windows, a counter's glass), each a model of its own. */
    static final Set<String> PANES = Set.of(
{rows(panes, "            ")});

    /** Items drawn as several models together ("forge:composite"): their body and their glass. */
    static final Map<String, List<String>> TOGETHER = Map.ofEntries(
{pairs});
}}
''')


classes()
if not (CHECK and left):
    steps()
data()
widener()
layers()
if CHECK and left:
    sys.exit("not converted:\n  " + "\n  ".join(left))
print(("would change" if CHECK else "changed"), len(left), "files")
