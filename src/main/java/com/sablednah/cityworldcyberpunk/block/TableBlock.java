package com.sablednah.cityworldcyberpunk.block;

import java.util.Map;
import java.util.function.Function;

import com.mojang.serialization.MapCodec;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.util.RandomSource;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.LevelReader;
import net.minecraft.world.level.ScheduledTickAccess;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.BooleanProperty;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

/**
 * A table that joins the tables beside it into one long (or wide) table: {@code north}, {@code east},
 * {@code south} and {@code west} say where another stands, and a side with none shows the table's edge. It has no
 * facing. Its top is a whole block's top, so what is stood on it stands on it; a leg stands at each of its corners
 * whose two sides are both open, so a long table has legs at its ends and room for knees between.
 */
public class TableBlock extends Block {

    public static final MapCodec<TableBlock> CODEC = simpleCodec(TableBlock::new);
    private static final Map<Direction, BooleanProperty> SIDES = Map.of(Direction.NORTH, BlockStateProperties.NORTH,
            Direction.EAST, BlockStateProperties.EAST, Direction.SOUTH, BlockStateProperties.SOUTH, Direction.WEST,
            BlockStateProperties.WEST);
    private static final VoxelShape TOP = Block.box(0, 14, 0, 16, 16, 16);
    private static final Map<Direction, VoxelShape> LEGS = Map.of( // each at the corner of its side and the next one clockwise
            Direction.NORTH, Block.box(13.25, 0, 0.75, 15.25, 14, 2.75), Direction.EAST, Block.box(13.25, 0, 13.25, 15.25, 14, 15.25),
            Direction.SOUTH, Block.box(0.75, 0, 13.25, 2.75, 14, 15.25), Direction.WEST, Block.box(0.75, 0, 0.75, 2.75, 14, 2.75));

    private final Function<BlockState, VoxelShape> shapes;

    public TableBlock(BlockBehaviour.Properties properties) {
        super(properties);
        BlockState state = stateDefinition.any();
        for (BooleanProperty side : SIDES.values())
            state = state.setValue(side, false);
        registerDefaultState(state);
        shapes = getShapeForEachState(TableBlock::shapeOf);
    }

    private static VoxelShape shapeOf(BlockState state) {
        VoxelShape shape = TOP;
        for (Map.Entry<Direction, VoxelShape> leg : LEGS.entrySet())
            if (!state.getValue(SIDES.get(leg.getKey())) && !state.getValue(SIDES.get(leg.getKey().getClockWise())))
                shape = Shapes.or(shape, leg.getValue());
        return shape;
    }

    @Override
    protected MapCodec<? extends Block> codec() {
        return CODEC;
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(BlockStateProperties.NORTH, BlockStateProperties.EAST, BlockStateProperties.SOUTH, BlockStateProperties.WEST);
    }

    private BlockState joined(BlockState state, BlockGetter level, BlockPos pos) {
        for (Map.Entry<Direction, BooleanProperty> side : SIDES.entrySet())
            state = state.setValue(side.getValue(), level.getBlockState(pos.relative(side.getKey())).getBlock() instanceof TableBlock);
        return state;
    }

    @Override
    public BlockState getStateForPlacement(BlockPlaceContext context) {
        return joined(defaultBlockState(), context.getLevel(), context.getClickedPos());
    }

    @Override
    protected BlockState updateShape(BlockState state, LevelReader level, ScheduledTickAccess ticks, BlockPos pos,
            Direction direction, BlockPos neighbourPos, BlockState neighbour, RandomSource random) {
        return direction.getAxis().isHorizontal() ? state.setValue(SIDES.get(direction), neighbour.getBlock() instanceof TableBlock)
                : state;
    }

    @Override
    protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        return shapes.apply(state);
    }
}
