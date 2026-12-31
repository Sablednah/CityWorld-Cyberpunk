package com.sablednah.cityworldcyberpunk;

import java.util.function.Function;
import java.util.function.UnaryOperator;

import com.sablednah.cityworldcyberpunk.block.AtmBlock;
import com.sablednah.cityworldcyberpunk.block.ClutterBlock;
import com.sablednah.cityworldcyberpunk.block.EndSignBlock;
import com.sablednah.cityworldcyberpunk.block.PostBlock;
import com.sablednah.cityworldcyberpunk.block.RoadMarkBlock;
import com.sablednah.cityworldcyberpunk.block.TallClutterBlock;

import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.SlabBlock;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.material.MapColor;

/**
 * The roadside: a worn road, the road signs, a charging post, parcel lockers and a cash machine (pictures, models,
 * loot and names: {@code scripts/roadside.py}). CityWorld finds the road's parts from its surface by their names
 * ({@code worn_asphalt_crosswalk}, {@code asphalt_stop_line}) and a sign by its own ({@code speedlimit_30},
 * {@code speedlimit_30_us} in a world that drives on the right).
 */
public final class RoadsideBlocks {

    /** A sign's plate in its cell, facing north; a lit one's light. */
    private static final double[] PLATE = { 1, 0, 6, 15, 16, 9 };
    private static final int SIGN_LIGHT = 4;

    static {
        for (String id : new String[] { "asphalt_pothole", "asphalt_stop_line", "worn_asphalt", "worn_asphalt_crack",
                "worn_asphalt_pothole", "worn_asphalt_stop_line", "worn_asphalt_manhole" })
            add(id, Block::new, road());
        add("worn_asphalt_half_broken_line", RoadMarkBlock::new, road());
        add("worn_asphalt_crosswalk", RoadMarkBlock::new, road());
        add("worn_asphalt_slab", SlabBlock::new, road());
        add("roadsign_rod", PostBlock::new, metal(0));
        for (String id : new String[] { "stop", "give_way", "give_way_us" })
            sign(id, SIGN_LIGHT);
        for (String id : new String[] { "dead_end", "dead_end_us", "tunnel", "tunnel_us", "steep_ascent", "steep_descent",
                "motorway", "motorway_end" })
            sign(id, 0);
        for (int limit = 10; limit <= 120; limit += 10) {
            add("speedlimit_" + limit, p -> new EndSignBlock(p, PLATE[0], PLATE[1], PLATE[2], PLATE[3], PLATE[4], PLATE[5]),
                    metal(SIGN_LIGHT));
            sign("speedlimit_" + limit + "_us", SIGN_LIGHT);
        }
        add("charging_post", p -> new TallClutterBlock(p, 3, 8, 14, 16), metal(7));
        add("parcel_lockers", p -> new ClutterBlock(p, 0, 0, 10, 16, 16, 16), metal(4));
        add("neon_atm", p -> new AtmBlock(p, 1, 0, 3, 15, 16, 16), metal(8));
    }

    private RoadsideBlocks() {
    }

    private static UnaryOperator<BlockBehaviour.Properties> road() {
        return p -> p.mapColor(MapColor.COLOR_GRAY).strength(1.8F, 6.0F).sound(SoundType.STONE).requiresCorrectToolForDrops();
    }

    private static UnaryOperator<BlockBehaviour.Properties> metal(int light) {
        return p -> p.mapColor(MapColor.METAL).strength(1.5F, 6.0F).sound(SoundType.METAL).noOcclusion().lightLevel(s -> light);
    }

    private static void sign(String id, int light) {
        add(id, p -> new ClutterBlock(p, PLATE[0], PLATE[1], PLATE[2], PLATE[3], PLATE[4], PLATE[5]), metal(light));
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
