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
 * A shop's checkout: a counter with its till, joined to the next along its front into a longer one.
 * {@code facing} is the side the customer stands at; whoever works the till stands behind. {@code left} and
 * {@code right} (block/RunBlock's: the customer's own left and right) say where it goes on, and what stands on it
 * follows from that: alone, a till with a stretch of belt; of two or more, the belt and the till on the customer's
 * left end and packed bags on the rest. Its till and its lamp are drawn into the cell above, which wants to be free.
 */
public class CheckoutBlock extends ClutterBlock {

    public static final BooleanProperty LEFT = RunBlock.LEFT;
    public static final BooleanProperty RIGHT = RunBlock.RIGHT;

    private final double x0, y0, z0, x1, y1, z1;

    public CheckoutBlock(BlockBehaviour.Properties properties, double x0, double y0, double z0, double x1, double y1, double z1) {
        super(properties, x0, y0, z0, x1, y1, z1);
        this.x0 = x0;
        this.y0 = y0;
        this.z0 = z0;
        this.x1 = x1;
        this.y1 = y1;
        this.z1 = z1;
        registerDefaultState(defaultBlockState().setValue(LEFT, false).setValue(RIGHT, false));
    }

    @Override
    protected MapCodec<? extends HorizontalDirectionalBlock> codec() {
        return simpleCodec(p -> new CheckoutBlock(p, x0, y0, z0, x1, y1, z1));
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        super.createBlockStateDefinition(builder);
        builder.add(LEFT, RIGHT);
    }

    private boolean goesOn(BlockGetter level, BlockPos pos, Direction side, Direction front) {
        BlockState other = level.getBlockState(pos.relative(side));
        return other.is(this) && other.getValue(FACING) == front;
    }

    private BlockState joined(BlockState state, BlockGetter level, BlockPos pos) {
        Direction front = state.getValue(FACING), left = front.getClockWise();
        return state.setValue(LEFT, goesOn(level, pos, left, front)).setValue(RIGHT, goesOn(level, pos, left.getOpposite(), front));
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
