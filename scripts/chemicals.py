# BROUGHT from CityWorld: City Kit (scripts/chemicals.py) by scripts/rooms.py --bring: do not edit here.
"""Chemicals: eight coloured liquids for an industrial city's vats and silos (owner, 2026-12-30: "can we have a new fluid
"checmicals" that can have a range of colours - to add in to the blocks used for vats an silos in industrial lots").

Each is a whole fluid of the game: a source, a flowing one, a block, a bucket. They share one still picture and one
flowing one, both grey and drawn here, which the game tints; so a colour is a row of COLOURS and nothing else.

What they are like: thicker than water (slower, and not so far: settings) and hard to see into; two sources make no
third; nothing takes harm in one. CityWorld lays them, by the two pools: `build/chemicals` (every block that will do in
a tank: CityWorld's own list, these beside it) and `build/chemical_fluids` (these alone, for a tank with a wall round it).

gen_kit.py calls write_all(); CityWorld: Cyberpunk's gen_blocks.py calls it too, with its own tints and light.
"""
import json, math, os, random

# id: (its name, its tint, the colour a map shows it in)
COLOURS = {
    "green": ("Green", (82, 206, 58), "COLOR_LIGHT_GREEN"),
    "yellow": ("Yellow", (246, 214, 34), "COLOR_YELLOW"),
    "orange": ("Orange", (246, 134, 30), "COLOR_ORANGE"),
    "red": ("Red", (214, 44, 36), "COLOR_RED"),
    "pink": ("Pink", (242, 112, 188), "COLOR_PINK"),
    "purple": ("Purple", (146, 66, 212), "COLOR_PURPLE"),
    "blue": ("Blue", (30, 64, 214), "COLOR_BLUE"),       # (deeper than water, which it must not be taken for)
    "cyan": ("Cyan", (34, 206, 216), "COLOR_CYAN"),
}
IDS = ["chemical_" + c for c in COLOURS]
BUCKETS = [i + "_bucket" for i in IDS]
THICK = 232        # how much a picture hides what is behind it, of 255 (water's: 180)
STILL, FLOW = 24, 32  # frames of each


def lang(modid):
    c = f"{modid}.configuration."
    out = {f"block.{modid}.chemical_{k}": f"{name} Chemical" for k, (name, _, _) in COLOURS.items()}
    out.update({f"item.{modid}.chemical_{k}_bucket": f"Bucket of {name} Chemical" for k, (name, _, _) in COLOURS.items()})
    out.update({
        c + "chemicals": "Chemicals",
        c + "chemicals.tooltip": "The coloured liquids: how fast one runs and how far.",
        c + "chemicalFlowDelay": "Flow delay",
        c + "chemicalFlowDelay.tooltip": "How long a chemical takes to run on by one block, in ticks (20 to a second). Water takes 5, lava 30.",
        c + "chemicalFlowLoss": "Thinning",
        c + "chemicalFlowLoss.tooltip": "How much a chemical thins with each block it runs, of the 8 a full block has. Water thins by 1 and runs 7 blocks, lava by 2 and runs 3.",
        c + "chemicalSight": "Sight in chemicals",
        c + "chemicalSight.tooltip": "How far you see with your head under a chemical, in blocks.",
    })
    return out


# ---- the pictures ----------------------------------------------------------------------------------------------
STEPS = (164, 192, 212, 230, 244, 255)  # the greys of a picture, dark to light: light ones, a tint only darkens them


def still():
    """A slow, heavy surface: broad folds that turn into one another, a bubble that comes up and is gone. Joins itself on
    every side and at the end of its frames."""
    from PIL import Image
    rnd = random.Random("chemical-still")
    W = 16
    waves = [(rnd.choice((1, -1)) * a, b, rnd.choice((1, -1)) * t, rnd.uniform(0, math.tau), s)
             for a, b, t, s in ((1, 1, 1, 1.0), (1, 2, 1, 0.7), (2, 1, 2, 0.6), (0, 2, 1, 0.5), (2, 3, 1, 0.35))]
    bubbles = [(3, 4, 2), (11, 9, 10), (6, 13, 17)]  # (where, and the frame each starts to show)
    img = Image.new("RGBA", (W, W * STILL))
    for f in range(STILL):
        for y in range(W):
            for x in range(W):
                v = sum(s * math.sin(math.tau * (a * x / W + b * y / W + t * f / STILL) + p) for a, b, t, p, s in waves)
                # folds: the steep side of a wave is a thin dark line, its top a broad light one
                n = 1 if v < -1.1 else 2 if v < -0.2 else 3 if v < 0.9 else 4
                img.putpixel((x, y + f * W), (STEPS[n],) * 3 + (THICK,))
        for bx, by, start in bubbles:
            age = (f - start) % STILL
            ring = {0: [(0, 0)], 1: [(0, 0), (1, 0)], 2: [(0, 0), (1, 0), (0, 1), (1, 1)], 3: [(0, 0), (1, 0), (0, 1), (1, 1)],
                    4: [(-1, 0), (0, -1), (1, -1), (2, 0), (2, 1), (1, 2), (0, 2), (-1, 1)]}.get(age, [])
            for i, (dx, dy) in enumerate(ring):
                g = 5 if (age < 4 and i == 0) or age == 4 else 0 if age in (2, 3) and i == 3 else 4
                img.putpixel(((bx + dx) % W, (by + dy) % W + f * W), (STEPS[g],) * 3 + (THICK,))
    return img


def flowing():
    """The same, running: long heavy streaks that go down the picture a pixel a frame. (A flowing picture is two blocks
    wide and two high, as the game's own is; it is laid turned to the way the liquid runs.)"""
    from PIL import Image
    rnd = random.Random("chemical-flow")
    W = 32
    waves = [(a, b, rnd.uniform(0, math.tau), s) for a, b, s in ((2, 0, 0.9), (5, 0, 0.6), (3, 1, 0.8), (-2, 1, 0.6), (7, 1, 0.35), (-4, 2, 0.3))]
    img = Image.new("RGBA", (W, W * FLOW))
    for f in range(FLOW):
        for y in range(W):
            for x in range(W):
                v = sum(s * math.sin(math.tau * (a * x / W + b * (y - f) / W) + p) for a, b, p, s in waves)
                n = 1 if v < -1.2 else 2 if v < -0.2 else 3 if v < 1.0 else 4 if v < 1.9 else 5
                img.putpixel((x, y + f * W), (STEPS[n],) * 3 + (THICK,))
    return img


def bucketful():
    """What is in the bucket: the opening of the game's own bucket filled, and a run down its front. Tinted as the liquid is."""
    from PIL import Image
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    rows = {2: "..112211..", 3: "1123333211", 4: "1234433321", 5: "..123321.."}
    for y, row in rows.items():
        for i, n in enumerate(row):
            if n != ".":
                img.putpixel((3 + i, y), (STEPS[int(n)],) * 3 + (255,))
    for y, row in {6: "32", 7: "42", 8: "31", 9: "3."}.items():  # the run
        for i, n in enumerate(row):
            if n != ".":
                img.putpixel((5 + i, y), (STEPS[int(n)],) * 3 + (255,))
    return img


# ---- the files -------------------------------------------------------------------------------------------------
def write_all(write, assets, data, java, modid, package, options, colours=None, light=0, pools=("cityworld/tags/block",), main_class="", blocks_class="KitBlocks"):
    """`write(path, json or text)`; `package`, `options`, `main_class`, `blocks_class`: the mod's own names in Java; `light`: how much
    light one gives; `pools`: the folders under data/ that its two pools go into (a look has its own)."""
    colours = colours or COLOURS
    folder = os.path.join(assets, "textures")
    os.makedirs(os.path.join(folder, "block"), exist_ok=True)
    os.makedirs(os.path.join(folder, "item"), exist_ok=True)
    still().save(os.path.join(folder, "block/chemical_still.png"))
    write(os.path.join(folder, "block/chemical_still.png.mcmeta"), {"animation": {"frametime": 5}})
    flowing().save(os.path.join(folder, "block/chemical_flow.png"))
    write(os.path.join(folder, "block/chemical_flow.png.mcmeta"), {"animation": {"frametime": 5}})
    bucketful().save(os.path.join(folder, "item/chemical_bucket_fill.png"))
    # one model for the eight blocks (a liquid is drawn by the game, a model only gives it its splinters), one for the buckets
    write(os.path.join(assets, "models/block/chemical.json"), {"textures": {"particle": f"{modid}:block/chemical_still"}})
    write(os.path.join(assets, "models/item/chemical_bucket.json"),
          {"parent": "minecraft:item/generated", "textures": {"layer0": "minecraft:item/bucket", "layer1": f"{modid}:item/chemical_bucket_fill"}})
    for k, (_, rgb, _) in colours.items():
        write(os.path.join(assets, "blockstates", f"chemical_{k}.json"), {"variants": {"": {"model": f"{modid}:block/chemical"}}})
        write(os.path.join(assets, "items", f"chemical_{k}_bucket.json"), {"model": {
            "type": "minecraft:model", "model": f"{modid}:item/chemical_bucket",
            "tints": [{"type": "minecraft:constant", "value": 0xFFFFFF}, {"type": "minecraft:constant", "value": (rgb[0] << 16) + (rgb[1] << 8) + rgb[2]}]}})
    for space in pools:
        for pool in ("chemicals", "chemical_fluids"):
            write(os.path.join(data, space, "build", pool + ".json"),
                  {"replace": False, "values": [f"{modid}:{i}" for i in IDS]})
    write(os.path.join(java, "fluid/Chemicals.java"), java_fluids(modid, package, options, colours, light, main_class, blocks_class))
    write(os.path.join(java, "client/ChemicalLooks.java"), java_looks(package, main_class))
    for name, text in java_mixins(modid, package).items():  # (named in {modid}.mixins.json)
        write(os.path.join(java, f"mixin/{name}.java"), text)


def check(bad, assets, java):
    """Every one's files are there, and the pictures are whole frames."""
    from PIL import Image
    for i in IDS:
        for path in (f"blockstates/{i}.json", f"items/{i}_bucket.json"):
            if not os.path.exists(os.path.join(assets, path)):
                bad.append(f"{i} has no {path}")
        if f'"{i[9:]}"' not in open(os.path.join(java, "fluid/Chemicals.java"), encoding="utf-8").read():
            bad.append(f"{i} is not registered")
    for name in ("chemical_still", "chemical_flow"):
        w, h = Image.open(os.path.join(assets, f"textures/block/{name}.png")).size
        if h % w or not os.path.exists(os.path.join(assets, f"textures/block/{name}.png.mcmeta")):
            bad.append(f"the picture {name} is not a row of whole frames")


def java_fluids(modid, package, options, colours, light, main_class, blocks_class):
    rows = "\n".join(f'        add("{k}", 0x{r:02X}{g:02X}{b:02X}, MapColor.{m});' for k, (_, (r, g, b), m) in colours.items())
    lit = f"\n                        .lightLevel(state -> LIGHT)" if light else ""
    lit_type = f".lightLevel(LIGHT)" if light else ""
    constant = f'''
    /** The light one gives: a glow on the walls of its tank. */
    private static final int LIGHT = {light};
''' if light else ""
    return f'''package {package}.fluid;

import java.util.ArrayList;
import java.util.List;

import {package}.{blocks_class};
import {package}.{main_class};
import {package}.{options};
import {package}.mixin.LiquidMoves;

import net.minecraft.core.BlockPos;
import net.minecraft.core.dispenser.BlockSource;
import net.minecraft.core.dispenser.DefaultDispenseItemBehavior;
import net.minecraft.core.registries.Registries;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.BucketItem;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.LevelReader;
import net.minecraft.world.level.block.DispenserBlock;
import net.minecraft.world.level.block.LiquidBlock;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.material.Fluid;
import net.minecraft.world.level.material.MapColor;
import net.minecraft.world.level.material.PushReaction;
import net.minecraft.world.phys.Vec3;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.event.lifecycle.FMLCommonSetupEvent;
import net.neoforged.neoforge.common.SoundActions;
import net.neoforged.neoforge.fluids.BaseFlowingFluid;
import net.neoforged.neoforge.fluids.FluidType;
import net.neoforged.neoforge.registries.DeferredBlock;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredItem;
import net.neoforged.neoforge.registries.DeferredRegister;
import net.neoforged.neoforge.registries.NeoForgeRegistries;

/**
 * GENERATED by scripts/chemicals.py: do not edit, change its table and re-run. The chemicals: coloured liquids for vats
 * and silos, each a source, a flowing liquid, a block and a bucket. Slower than water and not so far-reaching (both
 * settings); two sources make no third; nothing drowns, burns or is hurt in one, and a fall into one is broken as water
 * breaks it. Which tank holds which is the world generator's business (its pools), not this class's.
 */
public final class Chemicals {{

    private Chemicals() {{
    }}

    /** One of them: its colour's name, its tint (rgb), and what the game knows it by. */
    public record Chemical(String colour, int tint, DeferredHolder<FluidType, FluidType> type, DeferredHolder<Fluid, Still> still,
            DeferredHolder<Fluid, Running> running, DeferredBlock<LiquidBlock> block, DeferredItem<BucketItem> bucket) {{
    }}
{constant}
    private static final DeferredRegister<FluidType> TYPES = DeferredRegister.create(NeoForgeRegistries.Keys.FLUID_TYPES, {main_class}.MODID);
    private static final DeferredRegister<Fluid> FLUIDS = DeferredRegister.create(Registries.FLUID, {main_class}.MODID);
    /** Every one, in the table's order. */
    public static final List<Chemical> ALL = new ArrayList<>();

    static {{
{rows}
    }}

    private static void add(String colour, int tint, MapColor map) {{
        String id = "chemical_" + colour;
        DeferredHolder<FluidType, FluidType> type = TYPES.register(id, () -> new Kind(FluidType.Properties.create()
                .descriptionId("block." + {main_class}.MODID + "." + id)
                .canDrown(false).fallDistanceModifier(0.0F).canExtinguish(true).canConvertToSource(false).supportsBoating(true)
                .density(1400).viscosity(3000){lit_type}
                .sound(SoundActions.BUCKET_FILL, SoundEvents.BUCKET_FILL)
                .sound(SoundActions.BUCKET_EMPTY, SoundEvents.BUCKET_EMPTY)));
        // (each asks for the others only when the game does, by when all are there)
        var made = new Object() {{
            DeferredHolder<Fluid, Still> still;
            DeferredHolder<Fluid, Running> running;
            DeferredBlock<LiquidBlock> block;
            DeferredItem<BucketItem> bucket;

            BaseFlowingFluid.Properties properties() {{
                return new BaseFlowingFluid.Properties(type, () -> still.get(), () -> running.get())
                        .bucket(() -> bucket.get()).block(() -> block.get()).explosionResistance(100.0F);
            }}
        }};
        made.still = FLUIDS.register(id, () -> new Still(made.properties()));
        made.running = FLUIDS.register("flowing_" + id, () -> new Running(made.properties()));
        made.block = {blocks_class}.BLOCKS.registerBlock(id, p -> new LiquidBlock(made.still.get(), p),
                p -> p.mapColor(map).replaceable().noCollision().strength(100.0F).pushReaction(PushReaction.DESTROY)
                        .noLootTable().liquid().sound(SoundType.EMPTY){lit});
        made.bucket = {blocks_class}.ITEMS.registerItem(id + "_bucket", p -> new BucketItem(made.still.get(), p),
                p -> p.craftRemainder(Items.BUCKET).stacksTo(1));
        ALL.add(new Chemical(colour, tint, type, made.still, made.running, made.block, made.bucket));
    }}

    /** The liquids and their kinds, put to the game; a dispenser pours one out and takes one up. */
    public static void init(IEventBus modEventBus) {{
        TYPES.register(modEventBus);
        FLUIDS.register(modEventBus);
        modEventBus.addListener(FMLCommonSetupEvent.class, event -> event.enqueueWork(() -> ALL
                .forEach(one -> DispenserBlock.registerBehavior(one.bucket().get(), POUR))));
    }}

    /**
     * What sort of liquid they are. 26.x moves a body in a mod's liquid only if the liquid does it itself (it hung still at
     * the height it was put); 1.21.11 did it, and this is how: with its eyes under as in water, else as in lava, heavier.
     * Not by isWaterLike, which makes it water to the whole game: it would hurt an enderman and a blaze, drown a zombie
     * and let a fish breathe.
     */
    private static final class Kind extends FluidType {{

        Kind(Properties properties) {{
            super(properties);
        }}

        @Override
        public boolean move(LivingEntity body, Vec3 input, double gravity) {{
            if (body.isInWater())
                return false; // water beside it: the game moves it
            boolean falling = body.getDeltaMovement().y <= 0.0;
            LiquidMoves moves = (LiquidMoves) body;
            if (body.getFluidInteraction().isEyeInFluidMatching(body, (entity, type, height) -> type instanceof Kind))
                moves.{modid}$travelInWater(input, gravity, falling, body.getY());
            else
                moves.{modid}$travelInLava(input, gravity, falling, body.getY());
            return true;
        }}
    }}

    /** A fall into one is broken, however shallow: asked each time a body looks what liquid it is in (mixin/LiquidFalls).
     *  (26.x asks fallDistanceModifier for lava alone at that point, where 1.21.11 asked it for every liquid.) */
    public static void breakFall(Entity body) {{
        if (body.fallDistance > 0.0 && body.isInFluidType((entity, type, height) -> type instanceof Kind))
            body.resetFallDistance();
    }}

    /** A dispenser pours a bucket out and keeps the empty one, as it does with water. (NeoForge's own behaviour for a
     *  fluid's bucket loses a bucket that is alone in its slot.) An empty bucket takes a chemical up without this. */
    private static final DefaultDispenseItemBehavior POUR = new DefaultDispenseItemBehavior() {{
        @Override
        protected ItemStack execute(BlockSource source, ItemStack stack) {{
            BlockPos before = source.pos().relative(source.state().getValue(DispenserBlock.FACING));
            return stack.getItem() instanceof BucketItem bucket && bucket.emptyContents(null, source.level(), before, null, stack)
                    ? consumeWithRemainder(source, stack, new ItemStack(Items.BUCKET))
                    : super.execute(source, stack);
        }}
    }};

    /** How far off a chemical looks for a drop to run to: no further than it gets. */
    private static int reach() {{
        return Math.clamp(8 / {options}.chemicalFlowLoss(), 1, 4);
    }}

    /** A full block of one. */
    public static final class Still extends BaseFlowingFluid.Source {{

        Still(Properties properties) {{
            super(properties);
        }}

        @Override
        public int getTickDelay(LevelReader level) {{
            return {options}.chemicalFlowDelay();
        }}

        @Override
        protected int getDropOff(LevelReader level) {{
            return {options}.chemicalFlowLoss();
        }}

        @Override
        protected int getSlopeFindDistance(LevelReader level) {{
            return reach();
        }}
    }}

    /** One on the move. */
    public static final class Running extends BaseFlowingFluid.Flowing {{

        Running(Properties properties) {{
            super(properties);
        }}

        @Override
        public int getTickDelay(LevelReader level) {{
            return {options}.chemicalFlowDelay();
        }}

        @Override
        protected int getDropOff(LevelReader level) {{
            return {options}.chemicalFlowLoss();
        }}

        @Override
        protected int getSlopeFindDistance(LevelReader level) {{
            return reach();
        }}
    }}
}}
'''


def java_mixins(modid, package):
    return {"LiquidMoves": f'''package {package}.mixin;

import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.gen.Invoker;

import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.phys.Vec3;

/** GENERATED by scripts/chemicals.py. The game's own two ways of moving a body in a liquid, for fluid/Chemicals to call. */
@Mixin(LivingEntity.class)
public interface LiquidMoves {{

    @Invoker("travelInWater")
    void {modid}$travelInWater(Vec3 input, double gravity, boolean falling, double from);

    @Invoker("travelInLava")
    void {modid}$travelInLava(Vec3 input, double gravity, boolean falling, double from);
}}
''', "LiquidFalls": f'''package {package}.mixin;

import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

import {package}.fluid.Chemicals;

import net.minecraft.world.entity.Entity;

/** GENERATED by scripts/chemicals.py. A body has looked what liquid it is in: a chemical breaks its fall, as water does. */
@Mixin(Entity.class)
abstract class LiquidFalls {{

    @Inject(method = "updateFluidInteraction", at = @At("RETURN"))
    private void {modid}$breakFall(CallbackInfoReturnable<Boolean> looked) {{
        Chemicals.breakFall((Entity) (Object) this);
    }}
}}
'''}


def java_looks(package, main_class):
    return f'''package {package}.client;

import org.joml.Vector4f;
import org.jspecify.annotations.Nullable;

import {package}.{main_class};
import {package}.fluid.Chemicals;

import net.minecraft.client.Camera;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.renderer.block.FluidModel;
import net.minecraft.client.renderer.fog.FogData;
import net.minecraft.client.renderer.fog.environment.FogEnvironment;
import net.minecraft.client.resources.model.sprite.Material;
import net.minecraft.resources.Identifier;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.client.event.RegisterFluidModelsEvent;
import net.neoforged.neoforge.client.extensions.common.IClientFluidTypeExtensions;
import net.neoforged.neoforge.client.extensions.common.RegisterClientExtensionsEvent;
import net.neoforged.neoforge.client.fluid.FluidTintSources;

/**
 * GENERATED by scripts/chemicals.py: do not edit, change it there and re-run. What a chemical looks like: two grey
 * pictures for all of them, tinted; a murk of the same colour round whoever is under one.
 */
public final class ChemicalLooks implements IClientFluidTypeExtensions {{

    // 26.x: a liquid's pictures, tint and layer are a model of its own, and only the murk is still an extension of its kind.
    // (seen through whatever the pictures' own pixels say, as the render layer named outright was before)
    private static final Material STILL = new Material(Identifier.fromNamespaceAndPath({main_class}.MODID, "block/chemical_still"), true);
    private static final Material FLOWING = new Material(Identifier.fromNamespaceAndPath({main_class}.MODID, "block/chemical_flow"), true);
    /** How bright the murk is against the liquid seen from above. */
    private static final float MURK = 0.6F;

    private final int tint;

    private ChemicalLooks(int tint) {{
        this.tint = tint;
    }}

    public static void init(IEventBus modEventBus) {{
        modEventBus.addListener(RegisterClientExtensionsEvent.class, event -> Chemicals.ALL
                .forEach(one -> event.registerFluidType(new ChemicalLooks(one.tint()), one.type().get())));
        modEventBus.addListener(RegisterFluidModelsEvent.class, event -> Chemicals.ALL.forEach(one -> event.register(
                new FluidModel.Unbaked(STILL, FLOWING, null, FluidTintSources.constant(0xFF000000 | one.tint())), one.still(), one.running())));
    }}

    @Override
    public void modifyFogColor(Camera camera, float partialTick, ClientLevel level, int renderDistance, float darkenWorldAmount,
            Vector4f fluidFogColor) {{
        fluidFogColor.set((tint >> 16 & 255) / 255.0F * MURK, (tint >> 8 & 255) / 255.0F * MURK, (tint & 255) / 255.0F * MURK, 1.0F);
    }}

    @Override
    public void modifyFogRender(Camera camera, @Nullable FogEnvironment environment, float renderDistance, float partialTick, FogData fog) {{
        float sight = Math.min(ClientOptions.chemicalSight(), renderDistance);
        fog.environmentalStart = 0.0F;
        fog.environmentalEnd = sight;
        fog.skyEnd = sight;
        fog.cloudEnd = sight;
    }}
}}
'''
