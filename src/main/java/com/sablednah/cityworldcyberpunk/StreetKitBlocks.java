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
import com.sablednah.cityworldcyberpunk.platform.DeferredBlock;
import com.sablednah.cityworldcyberpunk.platform.DeferredItem;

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

    /** A billboard panel: panels side by side are one screen (block/BillboardBlock). */
    public static final DeferredBlock<com.sablednah.cityworldcyberpunk.block.BillboardBlock> BILLBOARD = add("billboard",
            com.sablednah.cityworldcyberpunk.block.BillboardBlock::new,
            p -> p.mapColor(MapColor.COLOR_BLACK).strength(1.5F, 4.0F).sound(SoundType.METAL).noOcclusion()
                    .lightLevel(s -> 10));

    /** A street kiosk in four trades, and a food truck in three liveries: one block each, an item a variant. */
    public static final DeferredBlock<com.sablednah.cityworldcyberpunk.block.KioskBlock> KIOSK = CyberBlocks.BLOCKS
            .registerBlock("kiosk", com.sablednah.cityworldcyberpunk.block.KioskBlock::new,
                    p -> p.mapColor(MapColor.COLOR_RED).strength(2.0F, 4.0F).sound(SoundType.METAL).noOcclusion()
                            .lightLevel(s -> 11));
    public static final DeferredBlock<com.sablednah.cityworldcyberpunk.block.TruckBlock> FOOD_TRUCK = CyberBlocks.BLOCKS
            .registerBlock("food_truck", com.sablednah.cityworldcyberpunk.block.TruckBlock::new,
                    p -> p.mapColor(MapColor.COLOR_BLUE).strength(3.0F, 6.0F).sound(SoundType.METAL).noOcclusion()
                            .lightLevel(s -> !s.getValue(com.sablednah.cityworldcyberpunk.block.TruckBlock.BACK)
                                    && (s.getValue(com.sablednah.cityworldcyberpunk.block.TruckBlock.PART)
                                            == com.sablednah.cityworldcyberpunk.block.TruckBlock.Part.BODY
                                            || s.getValue(com.sablednah.cityworldcyberpunk.block.TruckBlock.PART)
                                                    == com.sablednah.cityworldcyberpunk.block.TruckBlock.Part.GALLEY) ? 10 : 0));
    static {
        var kiosk = com.sablednah.cityworldcyberpunk.block.KioskBlock.KIND;
        for (var kind : com.sablednah.cityworldcyberpunk.block.KioskBlock.Kind.values()) {
            DeferredItem<? extends Item> item;
            if (kind == com.sablednah.cityworldcyberpunk.block.KioskBlock.Kind.NOODLE) {
                item = CyberBlocks.ITEMS.registerSimpleBlockItem("kiosk", KIOSK);
                CyberBlocks.ALL.add(KIOSK);
            } else {
                item = CyberBlocks.ITEMS.registerItem("kiosk_" + kind.getSerializedName(),
                        p -> new com.sablednah.cityworldcyberpunk.block.VariantItem<>(KIOSK.get(), p, kiosk, kind));
                EXTRA_ITEMS.add(item);
            }
            com.sablednah.cityworldcyberpunk.block.KioskBlock.ITEMS.put(kind, item);
        }
        var livery = com.sablednah.cityworldcyberpunk.block.TruckBlock.LIVERY;
        for (var paint : com.sablednah.cityworldcyberpunk.block.TruckBlock.Livery.values()) {
            DeferredItem<? extends Item> item;
            if (paint == com.sablednah.cityworldcyberpunk.block.TruckBlock.Livery.BLUE) {
                item = CyberBlocks.ITEMS.registerSimpleBlockItem("food_truck", FOOD_TRUCK);
                CyberBlocks.ALL.add(FOOD_TRUCK);
            } else {
                item = CyberBlocks.ITEMS.registerItem("food_truck_" + paint.getSerializedName(),
                        p -> new com.sablednah.cityworldcyberpunk.block.VariantItem<>(FOOD_TRUCK.get(), p, livery, paint));
                EXTRA_ITEMS.add(item);
            }
            com.sablednah.cityworldcyberpunk.block.TruckBlock.ITEMS.put(paint, item);
        }
    }

    /** A string of lights: a cable bracket whose wire carries bulbs (the cable's block entity and renderer). */
    public static final DeferredBlock<com.sablednah.cityworldcyberpunk.block.CableBracketBlock> FESTOON = add("festoon_bracket",
            com.sablednah.cityworldcyberpunk.block.CableBracketBlock::new,
            p -> p.mapColor(MapColor.METAL).strength(1.5F, 4.0F).sound(SoundType.METAL).noOcclusion().lightLevel(s -> 9));

    /** A line of banners: a cable bracket whose wire carries cloth banners across a street (the cable's renderer). */
    public static final DeferredBlock<com.sablednah.cityworldcyberpunk.block.CableBracketBlock> BANNER = add("banner_bracket",
            com.sablednah.cityworldcyberpunk.block.CableBracketBlock::new,
            p -> p.mapColor(MapColor.METAL).strength(1.5F, 4.0F).sound(SoundType.METAL).noOcclusion());

    /** A light lattice member, for the frame behind a billboard. */
    public static final DeferredBlock<com.sablednah.cityworldcyberpunk.block.LatticeBlock> LIGHT_TRUSS = add("light_truss",
            com.sablednah.cityworldcyberpunk.block.LatticeBlock::new,
            p -> p.mapColor(MapColor.METAL).strength(2.0F, 6.0F).sound(SoundType.METAL).noOcclusion()
                    .requiresCorrectToolForDrops());

    /** A hover car of two blocks, whole and wrecked (scripts/hover_shells.py): what stands in a car park's bays. */
    public static final DeferredBlock<com.sablednah.cityworldcyberpunk.block.CarShellBlock> PARKED_CAR = add("parked_hover_car",
            com.sablednah.cityworldcyberpunk.block.CarShellBlock::new, StreetKitBlocks::shell);
    public static final DeferredBlock<com.sablednah.cityworldcyberpunk.block.WreckedCarBlock> WRECKED_CAR = add("wrecked_hover_car",
            com.sablednah.cityworldcyberpunk.block.WreckedCarBlock::new, StreetKitBlocks::shell);

    private static BlockBehaviour.Properties shell(BlockBehaviour.Properties p) {
        return p.mapColor(MapColor.METAL).strength(2.0F, 4.0F).sound(SoundType.METAL).noOcclusion();
    }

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
