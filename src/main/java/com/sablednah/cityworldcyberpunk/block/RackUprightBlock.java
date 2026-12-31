package com.sablednah.cityworldcyberpunk.block;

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
import net.minecraft.world.level.block.state.properties.BooleanProperty;

/**
 * One cell of a pallet rack's end frame: two posts, front and back, and the lattice between them; it stacks. {@code facing}
 * is the rack's front. {@code left} and {@code right} (block/RunBlock's sides) say where a beam of its rack comes up to it,
 * and the beam is drawn on across this cell to the posts; {@code foot} is the lowest one, which has the plates the posts
 * are bolted down by.
 */
public class RackUprightBlock extends ClutterBlock {

    public static final BooleanProperty LEFT = RunBlock.LEFT;
    public static final BooleanProperty RIGHT = RunBlock.RIGHT;
    public static final BooleanProperty FOOT = BooleanProperty.create("foot");

    public RackUprightBlock(BlockBehaviour.Properties properties) {
        super(properties, 6.5, 0, 0.5, 9.5, 16, 15.5);
        registerDefaultState(defaultBlockState().setValue(LEFT, false).setValue(RIGHT, false).setValue(FOOT, false));
    }

    @Override
    protected MapCodec<? extends HorizontalDirectionalBlock> codec() {
        return simpleCodec(RackUprightBlock::new);
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        super.createBlockStateDefinition(builder);
        builder.add(LEFT, RIGHT, FOOT);
    }

    /** A rack's beam on that side, in line with this frame: a beam has two fronts, so either way round. */
    private static boolean beam(BlockGetter level, BlockPos pos, Direction side) {
        BlockState other = level.getBlockState(pos.relative(side));
        return other.getBlock() instanceof ShelfTopBlock.Beam && other.getValue(FACING).getAxis() != side.getAxis();
    }

    private BlockState joined(BlockState state, BlockGetter level, BlockPos pos) {
        Direction left = state.getValue(FACING).getClockWise();
        return state.setValue(LEFT, beam(level, pos, left)).setValue(RIGHT, beam(level, pos, left.getOpposite()))
                .setValue(FOOT, !level.getBlockState(pos.below()).is(this));
    }

    @Override
    public BlockState getStateForPlacement(BlockPlaceContext context) {
        // (on or under another, in its line)
        BlockState state = super.getStateForPlacement(context);
        if (context.getClickedFace().getAxis().isVertical()) {
            BlockState on = context.getLevel().getBlockState(context.getClickedPos().relative(context.getClickedFace().getOpposite()));
            if (on.is(this))
                state = state.setValue(FACING, on.getValue(FACING));
        }
        return joined(state, context.getLevel(), context.getClickedPos());
    }

    @Override
    protected BlockState updateShape(BlockState state, LevelReader level, ScheduledTickAccess ticks, BlockPos pos,
            Direction direction, BlockPos neighbourPos, BlockState neighbour, RandomSource random) {
        return joined(state, level, pos);
    }
}
