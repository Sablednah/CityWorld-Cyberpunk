package com.sablednah.cityworldcyberpunk.mixin;

import java.util.Set;

import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.gen.Invoker;

import net.minecraft.core.Holder;
import net.minecraft.world.entity.ai.village.poi.PoiType;
import net.minecraft.world.entity.ai.village.poi.PoiTypes;
import net.minecraft.world.level.block.state.BlockState;

/** The game's own way to say which blocks a place of work is found by (platform/Workplaces). */
@Mixin(PoiTypes.class)
public interface PoiTypesInvoker {

    @Invoker("registerBlockStates")
    static void cyberpunk$registerBlockStates(Holder<PoiType> place, Set<BlockState> blocks) {
        throw new AssertionError();
    }
}
