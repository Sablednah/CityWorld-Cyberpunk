package com.sablednah.cityworldcyberpunk;

import net.minecraft.world.item.BlockItem;
import net.minecraft.world.level.block.DoorBlock;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.state.properties.BlockSetType;
import net.minecraft.world.level.material.MapColor;
import net.minecraft.world.level.material.PushReaction;
import com.sablednah.cityworldcyberpunk.platform.DeferredBlock;
import com.sablednah.cityworldcyberpunk.platform.DeferredItem;

/**
 * Blocks for the farms and the gardens (their models and data are scripts/garden.py's): a glass door, raked sand
 * and stepping stones. Which of them CityWorld builds with, and where, is the datapack's business.
 */
public final class GardenBlocks {

    private GardenBlocks() {
    }

    /** A door of glass in a metal frame, opened by hand (a copper door's set: it is no iron door). */
    public static final DeferredBlock<DoorBlock> GLASS_DOOR = CyberBlocks.BLOCKS.registerBlock("glass_door",
            p -> new DoorBlock(BlockSetType.COPPER, p),
            p -> p.mapColor(MapColor.NONE).strength(1.5F).sound(SoundType.GLASS).noOcclusion()
                    .pushReaction(PushReaction.DESTROY));
    public static final DeferredItem<BlockItem> GLASS_DOOR_ITEM = CyberBlocks.ITEMS.registerItem("glass_door",
            p -> new net.minecraft.world.item.DoubleHighBlockItem(GLASS_DOOR.get(), p.useBlockDescriptionPrefix()));

    public static final DeferredBlock<com.sablednah.cityworldcyberpunk.block.RakedSandBlock> RAKED_SAND = CyberBlocks.BLOCKS
            .registerBlock("raked_sand", com.sablednah.cityworldcyberpunk.block.RakedSandBlock::new,
                    p -> p.mapColor(MapColor.SAND).strength(0.5F).sound(SoundType.SAND));
    public static final DeferredItem<BlockItem> RAKED_SAND_ITEM = CyberBlocks.ITEMS.registerSimpleBlockItem("raked_sand",
            RAKED_SAND);

    public static final DeferredBlock<com.sablednah.cityworldcyberpunk.block.SteppingStoneBlock> STEPPING_STONE = CyberBlocks.BLOCKS
            .registerBlock("stepping_stone", com.sablednah.cityworldcyberpunk.block.SteppingStoneBlock::new,
                    p -> p.mapColor(MapColor.STONE).strength(1.5F, 6.0F).sound(SoundType.STONE).noOcclusion());
    public static final DeferredItem<BlockItem> STEPPING_STONE_ITEM = CyberBlocks.ITEMS
            .registerSimpleBlockItem("stepping_stone", STEPPING_STONE);

    public static void init() {
        // the fields above register on class load
    }
}
