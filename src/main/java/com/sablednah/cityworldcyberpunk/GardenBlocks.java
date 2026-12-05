package com.sablednah.cityworldcyberpunk;

import net.minecraft.world.item.BlockItem;
import net.minecraft.world.level.block.DoorBlock;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.state.properties.BlockSetType;
import net.minecraft.world.level.material.MapColor;
import net.minecraft.world.level.material.PushReaction;
import com.sablednah.cityworldcyberpunk.compat.DeferredBlock;
import com.sablednah.cityworldcyberpunk.compat.DeferredItem;

/**
 * Blocks for the farms and the gardens (their models and data are scripts/garden.py's): a glass door, raked sand
 * and stepping stones. Which of them CityWorld builds with, and where, is the datapack's business.
 */
public final class GardenBlocks {

    private GardenBlocks() {
    }

    /** 1.20.1: no copper doors on this line; a set of the mod's own, an iron door's sounds but opened by hand. */
    private static final BlockSetType GLASS = BlockSetType.register(new BlockSetType("cityworld_cyberpunk_glass", true,
            net.minecraft.world.level.block.SoundType.METAL, net.minecraft.sounds.SoundEvents.IRON_DOOR_CLOSE,
            net.minecraft.sounds.SoundEvents.IRON_DOOR_OPEN, net.minecraft.sounds.SoundEvents.IRON_TRAPDOOR_CLOSE,
            net.minecraft.sounds.SoundEvents.IRON_TRAPDOOR_OPEN, net.minecraft.sounds.SoundEvents.METAL_PRESSURE_PLATE_CLICK_OFF,
            net.minecraft.sounds.SoundEvents.METAL_PRESSURE_PLATE_CLICK_ON, net.minecraft.sounds.SoundEvents.STONE_BUTTON_CLICK_OFF,
            net.minecraft.sounds.SoundEvents.STONE_BUTTON_CLICK_ON));

    /** A door of glass in a metal frame, opened by hand (a copper door's set: it is no iron door). */
    public static final DeferredBlock<DoorBlock> GLASS_DOOR = CyberBlocks.BLOCKS.registerBlock("glass_door",
            p -> new DoorBlock(p, GLASS),
            p -> p.mapColor(MapColor.NONE).strength(1.5F).sound(SoundType.GLASS).noOcclusion()
                    .pushReaction(PushReaction.DESTROY));
    public static final DeferredItem<BlockItem> GLASS_DOOR_ITEM = CyberBlocks.ITEMS.registerItem("glass_door",
            p -> new net.minecraft.world.item.DoubleHighBlockItem(GLASS_DOOR.get(), p));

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
