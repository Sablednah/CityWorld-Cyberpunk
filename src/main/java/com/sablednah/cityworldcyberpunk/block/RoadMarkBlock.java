package com.sablednah.cityworldcyberpunk.block;

import com.mojang.serialization.MapCodec;

import net.minecraft.core.Direction;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.HorizontalDirectionalBlock;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;

/**
 * A road block with a marking on top, turned by {@code facing}: a half line's stripe lies on the edge its facing
 * names, so two placed facing each other make one line a half-block wide down the middle of a road (owner,
 * 2026-11-24). A player places one with the stripe on the side they face; CityWorld's road kit lays them by name.
 */
public class RoadMarkBlock extends HorizontalDirectionalBlock {

    public static final MapCodec<RoadMarkBlock> CODEC = simpleCodec(RoadMarkBlock::new);

    public RoadMarkBlock(BlockBehaviour.Properties properties) {
        super(properties);
        registerDefaultState(stateDefinition.any().setValue(FACING, Direction.NORTH));
    }

    @Override
    protected MapCodec<? extends HorizontalDirectionalBlock> codec() {
        return CODEC;
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(FACING);
    }

    @Override
    public BlockState getStateForPlacement(BlockPlaceContext context) {
        return defaultBlockState().setValue(FACING, context.getHorizontalDirection());
    }
}
