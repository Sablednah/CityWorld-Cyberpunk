package com.sablednah.cityworldcyberpunk;

import java.util.function.UnaryOperator;

import net.minecraft.world.level.block.PoweredRailBlock;
import net.minecraft.world.level.block.RailBlock;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.material.MapColor;
import com.sablednah.cityworldcyberpunk.compat.DeferredBlock;

/**
 * The rail kit (scripts/rail_kit.py writes the models, states, loot and the #minecraft:rails tag): maglev track
 * for the lines above ground and a monorail beam for the subway, each with a booster.
 *
 * <p>They are the game's own rail classes under our ids, so everything that knows a rail knows these: a minecart,
 * a train mod's train, and CityWorld, which lays whatever block the look's {@code fittings/rail} pools name
 * (scripts/gen_data.py). Only the model differs. A booster is a powered rail: CityWorld stands it on a block of
 * redstone, as it does the game's.
 */
public final class RailBlocks {

    private RailBlocks() {
    }

    private static final UnaryOperator<BlockBehaviour.Properties> TRACK = p -> p.mapColor(MapColor.METAL).noCollission()
            .strength(0.7F).sound(SoundType.METAL);

    /** 1.20.1: only a class of its own may say that it is a powered rail; the public constructor makes an activator rail. */
    private static PoweredRailBlock booster(BlockBehaviour.Properties p) {
        return new com.sablednah.cityworldcyberpunk.platform.BoosterRailBlock(p) {
        };
    }

    public static final DeferredBlock<RailBlock> MAGLEV_RAIL = StreetKitBlocks.add("maglev_rail", RailBlock::new, TRACK);
    public static final DeferredBlock<PoweredRailBlock> MAGLEV_BOOSTER = StreetKitBlocks.add("maglev_booster",
            RailBlocks::booster, TRACK);
    public static final DeferredBlock<RailBlock> MONORAIL = StreetKitBlocks.add("monorail", RailBlock::new, TRACK);
    public static final DeferredBlock<PoweredRailBlock> MONORAIL_BOOSTER = StreetKitBlocks.add("monorail_booster",
            RailBlocks::booster, TRACK);

    /** Loads the class, so its blocks are registered. */
    public static void init() {
    }
}
