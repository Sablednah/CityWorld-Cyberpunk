package com.sablednah.cityworldcyberpunk;

import java.util.function.Supplier;

import com.sablednah.cityworldcyberpunk.block.HologramBlock;
import com.sablednah.cityworldcyberpunk.block.HologramBlockEntity;
import com.sablednah.cityworldcyberpunk.block.HologramItem;
import com.sablednah.cityworldcyberpunk.block.HologramRecipe;

import net.minecraft.core.registries.Registries;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.crafting.RecipeSerializer;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.material.MapColor;
import net.minecraft.world.level.material.PushReaction;
import com.sablednah.cityworldcyberpunk.compat.DeferredBlock;
import com.sablednah.cityworldcyberpunk.compat.DeferredItem;
import com.sablednah.cityworldcyberpunk.compat.DeferredRegister;

/** Holograms: the block, its item, the plate that makes one, and the crafting rule (block/Hologram*.java); and the
 * cable spool, which shares the data-component register. */
public final class HoloBlocks {

    private HoloBlocks() {
    }

    public static final DeferredRegister<RecipeSerializer<?>> RECIPES = DeferredRegister.create(Registries.RECIPE_SERIALIZER,
            CyberpunkMod.MODID);

    /**
     * The block a hologram item shows (and its block entity, once placed). 1.20.1: no data components; it is the
     * item's {@code BlockEntityTag.shown}, which the game hands the placed block entity itself.
     */
    public static BlockState shown(net.minecraft.world.item.ItemStack stack) {
        net.minecraft.nbt.CompoundTag tag = net.minecraft.world.item.BlockItem.getBlockEntityData(stack);
        return tag == null || !tag.contains("shown") ? null
                : BlockState.CODEC.parse(net.minecraft.nbt.NbtOps.INSTANCE, tag.get("shown")).result().orElse(null);
    }

    public static void show(net.minecraft.world.item.ItemStack stack, BlockState state) {
        BlockState.CODEC.encodeStart(net.minecraft.nbt.NbtOps.INSTANCE, state).result()
                .ifPresent(tag -> stack.getOrCreateTagElement("BlockEntityTag").put("shown", tag));
    }

    public static final DeferredBlock<HologramBlock> HOLOGRAM = CyberBlocks.BLOCKS.registerBlock("hologram",
            HologramBlock::new, p -> p.mapColor(MapColor.COLOR_LIGHT_BLUE).strength(0.1F).sound(SoundType.GLASS).noCollission()
                    .noOcclusion().lightLevel(s -> 7).isViewBlocking((s, l, pos) -> false)
                    .isSuffocating((s, l, pos) -> false).pushReaction(PushReaction.DESTROY));
    public static final DeferredItem<HologramItem> HOLOGRAM_ITEM = CyberBlocks.ITEMS.registerItem("hologram",
            p -> new HologramItem(HOLOGRAM.get(), p));
    /** Quartz and redstone: one plate makes one hologram and is used up. */
    public static final DeferredItem<Item> PLATE = CyberBlocks.ITEMS.registerSimpleItem("holographic_plate");

    public static final Supplier<BlockEntityType<HologramBlockEntity>> ENTITY = CyberBlockEntities.TYPES.register("hologram",
            () -> BlockEntityType.Builder.of(HologramBlockEntity::new, HOLOGRAM.get()).build(null));

    public static final Supplier<RecipeSerializer<HologramRecipe>> RECIPE = RECIPES.register("hologram",
            () -> new net.minecraft.world.item.crafting.SimpleCraftingRecipeSerializer<>(HologramRecipe::new));

    /** Where a cable spool's cable started: the first bracket it was used on (block/CableSpoolItem). 1.20.1: in the
     * item's tag, {@code cable_start}. */
    public static net.minecraft.core.BlockPos cableStart(net.minecraft.world.item.ItemStack stack) {
        return stack.getTag() != null && stack.getTag().contains("cable_start")
                ? net.minecraft.nbt.NbtUtils.readBlockPos(stack.getTag().getCompound("cable_start")) : null;
    }

    public static void cableStart(net.minecraft.world.item.ItemStack stack, net.minecraft.core.BlockPos pos) {
        if (pos == null)
            stack.removeTagKey("cable_start");
        else
            stack.getOrCreateTag().put("cable_start", net.minecraft.nbt.NbtUtils.writeBlockPos(pos));
    }
    public static final DeferredItem<com.sablednah.cityworldcyberpunk.block.CableSpoolItem> CABLE_SPOOL = CyberBlocks.ITEMS
            .registerItem("cable_spool", com.sablednah.cityworldcyberpunk.block.CableSpoolItem::new);

    /** A statue's plinth, which stands a figure of one of the world's players on itself (block/StatuePlinth*.java). */
    public static final DeferredBlock<com.sablednah.cityworldcyberpunk.block.StatuePlinthBlock> PLINTH = CyberBlocks.BLOCKS
            .registerBlock("statue_plinth", com.sablednah.cityworldcyberpunk.block.StatuePlinthBlock::new,
                    p -> p.mapColor(MapColor.COLOR_BLACK).strength(3.0F, 6.0F).sound(SoundType.STONE).lightLevel(s -> 6));
    public static final DeferredItem<net.minecraft.world.item.BlockItem> PLINTH_ITEM = CyberBlocks.ITEMS
            .registerSimpleBlockItem("statue_plinth", PLINTH);
    public static final Supplier<BlockEntityType<com.sablednah.cityworldcyberpunk.block.StatuePlinthBlockEntity>> PLINTH_ENTITY =
            CyberBlockEntities.TYPES.register("statue_plinth", () -> BlockEntityType.Builder.of(
                    com.sablednah.cityworldcyberpunk.block.StatuePlinthBlockEntity::new, PLINTH.get()).build(null));

    /** A hydroponic bed (block/WetRootsBlock): crops grow on it, and it holds water. Here for want of a class of its own. */
    public static final DeferredBlock<com.sablednah.cityworldcyberpunk.block.WetRootsBlock> WET_ROOTS = CyberBlocks.BLOCKS
            .registerBlock("wet_roots", com.sablednah.cityworldcyberpunk.block.WetRootsBlock::new,
                    p -> p.mapColor(MapColor.COLOR_GREEN).strength(1.0F, 3.0F).sound(SoundType.MANGROVE_ROOTS).noOcclusion()
                            .isViewBlocking((s, l, pos) -> false).isSuffocating((s, l, pos) -> false));
    public static final DeferredItem<net.minecraft.world.item.BlockItem> WET_ROOTS_ITEM = CyberBlocks.ITEMS
            .registerSimpleBlockItem("wet_roots", WET_ROOTS);

    /** Seamless glass as a pane (its block is one of CyberBlocks' table): it joins as any pane does. */
    public static final DeferredBlock<net.minecraft.world.level.block.IronBarsBlock> GLASS_PANE = CyberBlocks.BLOCKS
            .registerBlock("seamless_glass_pane", net.minecraft.world.level.block.IronBarsBlock::new,
                    p -> p.mapColor(MapColor.NONE).strength(0.3F).sound(SoundType.GLASS).noOcclusion());
    public static final DeferredItem<net.minecraft.world.item.BlockItem> GLASS_PANE_ITEM = CyberBlocks.ITEMS
            .registerSimpleBlockItem("seamless_glass_pane", GLASS_PANE);

    /** A metal park bench (block/BenchBlock): a stair block by another look, sat on by using it. */
    public static final DeferredBlock<com.sablednah.cityworldcyberpunk.block.BenchBlock> BENCH = CyberBlocks.BLOCKS
            .registerBlock("metal_bench", p -> new com.sablednah.cityworldcyberpunk.block.BenchBlock(
                    net.minecraft.world.level.block.Blocks.IRON_BLOCK.defaultBlockState(), p),
                    p -> p.mapColor(MapColor.METAL).strength(2.0F, 6.0F).sound(SoundType.METAL).noOcclusion());
    public static final DeferredItem<net.minecraft.world.item.BlockItem> BENCH_ITEM = CyberBlocks.ITEMS
            .registerSimpleBlockItem("metal_bench", BENCH);

    public static void init() {
        // the fields above register on class load
    }
}
