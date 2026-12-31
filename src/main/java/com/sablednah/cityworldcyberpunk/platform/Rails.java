package com.sablednah.cityworldcyberpunk.platform;

import net.minecraft.core.BlockPos;
import net.minecraft.tags.BlockTags;
import net.minecraft.world.entity.vehicle.AbstractMinecart;

/** Where the rail is that a cart runs on: the block it is in, or the one below (as the game itself looks for it). */
public final class Rails {

    private Rails() {
    }

    public static BlockPos under(AbstractMinecart cart) {
        BlockPos at = BlockPos.containing(cart.position());
        return cart.level().getBlockState(at.below()).is(BlockTags.RAILS) ? at.below() : at;
    }
}
