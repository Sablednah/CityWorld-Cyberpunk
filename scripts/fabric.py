#!/usr/bin/env python3
"""From a NeoForge line of this mod to its Fabric line: run after the mod's generators (or after a merge of the NeoForge
line's branch), in a Fabric worktree. Running it again changes nothing.

One file for two mods, CityWorld: City Kit and CityWorld: Cyberpunk (it reads in gradle.properties which it is in): keep the
two copies the same.

    python3 scripts/fabric.py            # converts this worktree
    python3 scripts/fabric.py --check    # changes nothing; stops with an error where something is left to convert

It does four things, and stops where one of its tables does not fit what it finds:
  * the shared classes import what they use of the loader from platform/ (IMPORTS), and the few lines of them that call
    something only NeoForge's Minecraft has are written the game's own way (LINES);
  * what the NeoForge line has against its own loader's way with a mod's liquid is taken out (CUTS, GONE);
  * a data file's "neoforge:conditions" gets "fabric:load_conditions" beside it, saying the same;
  * the tag of the mod's own liquids is written (data/<mod>/tags/fluid/chemicals.json), which the mixins swim by.
The entry points (OWN), platform/ and mixin/ are the Fabric line's own and are left alone, but for the mixins that the
NeoForge line has too (those are in LINES).
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROPERTIES = dict(line.strip().split("=", 1) for line in open(os.path.join(ROOT, "gradle.properties"), encoding="utf-8")
                  if "=" in line and not line.startswith("#"))
MOD = PROPERTIES["mod_id"]
PACKAGE = PROPERTIES["mod_group_id"]
JAVA = os.path.join(ROOT, "src/main/java", *PACKAGE.split("."))
RES = os.path.join(ROOT, "src/main/resources")
CHECK = "--check" in sys.argv
OWN = ("CityKitMod.java", "CityKitClient.java", "CyberpunkMod.java", "CyberpunkClient.java", "platform/", "mixin/")

# ---- the shared classes ----------------------------------------------------------------------------------------------
P, C = PACKAGE + ".platform.", PACKAGE + ".platform.client."
IMPORTS = {
    "net.neoforged.bus.api.IEventBus": P + "IEventBus",
    "net.neoforged.fml.ModList": P + "ModList",
    "net.neoforged.fml.event.lifecycle.FMLClientSetupEvent": C + "FMLClientSetupEvent",
    "net.neoforged.fml.event.lifecycle.FMLCommonSetupEvent": P + "FMLCommonSetupEvent",
    "net.neoforged.fml.loading.FMLPaths": P + "FMLPaths",
    "net.neoforged.neoforge.client.event.RegisterFluidModelsEvent": C + "RegisterFluidModelsEvent",
    "net.neoforged.neoforge.client.extensions.common.IClientFluidTypeExtensions": C + "IClientFluidTypeExtensions",
    "net.neoforged.neoforge.client.extensions.common.RegisterClientExtensionsEvent": C + "RegisterClientExtensionsEvent",
    "net.neoforged.neoforge.client.fluid.FluidTintSources": "net.minecraft.client.color.block.BlockTintSources",
    "net.neoforged.neoforge.client.network.ClientPacketDistributor": C + "ClientPacketDistributor",
    "net.neoforged.neoforge.client.renderstate.RegisterRenderStateModifiersEvent": C + "RegisterRenderStateModifiersEvent",
    "net.neoforged.neoforge.common.ModConfigSpec": P + "ModConfigSpec",
    "net.neoforged.neoforge.common.SoundActions": P + "SoundActions",
    "net.neoforged.neoforge.common.Tags": P + "Tags",
    "net.neoforged.neoforge.event.entity.EntityAttributeCreationEvent": P + "EntityAttributeCreationEvent",
    "net.neoforged.neoforge.event.entity.player.PlayerInteractEvent": P + "PlayerInteractEvent",
    "net.neoforged.neoforge.event.tick.ServerTickEvent": P + "ServerTickEvent",
    "net.neoforged.neoforge.fluids.BaseFlowingFluid": P + "BaseFlowingFluid",
    "net.neoforged.neoforge.fluids.FluidType": P + "FluidType",
    "net.neoforged.neoforge.network.PacketDistributor": P + "PacketDistributor",
    "net.neoforged.neoforge.network.event.RegisterPayloadHandlersEvent": P + "RegisterPayloadHandlersEvent",
    "net.neoforged.neoforge.network.handling.IPayloadContext": P + "IPayloadContext",
    "net.neoforged.neoforge.registries.DeferredBlock": P + "DeferredBlock",
    "net.neoforged.neoforge.registries.DeferredHolder": P + "DeferredHolder",
    "net.neoforged.neoforge.registries.DeferredItem": P + "DeferredItem",
    "net.neoforged.neoforge.registries.DeferredRegister": P + "DeferredRegister",
    "net.neoforged.neoforge.registries.NeoForgeRegistries": P + "NeoForgeRegistries",
}
RAIL = "((BaseRailBlock) state.getBlock()).getRailDirection(state, {}, pos, {})"
SHAPE = "state.getValue(((BaseRailBlock) state.getBlock()).getShapeProperty())"
BLOCK_ENTITY = ("new BlockEntityType<>(", f"{P}BlockEntityTypes.of(")
# (NeoForge does not draw one whose box is out of sight; the game draws all there are in a section that is in sight)
BOX = ("    @Override\n    public AABB getRenderBoundingBox(", "    public AABB getRenderBoundingBox(")
# {file: [(NeoForge's line, or part of one, and the game's own way)]}: each must be there, once converted or not yet
LINES = {
    "block/MetalGateBlock.java": [
        ("super(Optional.empty(), properties, Optional.of(SoundEvents.IRON_TRAPDOOR_OPEN),\n"
         "                Optional.of(SoundEvents.IRON_TRAPDOOR_CLOSE));", f"super({P}MetalGates.IRON, properties);"),
    ],
    "client/ChemicalLooks.java": [
        # (the game's own tints do for a liquid: NeoForge has a kind of its own for one that differs from its block's)
        ("FluidTintSources.constant(", "BlockTintSources.constant("),
    ],
    "client/CableRenderer.java": [BOX],
    "fluid/Chemicals.java": [
        ("() -> new Kind(FluidType", "() -> new FluidType(FluidType"),
        ("bucket.emptyContents(null, source.level(), before, null, stack)", "bucket.emptyContents(null, source.level(), before, null)"),
    ],
} | {
    "cityworld_citykit": {
        "KitBlockEntities.java": [BLOCK_ENTITY],
        "entity/TrainItem.java": [(RAIL.format("level", "null"), SHAPE)],
        "entity/TrainEntity.java": [(RAIL.format("level()", "this"), SHAPE)],
    },
    "cityworld_cyberpunk": {
        "CyberBlockEntities.java": [BLOCK_ENTITY],
        "HoloBlocks.java": [BLOCK_ENTITY],
        "SkyBlocks.java": [BLOCK_ENTITY],
        "sign/NeonSigns.java": [BLOCK_ENTITY, ("WoodType.register(new WoodType(", f"{P}WoodTypes.register(new WoodType(")],
        "entity/RailTrainItem.java": [(RAIL.format("level", "null"), SHAPE)],
        "entity/RailTrainEntity.java": [(RAIL.format("level()", "this"), SHAPE)],
        "client/SearchlightRenderer.java": [BOX],
        "RailBlocks.java": [
            # (the game's class has no word for which of its two kinds of rail one is, and speeds carts on its own alone)
            ("new PoweredRailBlock(p, true)", f"new {P}BoosterRailBlock(p)"),
        ],
        "block/WetRootsBlock.java": [
            # (platform/WetBed asks these two; the game asks for its own earth by name)
            ("    @Override\n    public TriState canSustainPlant(", "    public TriState canSustainPlant("),
            ("    @Override\n    public boolean isFertile(", "    public boolean isFertile("),
        ],
        "RatThings.java": [
            ("net.neoforged.neoforge.common.NeoForge.EVENT_BUS.addListener(RatThings::onPunch)",
             f"{P}NeoForge.EVENT_BUS.addListener(PlayerInteractEvent.LeftClickBlock.class, RatThings::onPunch)"),
        ],
        "CyberEntities.java": [
            ("net.neoforged.neoforge.common.NeoForge.EVENT_BUS.addListener(\n"
             "                (net.neoforged.neoforge.event.entity.living.LivingIncomingDamageEvent event) -> {",
             f"{P}NeoForge.EVENT_BUS.addListener(\n                {P}LivingIncomingDamageEvent.class, event -> {{"),
        ],
        "entity/RatEntity.java": [
            # (no other mod is asked whether it may be tamed: Fabric has no way to)
            ("random.nextInt(3) == 0 && !net.neoforged.neoforge.event.EventHooks.onAnimalTame(this, player)", "random.nextInt(3) == 0"),
        ],
        "client/SeatedVillagers.java": [
            ("import net.minecraft.util.context.ContextKey;\n", ""),
            ("import net.minecraft.client.renderer.entity.VillagerRenderer;",
             "import net.fabricmc.fabric.api.client.rendering.v1.RenderStateDataKey;\nimport net.minecraft.client.renderer.entity.VillagerRenderer;"),
            ("import net.minecraft.resources.Identifier;\n", ""),
            ("ContextKey<Boolean> SEATED = new ContextKey<>(\n            Identifier.fromNamespaceAndPath(CyberpunkMod.MODID, \"seated\"));",
             "RenderStateDataKey<Boolean> SEATED = RenderStateDataKey.create(() -> CyberpunkMod.MODID + \":seated\");"),
            ("state.setRenderData(SEATED,", "state.setData(SEATED,"),
        ],
        "mixin/VillagerModelMixin.java": [
            ("state.getRenderData(SeatedVillagers.SEATED)", "state.getData(SeatedVillagers.SEATED)"),
        ],
        "client/SmoothTrack.java": [
            ("import net.neoforged.bus.api.EventPriority;\n", ""),
            ("import net.neoforged.neoforge.client.event.ModelEvent;\n", ""),
            ("import net.neoforged.neoforge.client.model.DelegateBlockStateModel;\n",
             f"import {C}DelegateBlockStateModel;\nimport {C}PlainModels;\n"),
            ("import java.util.HashMap;\n", ""),
            ("import java.util.Map;\n", ""),
            ("import java.util.List;\n", "import java.util.List;\nimport java.util.function.Supplier;\n"),
            ("""        Map<BlockState, BlockStateModel> plain = new HashMap<>();
        modBus.addListener(EventPriority.HIGHEST, ModelEvent.ModifyBakingResult.class, event -> {
            plain.clear();
            for (var track : List.of(RailBlocks.MAGLEV_RAIL, RailBlocks.MAGLEV_BOOSTER, RailBlocks.MONORAIL, RailBlocks.MONORAIL_BOOSTER))
                for (BlockState state : track.get().getStateDefinition().getPossibleStates()) {
                    BlockStateModel model = event.getBakingResult().blockStateModels().get(state);
                    if (model != null)
                        plain.put(state, model);
                }
        });
        modBus.addListener(EventPriority.LOWEST, ModelEvent.ModifyBakingResult.class, event -> {
            for (BlockState state : plain.keySet()) {
                BlockState along = state.setValue(((BaseRailBlock) state.getBlock()).getShapeProperty(), RailShape.NORTH_SOUTH);
                event.getBakingResult().blockStateModels().computeIfPresent(state,
                        (s, model) -> new Bent(model, plain.get(along), runs));
            }
        });
""", """        var tracks = List.of(RailBlocks.MAGLEV_RAIL.get(), RailBlocks.MAGLEV_BOOSTER.get(), RailBlocks.MONORAIL.get(),
                RailBlocks.MONORAIL_BOOSTER.get());
        PlainModels.over(state -> tracks.contains(state.getBlock()), (state, model) -> {
            BlockState along = state.setValue(((BaseRailBlock) state.getBlock()).getShapeProperty(), RailShape.NORTH_SOUTH);
            return new Bent(model, () -> PlainModels.of(along), runs);
        });
"""),
            ("        private final BlockStateModel straight;\n", "        private final Supplier<BlockStateModel> straight;\n"),
            ("Bent(BlockStateModel delegate, BlockStateModel straight, Runs runs)", "Bent(BlockStateModel delegate, Supplier<BlockStateModel> straight, Runs runs)"),
            ("                straight.collectParts(random, plain);", "                straight.get().collectParts(random, plain);"),
            ("return new Track(out, straight.particleMaterial(), straight.materialFlags());",
             "return new Track(out, straight.get().particleMaterial(), straight.get().materialFlags());"),
            # (what NeoForge's faces carry besides)
            ("side, quad.materialInfo(),\n                    quad.bakedNormals(), quad.bakedColors());", "side, quad.materialInfo());"),
        ],
    },
}[MOD]

# NeoForge 26.x moves no body in a mod's liquid by itself, and that line has a cure for it, its own two mixins and what they call:
# here mixin/ and platform/Swimming do it. {file: [(from this, up to this; "" for that alone)]}, and whole files
CUTS = {
    "fluid/Chemicals.java": [
        ("    /**\n     * What sort of liquid they are. 26.x moves", "    /** A dispenser pours a bucket out"),
        *((line, "") for line in (f"import {PACKAGE}.mixin.LiquidMoves;\n", "import net.minecraft.world.entity.Entity;\n",
                                  "import net.minecraft.world.entity.LivingEntity;\n", "import net.minecraft.world.phys.Vec3;\n")),
    ],
}
GONE = ("mixin/LiquidFalls.java", "mixin/LiquidMoves.java")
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
    for rel in GONE:
        path = os.path.join(JAVA, rel)
        if os.path.exists(path):
            left.append(os.path.relpath(path, ROOT))
            if not CHECK:
                os.remove(path)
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

            def swap(m):
                if m.group(1) not in IMPORTS:
                    sys.exit(f"{rel} imports {m.group(1)}, which platform/ has nothing for (IMPORTS)")
                return f"import {IMPORTS[m.group(1)]};"
            text = re.sub(r"import (net\.neoforged\.[\w.]+);", swap, text)
            for start, end in CUTS.get(rel, ()):
                if start in text:
                    i = text.index(start)
                    j = text.find(end, i + len(start))
                    if j < 0:
                        sys.exit(f"{rel}: no end to what is cut (CUTS): {end}")
                    text = text[:i] + text[j:]
            if "net.neoforged" in text:
                sys.exit(f"{rel} still names net.neoforged")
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
    """A NeoForge condition, said Fabric's way."""
    kind = c["type"]
    if kind == "neoforge:not":
        return {"condition": "fabric:not", "value": condition(c["value"])}
    if kind == "neoforge:mod_loaded":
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
        if '"neoforge:conditions"' not in text:
            if "neoforge:" in text:
                sys.exit(f"{path} says something of NeoForge's that is no condition")
            continue
        out = {}
        for key, value in json.loads(text).items():
            if key != "fabric:load_conditions":
                out[key] = value
            if key == "neoforge:conditions":
                out["fabric:load_conditions"] = [condition(c) for c in value]
        put(path, json.dumps(out, indent=2, ensure_ascii=False) + ("\n" if text.endswith("\n") else ""))
    colours = re.findall(r'^        add\("(\w+)", 0x', open(os.path.join(JAVA, "fluid/Chemicals.java"), encoding="utf-8").read(), re.M)
    if not colours:
        sys.exit("fluid/Chemicals.java: no liquids found")
    ids = [f"{MOD}:{way}chemical_{c}" for c in colours for way in ("", "flowing_")]
    put(os.path.join(RES, f"data/{MOD}/tags/fluid/chemicals.json"), json.dumps({"replace": False, "values": ids}, indent=2) + "\n")



classes()
if not (CHECK and left):
    steps()
data()
if CHECK and left:
    sys.exit("not converted:\n  " + "\n  ".join(left))
print(("would change" if CHECK else "changed"), len(left), "files")
