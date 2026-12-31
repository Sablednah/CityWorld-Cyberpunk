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
 * A conveyor of a production line: a belt on a steel frame, running the way {@code facing} says; what is set on it stands
 * on the belt. It moves nothing, and its belt lies still: so do the goods on it. {@code ahead} and {@code behind} say
 * whether the same belt goes on that way; where it does not, it ends round its roller.
 */
public class ConveyorBlock extends ShelfTopBlock {

    public static final BooleanProperty AHEAD = BooleanProperty.create("ahead");
    public static final BooleanProperty BEHIND = BooleanProperty.create("behind");

    public ConveyorBlock(BlockBehaviour.Properties properties) {
        super(properties, 1, 0, 0, 15, 16, 16);
        registerDefaultState(defaultBlockState().setValue(AHEAD, false).setValue(BEHIND, false));
    }

    @Override
    protected MapCodec<? extends HorizontalDirectionalBlock> codec() {
        return simpleCodec(ConveyorBlock::new);
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        super.createBlockStateDefinition(builder);
        builder.add(AHEAD, BEHIND);
    }

    private boolean goesOn(BlockGetter level, BlockPos pos, Direction side, Direction way) {
        BlockState other = level.getBlockState(pos.relative(side));
        return other.is(this) && other.getValue(FACING) == way;
    }

    private BlockState joined(BlockState state, BlockGetter level, BlockPos pos) {
        Direction way = state.getValue(FACING);
        return state.setValue(AHEAD, goesOn(level, pos, way, way)).setValue(BEHIND, goesOn(level, pos, way.getOpposite(), way));
    }

    @Override
    public BlockState getStateForPlacement(BlockPlaceContext context) {
        // (it runs away from whoever lays it)
        return joined(defaultBlockState().setValue(FACING, context.getHorizontalDirection()), context.getLevel(), context.getClickedPos());
    }

    @Override
    protected BlockState updateShape(BlockState state, LevelReader level, ScheduledTickAccess ticks, BlockPos pos,
            Direction direction, BlockPos neighbourPos, BlockState neighbour, RandomSource random) {
        return direction.getAxis().isHorizontal() ? joined(state, level, pos) : state;
    }
}
