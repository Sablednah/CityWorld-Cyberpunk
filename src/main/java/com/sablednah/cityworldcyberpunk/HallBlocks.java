package com.sablednah.cityworldcyberpunk;

import java.util.function.Function;
import java.util.function.UnaryOperator;

import com.sablednah.cityworldcyberpunk.block.KerbBlock;
import com.sablednah.cityworldcyberpunk.block.RailStairBlock;

import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.material.MapColor;

/**
 * The kerb and the stairs of a building's stairwell, in this mod's look (pictures, models, loot and names:
 * {@code scripts/halls.py}). CityWorld finds the kerb from the road by its name ({@code sidewalk_step}), and a
 * stair's landing from the stair's ({@code <stem>_stairs}, {@code <stem>_platform}).
 */
public final class HallBlocks {

    static {
        add("sidewalk_step", KerbBlock::new, stone(0).andThen(BlockBehaviour.Properties::noOcclusion)::apply);
        stairs("lit_concrete", Blocks.SMOOTH_STONE, 4);
        stairs("lit_marble", Blocks.SMOOTH_STONE, 4);
        stairs("worn_concrete", Blocks.SMOOTH_STONE, 0);
    }

    private HallBlocks() {
    }

    private static UnaryOperator<BlockBehaviour.Properties> stone(int light) {
        return p -> p.mapColor(MapColor.COLOR_GRAY).strength(1.8F, 6.0F).sound(SoundType.STONE).requiresCorrectToolForDrops()
                .lightLevel(s -> light);
    }

    private static void stairs(String stem, Block base, int light) {
        add(stem + "_stairs", p -> new RailStairBlock(base.defaultBlockState(), p), stone(light));
        add(stem + "_platform", Block::new, stone(0));
    }

    private static void add(String id, Function<BlockBehaviour.Properties, Block> make, UnaryOperator<BlockBehaviour.Properties> properties) {
        var block = CyberBlocks.BLOCKS.registerBlock(id, make, properties);
        CyberBlocks.ITEMS.registerSimpleBlockItem(id, block);
        CyberBlocks.ALL.add(block);
    }

    /** Loads the class (and so registers its entries) before the registers fire. */
    public static void init() {
    }
}
