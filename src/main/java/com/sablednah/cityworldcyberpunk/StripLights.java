package com.sablednah.cityworldcyberpunk;

import java.util.function.UnaryOperator;

import com.sablednah.cityworldcyberpunk.block.StripLightBlock;

import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.material.MapColor;
import net.minecraft.world.level.material.PushReaction;
import com.sablednah.cityworldcyberpunk.platform.DeferredBlock;

/**
 * The fluorescent strip lights, a good one and a failing one (scripts/strip_lights.py writes the models, states, loot
 * and pictures; owner, 2026-12-28: "can we port floresent lights to [cyberpunk] too - in the building pools and
 * subways same as citykit"). CityWorld 8.2 lays them, from the look's copy of its {@code light/strip} pools, along a
 * subway's walls and on the ceilings of offices, shops and works.
 */
public final class StripLights {

    private StripLights() {
    }

    /** How bright each is: a failing one's flicker is a moving picture, and its light never changes. */
    private static final int GOOD = 15, FAILING = 7;

    public static final DeferredBlock<StripLightBlock> STRIP = StreetKitBlocks.add("strip_light", StripLightBlock::new, fitting(GOOD));
    public static final DeferredBlock<StripLightBlock> FLICKERING = StreetKitBlocks.add("flickering_strip_light", StripLightBlock::new,
            fitting(FAILING));

    /** A slim fitting that is walked through and comes away at a touch. */
    private static UnaryOperator<BlockBehaviour.Properties> fitting(int light) {
        return p -> p.mapColor(MapColor.METAL).strength(0.3F).sound(SoundType.GLASS).noCollission().noOcclusion()
                .lightLevel(s -> light).pushReaction(PushReaction.DESTROY);
    }

    /** Loads the class, so its blocks are registered. */
    public static void init() {
    }
}
