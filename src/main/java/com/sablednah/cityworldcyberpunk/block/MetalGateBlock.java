package com.sablednah.cityworldcyberpunk.block;

import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.level.block.FenceGateBlock;
import net.minecraft.world.level.block.state.BlockBehaviour;

/** A gate for the metal fences: two leaves of the fence's own panel between steel posts, an iron door's sound. */
public class MetalGateBlock extends FenceGateBlock {

    public MetalGateBlock(BlockBehaviour.Properties properties) {
        super(properties, SoundEvents.IRON_TRAPDOOR_OPEN, SoundEvents.IRON_TRAPDOOR_CLOSE); // (1.20.1: Forge's sounds form)
    }
}
