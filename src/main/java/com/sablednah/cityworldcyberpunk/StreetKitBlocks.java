package com.sablednah.cityworldcyberpunk;

import java.util.ArrayList;
import java.util.List;
import java.util.function.Function;
import java.util.function.UnaryOperator;

import com.sablednah.cityworldcyberpunk.block.KerbSlabBlock;
import com.sablednah.cityworldcyberpunk.block.RoadMarkSlabBlock;
import com.sablednah.cityworldcyberpunk.block.StallBlock;
import com.sablednah.cityworldcyberpunk.block.StallItem;

import net.minecraft.world.item.Item;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.material.MapColor;
import net.neoforged.neoforge.registries.DeferredBlock;
import net.neoforged.neoforge.registries.DeferredItem;

/**
 * The street kit's blocks with a class of their own (scripts/street_kit.py writes their models, states and loot):
 * the market stall in its colours, and a bridge deck's kerb and centre-line slabs.
 */
public final class StreetKitBlocks {

    private StreetKitBlocks() {
    }

    /** Items that are not a block's own (a stall's other colours), for the creative tab. */
    public static final List<DeferredItem<? extends Item>> EXTRA_ITEMS = new ArrayList<>();

    private static final UnaryOperator<BlockBehaviour.Properties> ROAD = p -> p.mapColor(MapColor.COLOR_BLACK)
            .strength(1.8F, 6.0F).sound(SoundType.STONE).requiresCorrectToolForDrops();

    public static final DeferredBlock<StallBlock> MARKET_STALL = CyberBlocks.BLOCKS.registerBlock("market_stall",
            StallBlock::new, p -> p.mapColor(MapColor.COLOR_RED).strength(2.0F, 4.0F).sound(SoundType.WOOD).noOcclusion()
                    .lightLevel(s -> 11));
    static {
        DeferredItem<? extends Item> red = CyberBlocks.ITEMS.registerSimpleBlockItem("market_stall", MARKET_STALL);
        CyberBlocks.ALL.add(MARKET_STALL);
        StallBlock.ITEMS.put(StallBlock.Colour.RED, red);
        for (StallBlock.Colour colour : new StallBlock.Colour[] { StallBlock.Colour.BLUE, StallBlock.Colour.GREEN,
                StallBlock.Colour.YELLOW }) {
            DeferredItem<StallItem> item = CyberBlocks.ITEMS.registerItem("market_stall_" + colour.getSerializedName(),
                    p -> new StallItem(MARKET_STALL.get(), p, colour));
            StallBlock.ITEMS.put(colour, item);
            EXTRA_ITEMS.add(item);
        }
    }
    public static final DeferredBlock<RoadMarkSlabBlock> SLAB_LINE = add("asphalt_slab_half_broken_line",
            RoadMarkSlabBlock::new, ROAD);
    public static final DeferredBlock<KerbSlabBlock> SLAB_KERB = add("asphalt_slab_kerb", KerbSlabBlock::new, ROAD);

    static <B extends Block> DeferredBlock<B> add(String id, Function<BlockBehaviour.Properties, B> make,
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
