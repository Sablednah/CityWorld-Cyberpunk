package com.sablednah.cityworldcyberpunk.platform;

import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.state.properties.BlockSetType;
import net.minecraft.world.level.block.state.properties.WoodType;

/** The game's fence gate has its two sounds from the wood it is made of (NeoForge lets a gate name them): an iron one. */
public final class MetalGates {

    /** (Not one of the game's woods: nothing looks it up by its name.) */
    public static final WoodType IRON = new WoodType("cityworld_cyberpunk_iron", BlockSetType.IRON, SoundType.METAL, SoundType.METAL,
            SoundEvents.IRON_TRAPDOOR_CLOSE, SoundEvents.IRON_TRAPDOOR_OPEN);

    private MetalGates() {
    }
}
