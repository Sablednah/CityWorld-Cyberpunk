package com.sablednah.cityworldcyberpunk.platform;

import com.sablednah.cityworldcyberpunk.mixin.PoiTypesInvoker;

import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.world.entity.ai.village.poi.PoiType;

/** The game finds a place of work by its block, in a list that it fills for its own places as it registers them. */
public final class Workplaces {

    private Workplaces() {
    }

    /** Puts a registered place's blocks in that list. (Left out, nobody ever takes the job, and nothing says why.) */
    public static void open(PoiType place) {
        PoiTypesInvoker.cyberpunk$registerBlockStates(BuiltInRegistries.POINT_OF_INTEREST_TYPE.wrapAsHolder(place), place.matchingStates());
    }
}
