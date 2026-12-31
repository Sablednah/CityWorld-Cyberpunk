package com.sablednah.cityworldcyberpunk.block;

import java.util.EnumMap;
import java.util.Map;

import com.mojang.serialization.MapCodec;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.util.RandomSource;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.LevelReader;
import net.minecraft.world.level.ScheduledTickAccess;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.HorizontalDirectionalBlock;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.BooleanProperty;
import net.minecraft.world.level.block.state.properties.DoubleBlockHalf;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

/**
 * The side wall of a toilet cubicle, two blocks high (block/TallClutterBlock): a thin panel down the middle of its
 * cell, on feet, its top over a standing player's eyes. {@code facing} is the way out of the cubicle. Panels stand one
 * behind another as deep as the cubicle is; the one at the way out has {@code front}: a plate across its whole cell
 * too, in the plane the cubicle doors beside it close in, so a row of cubicles has one flat front.
 */
public class StallPanelBlock extends TallClutterBlock {

    public static final BooleanProperty FRONT = BooleanProperty.create("front");

    /** By the half and the front, for each facing. */
    private static final Map<Direction, VoxelShape> LOWER = shapes(16, false), UPPER = shapes(13, false),
            LOWER_FRONT = shapes(16, true), UPPER_FRONT = shapes(13, true);

    public StallPanelBlock(BlockBehaviour.Properties properties) {
        super(properties, 7, 0, 9, 16);
        registerDefaultState(defaultBlockState().setValue(FRONT, true));
    }

    private static Map<Direction, VoxelShape> shapes(double high, boolean front) {
        VoxelShape north = Block.box(7, 0, 0, 9, high, 16);
        if (front)
            north = Shapes.or(north, Block.box(0, 0, 0.5, 16, high, 2.5));
        return new EnumMap<>(Shapes.rotateHorizontal(north));
    }

    @Override
    protected MapCodec<? extends HorizontalDirectionalBlock> codec() {
        return simpleCodec(StallPanelBlock::new);
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        super.createBlockStateDefinition(builder);
        builder.add(FRONT);
    }

    /** Whether the panel ends here: what stands on toward the way out is not more of the same wall. */
    private static boolean ends(BlockState state, BlockState ahead) {
        return !(ahead.getBlock() instanceof StallPanelBlock && ahead.getValue(FACING) == state.getValue(FACING));
    }

    @Override
    public BlockState getStateForPlacement(BlockPlaceContext context) {
        BlockState state = super.getStateForPlacement(context);
        return state == null ? null : state.setValue(FRONT,
                ends(state, context.getLevel().getBlockState(context.getClickedPos().relative(state.getValue(FACING)))));
    }

    @Override
    protected BlockState updateShape(BlockState state, LevelReader level, ScheduledTickAccess ticks, BlockPos pos,
            Direction direction, BlockPos neighbourPos, BlockState neighbour, RandomSource random) {
        BlockState now = super.updateShape(state, level, ticks, pos, direction, neighbourPos, neighbour, random);
        return now.is(this) && direction == now.getValue(FACING) ? now.setValue(FRONT, ends(now, neighbour)) : now;
    }

    @Override
    protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        boolean lower = state.getValue(BlockStateProperties.DOUBLE_BLOCK_HALF) == DoubleBlockHalf.LOWER;
        return (state.getValue(FRONT) ? lower ? LOWER_FRONT : UPPER_FRONT : lower ? LOWER : UPPER).get(state.getValue(FACING));
    }
}
