package com.sablednah.cityworldcyberpunk.block;

import com.mojang.serialization.MapCodec;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.util.RandomSource;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.LevelReader;
import net.minecraft.world.level.ScheduledTickAccess;
import net.minecraft.world.level.block.FenceGateBlock;
import net.minecraft.world.level.block.IronBarsBlock;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;

/**
 * A metal fence: vanilla's bars (a thin panel that joins its neighbours) that also joins a metal gate set in line
 * with it, as a wooden fence joins its gate. Vanilla's bars join only bars, walls and solid faces.
 */
public class MetalFenceBlock extends IronBarsBlock {

    public static final MapCodec<MetalFenceBlock> CODEC = simpleCodec(MetalFenceBlock::new);

    public MetalFenceBlock(BlockBehaviour.Properties properties) {
        super(properties);
    }

    @Override
    public MapCodec<? extends IronBarsBlock> codec() {
        return CODEC;
    }

    private static BlockState withGates(BlockState state, BlockGetter level, BlockPos pos) {
        for (Direction d : Direction.Plane.HORIZONTAL) {
            BlockState there = level.getBlockState(pos.relative(d));
            if (there.getBlock() instanceof MetalGateBlock && FenceGateBlock.connectsToDirection(there, d))
                state = state.setValue(PROPERTY_BY_DIRECTION.get(d), true);
        }
        return state;
    }

    @Override
    public BlockState getStateForPlacement(BlockPlaceContext context) {
        BlockState state = super.getStateForPlacement(context);
        return state == null ? null : withGates(state, context.getLevel(), context.getClickedPos());
    }

    @Override
    protected BlockState updateShape(BlockState state, LevelReader level, ScheduledTickAccess ticks, BlockPos pos,
            Direction direction, BlockPos neighbourPos, BlockState neighbour, RandomSource random) {
        return withGates(super.updateShape(state, level, ticks, pos, direction, neighbourPos, neighbour, random), level, pos);
    }
}
