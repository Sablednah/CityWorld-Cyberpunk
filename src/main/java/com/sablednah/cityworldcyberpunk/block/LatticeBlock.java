package com.sablednah.cityworldcyberpunk.block;

import com.mojang.serialization.MapCodec;

import net.minecraft.core.BlockPos;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.RotatedPillarBlock;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.VoxelShape;

/**
 * A light lattice: a slim braced member half a block square, along any axis as a log lies. The frame a billboard
 * hangs on (owner, 2026-11-26: "trusswork should go up behind the billboard ... a lighter trusswork").
 */
public class LatticeBlock extends RotatedPillarBlock {

    public static final MapCodec<LatticeBlock> CODEC = simpleCodec(LatticeBlock::new);
    private static final VoxelShape X = Block.box(0, 4, 4, 16, 12, 12), Y = Block.box(4, 0, 4, 12, 16, 12),
            Z = Block.box(4, 4, 0, 12, 12, 16);

    public LatticeBlock(BlockBehaviour.Properties properties) {
        super(properties);
    }

    @Override
    public MapCodec<? extends RotatedPillarBlock> codec() {
        return CODEC;
    }

    @Override
    protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        return switch (state.getValue(AXIS)) {
        case X -> X;
        case Z -> Z;
        default -> Y;
        };
    }
}
