package com.sablednah.cityworldcyberpunk.block;

import net.minecraft.core.BlockPos;
import net.minecraft.world.level.LevelReader;
import net.minecraft.world.level.block.LadderBlock;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;

/**
 * A steel ladder: it stands on its own, so a fire escape's drop ladder can hang from the lowest landing clear of
 * the wall (a wooden ladder falls off without a block behind it).
 */
public class MetalLadderBlock extends LadderBlock {

    public MetalLadderBlock(BlockBehaviour.Properties properties) {
        super(properties);
    }

    @Override
    protected boolean canSurvive(BlockState state, LevelReader level, BlockPos pos) {
        return true;
    }
}
