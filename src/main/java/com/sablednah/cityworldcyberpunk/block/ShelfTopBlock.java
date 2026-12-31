package com.sablednah.cityworldcyberpunk.block;

import com.mojang.serialization.MapCodec;

import net.minecraft.core.BlockPos;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.HorizontalDirectionalBlock;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.shapes.VoxelShape;

/**
 * A piece (block/ClutterBlock) whose top holds up whatever stands on it as a whole block's does, though it is less than
 * one: a rack's beams with the deck between them, a loaded pallet with another on it, a conveyor.
 */
public class ShelfTopBlock extends ClutterBlock {

    private static final VoxelShape HOLDS = Block.box(0, 12, 0, 16, 16, 16);

    private final double x0, y0, z0, x1, y1, z1;

    public ShelfTopBlock(BlockBehaviour.Properties properties, double x0, double y0, double z0, double x1, double y1, double z1) {
        super(properties, x0, y0, z0, x1, y1, z1);
        this.x0 = x0;
        this.y0 = y0;
        this.z0 = z0;
        this.x1 = x1;
        this.y1 = y1;
        this.z1 = z1;
    }

    @Override
    protected MapCodec<? extends HorizontalDirectionalBlock> codec() {
        return simpleCodec(p -> new ShelfTopBlock(p, x0, y0, z0, x1, y1, z1));
    }

    @Override
    protected VoxelShape getBlockSupportShape(BlockState state, BlockGetter level, BlockPos pos) {
        return HOLDS;
    }

    /** A rack's beam: a frame it comes up to (block/RackUprightBlock) knows it by this. */
    public static class Beam extends ShelfTopBlock {

        public Beam(BlockBehaviour.Properties properties) {
            super(properties, 0, 12, 0.5, 16, 16, 15.5);
        }

        @Override
        protected MapCodec<? extends HorizontalDirectionalBlock> codec() {
            return simpleCodec(Beam::new);
        }
    }
}
