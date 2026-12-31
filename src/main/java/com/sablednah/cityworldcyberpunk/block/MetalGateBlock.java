package com.sablednah.cityworldcyberpunk.block;

import java.util.Optional;

import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.level.block.FenceGateBlock;
import net.minecraft.world.level.block.state.BlockBehaviour;

/** A gate for the metal fences: two leaves of the fence's own panel between steel posts, an iron door's sound. */
public class MetalGateBlock extends FenceGateBlock {

    public MetalGateBlock(BlockBehaviour.Properties properties) {
        super(com.sablednah.cityworldcyberpunk.platform.MetalGates.IRON, properties);
    }
}
