package com.sablednah.cityworldcyberpunk;

import java.util.function.Supplier;

import net.minecraft.world.item.BlockItem;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.material.MapColor;
import com.sablednah.cityworldcyberpunk.platform.DeferredBlock;
import com.sablednah.cityworldcyberpunk.platform.DeferredItem;

/**
 * What the mod puts in the sky (its templates and data are scripts/sky.py's): the searchlight a patrol craft
 * carries. The craft, the aerostat and the giant holograms are structure templates of the mod's other blocks.
 */
public final class SkyBlocks {

    private SkyBlocks() {
    }

    public static final DeferredBlock<com.sablednah.cityworldcyberpunk.block.SearchlightBlock> SEARCHLIGHT = CyberBlocks.BLOCKS
            .registerBlock("searchlight", com.sablednah.cityworldcyberpunk.block.SearchlightBlock::new,
                    p -> p.mapColor(MapColor.METAL).strength(2.0F, 6.0F).sound(SoundType.METAL).noOcclusion()
                            .lightLevel(s -> 12));
    public static final DeferredItem<BlockItem> SEARCHLIGHT_ITEM = CyberBlocks.ITEMS.registerSimpleBlockItem("searchlight",
            SEARCHLIGHT);
    public static final Supplier<BlockEntityType<com.sablednah.cityworldcyberpunk.block.SearchlightBlockEntity>> SEARCHLIGHT_ENTITY =
            CyberBlockEntities.TYPES.register("searchlight", () -> com.sablednah.cityworldcyberpunk.platform.BlockEntityTypes.of(
                    com.sablednah.cityworldcyberpunk.block.SearchlightBlockEntity::new, SEARCHLIGHT.get()));

    public static void init() {
        // the fields above register on class load
    }
}
