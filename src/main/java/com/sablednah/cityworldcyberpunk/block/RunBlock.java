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
 * A piece that joins the next one of its kind into a run across its front: a shop's aisle shelf, a rail of
 * clothes, a whiteboard two wide. {@code left} and {@code right} say whether it goes on that way (an end shows
 * its end panel, its post, its frame): left is the front turned clockwise seen from above, the left hand of
 * whoever stands looking at the front. A piece with a wall behind it (a whiteboard) joins only a neighbour that
 * faces as it does; one with two fronts (a shelf between two aisles) joins any neighbour in line with it.
 */
public class RunBlock extends VariantBlock {

    public static final BooleanProperty LEFT = BooleanProperty.create("left");
    public static final BooleanProperty RIGHT = BooleanProperty.create("right");

    private final double x0, y0, z0, x1, y1, z1;
    private final boolean twoSided;

    public RunBlock(BlockBehaviour.Properties properties, double x0, double y0, double z0, double x1, double y1,
            double z1, boolean twoSided) {
        super(properties, x0, y0, z0, x1, y1, z1);
        this.x0 = x0;
        this.y0 = y0;
        this.z0 = z0;
        this.x1 = x1;
        this.y1 = y1;
        this.z1 = z1;
        this.twoSided = twoSided;
        registerDefaultState(defaultBlockState().setValue(LEFT, false).setValue(RIGHT, false));
    }

    @Override
    protected MapCodec<? extends HorizontalDirectionalBlock> codec() {
        return simpleCodec(p -> new RunBlock(p, x0, y0, z0, x1, y1, z1, twoSided));
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        super.createBlockStateDefinition(builder);
        builder.add(LEFT, RIGHT);
    }

    /** Whether a neighbour of the same kind can be the next of this run at all (a two-high one's halves: the same half). */
    protected boolean carriesOn(BlockState state, BlockState other) {
        return true;
    }

    private boolean joins(BlockState state, BlockGetter level, BlockPos pos, Direction side) {
        BlockState other = level.getBlockState(pos.relative(side));
        if (!other.is(this) || !carriesOn(state, other))
            return false;
        Direction mine = state.getValue(FACING), its = other.getValue(FACING);
        return twoSided ? mine.getAxis() == its.getAxis() : mine == its;
    }

    private BlockState joined(BlockState state, BlockGetter level, BlockPos pos) {
        Direction left = state.getValue(FACING).getClockWise();
        return state.setValue(LEFT, joins(state, level, pos, left)).setValue(RIGHT, joins(state, level, pos, left.getOpposite()));
    }

    @Override
    public BlockState getStateForPlacement(BlockPlaceContext context) {
        return joined(super.getStateForPlacement(context), context.getLevel(), context.getClickedPos());
    }

    @Override
    protected BlockState updateShape(BlockState state, LevelReader level, ScheduledTickAccess ticks, BlockPos pos,
            Direction direction, BlockPos neighbourPos, BlockState neighbour, RandomSource random) {
        return direction.getAxis().isHorizontal() ? joined(state, level, pos) : state;
    }
}
