package com.sablednah.cityworldcyberpunk;

import java.util.function.UnaryOperator;

import com.sablednah.cityworldcyberpunk.block.GrateBlock;

import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.IronBarsBlock;
import net.minecraft.world.level.block.LadderBlock;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.StairBlock;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.material.MapColor;
import net.minecraft.world.level.material.PushReaction;
import com.sablednah.cityworldcyberpunk.platform.DeferredBlock;

/**
 * Metal ladders and the fire escape's parts (grate, grate stairs, railing). The fire escapes themselves are three
 * structure templates (data/cityworld_cyberpunk/structure/fire_escape/) that CityWorld stacks up a wall from a spawn
 * file (scripts/fire_escape.py writes both).
 */
public final class FireEscapeBlocks {

    private FireEscapeBlocks() {
    }

    private static final UnaryOperator<BlockBehaviour.Properties> IRON = p -> p.mapColor(MapColor.METAL)
            .strength(3.0F, 6.0F).sound(SoundType.METAL).noOcclusion().requiresCorrectToolForDrops();
    private static final UnaryOperator<BlockBehaviour.Properties> LADDER = p -> p.mapColor(MapColor.METAL)
            .strength(1.5F).sound(SoundType.METAL).noOcclusion().pushReaction(PushReaction.DESTROY);

    public static final DeferredBlock<LadderBlock> METAL_LADDER = add("metal_ladder",
            com.sablednah.cityworldcyberpunk.block.MetalLadderBlock::new, LADDER);
    public static final DeferredBlock<LadderBlock> RUSTY_METAL_LADDER = add("rusty_metal_ladder",
            com.sablednah.cityworldcyberpunk.block.MetalLadderBlock::new, LADDER);
    public static final DeferredBlock<GrateBlock> GRATE = add("fire_escape_grate", GrateBlock::new, IRON);
    public static final DeferredBlock<StairBlock> STAIRS = add("fire_escape_stairs",
            p -> new com.sablednah.cityworldcyberpunk.block.RailStairBlock(Blocks.IRON_BLOCK.defaultBlockState(), p), IRON);
    public static final DeferredBlock<IronBarsBlock> RAILING = add("fire_escape_railing", IronBarsBlock::new, IRON);
    /** The wall kit's grille (the rest of the kit is clutter): here for want of a better home. */
    public static final DeferredBlock<com.sablednah.cityworldcyberpunk.block.VentPlateBlock> VENT_PLATE = add("vent_plate",
            com.sablednah.cityworldcyberpunk.block.VentPlateBlock::new,
            p -> p.mapColor(MapColor.METAL).strength(1.5F, 4.0F).sound(SoundType.METAL).noOcclusion());

    private static <B extends Block> DeferredBlock<B> add(String id, java.util.function.Function<BlockBehaviour.Properties, B> make,
            UnaryOperator<BlockBehaviour.Properties> properties) {
        DeferredBlock<B> block = CyberBlocks.BLOCKS.registerBlock(id, make, properties);
        CyberBlocks.ITEMS.registerSimpleBlockItem(id, block);
        CyberBlocks.ALL.add(block);
        return block;
    }

    /** Loads the class (and so registers its entries) before the registers fire. */
    public static void init() {
    }
}
