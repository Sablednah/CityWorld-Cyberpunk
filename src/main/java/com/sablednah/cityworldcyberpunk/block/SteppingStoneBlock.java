package com.sablednah.cityworldcyberpunk.block;

import net.minecraft.core.BlockPos;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.VoxelShape;

/**
 * A stepping stone (owner, 2026-11-28: "irregular rounded - but not round - stepping stones"): a flat stone two
 * pixels thick lying on the ground. It has no state; its three outlines and their four turns are the model's,
 * picked by where it lies. CityWorld lays one on the sand of a zen garden's paths (palette part park/zen_step:
 * a thin piece is laid on the ground, not set in it).
 */
public class SteppingStoneBlock extends Block {

    private static final VoxelShape SHAPE = Block.box(2, 0, 2, 14, 2, 14);

    public SteppingStoneBlock(BlockBehaviour.Properties properties) {
        super(properties);
    }

    @Override
    protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        return SHAPE;
    }
}
