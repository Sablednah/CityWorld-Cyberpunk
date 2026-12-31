package com.sablednah.cityworldcyberpunk.compat;

import net.minecraft.core.BlockPos;
import net.minecraft.world.Container;
import net.minecraft.world.Containers;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;

/** 1.20.1: what 1.21.1's {@code Containers.dropContentsOnDestroy} does: a block that goes drops what it held. */
public final class Contents {

    private Contents() {
    }

    public static void drop(BlockState state, BlockState now, Level level, BlockPos pos) {
        if (state.is(now.getBlock()))
            return;
        if (level.getBlockEntity(pos) instanceof Container container) {
            Containers.dropContents(level, pos, container);
            level.updateNeighbourForOutputSignal(pos, state.getBlock());
        }
    }
}
