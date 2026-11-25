package com.sablednah.cityworldcyberpunk.block;

import com.mojang.serialization.MapCodec;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.EntityBlock;
import net.minecraft.world.level.block.HorizontalDirectionalBlock;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.IntegerProperty;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.VoxelShape;

/**
 * A bracket on a wall that a power cable hangs from. On its own it is a bracket; with a span (its block entity's
 * {@code cityworld_span}, the offset to the bracket at the other end) its renderer draws the cable between them,
 * sagging. CityWorld's spawn files place a pair with {@code "run": "span"}, which writes the span (7.4); {@code size}
 * is the cable's thickness (0 thin, 1 a feeder, 2 a main), any of them with {@code [size=*]}.
 */
public class CableBracketBlock extends HorizontalDirectionalBlock implements EntityBlock {

    public static final MapCodec<CableBracketBlock> CODEC = simpleCodec(CableBracketBlock::new);
    public static final IntegerProperty SIZE = IntegerProperty.create("size", 0, 2);
    private static final VoxelShape NORTH = Block.box(6, 7, 12, 10, 10, 16), SOUTH = Block.box(6, 7, 0, 10, 10, 4),
            WEST = Block.box(12, 7, 6, 16, 10, 10), EAST = Block.box(0, 7, 6, 4, 10, 10);

    public CableBracketBlock(BlockBehaviour.Properties properties) {
        super(properties);
        registerDefaultState(stateDefinition.any().setValue(FACING, Direction.NORTH).setValue(SIZE, 0));
    }

    @Override
    protected MapCodec<? extends HorizontalDirectionalBlock> codec() {
        return CODEC;
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(FACING, SIZE);
    }

    @Override
    public BlockState getStateForPlacement(BlockPlaceContext context) {
        Direction face = context.getClickedFace();
        return defaultBlockState().setValue(FACING,
                face.getAxis().isHorizontal() ? face : context.getHorizontalDirection().getOpposite());
    }

    @Override
    protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        return switch (state.getValue(FACING)) {
            case SOUTH -> SOUTH;
            case WEST -> WEST;
            case EAST -> EAST;
            default -> NORTH;
        };
    }

    @Override
    public BlockEntity newBlockEntity(BlockPos pos, BlockState state) {
        return new CableBlockEntity(pos, state);
    }
}
