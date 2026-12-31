package com.sablednah.cityworldcyberpunk.block;

import java.util.HashMap;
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
import net.minecraft.world.level.block.Mirror;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.EnumProperty;
import net.minecraft.world.level.block.state.properties.StairsShape;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

/**
 * A kerb: a stone lip half a block high along the side its {@code facing} names (the pavement's side), and it turns
 * a corner (owner, 2026-12-27: "need inner corner and outer corner kerbs"). {@code shape} is a stair's, with a
 * stair's meaning where {@code facing} is the stair's high side: an inner corner has a second lip along the side
 * counter-clockwise ({@code inner_left}) or clockwise ({@code inner_right}) of the facing; an outer corner is only
 * a post in the corner between the facing and that side. CityWorld sets the shape itself where it lays a road; for
 * a player it is worked out among kerbs as the game works out a stair's among stairs.
 *
 * <p>A cell's bars stand along the edge of their block and turn its corners by the same rule (block/CellBarsBlock,
 * which is this with another depth and height): each joins its own kind only.</p>
 */
public class KerbBlock extends HorizontalDirectionalBlock {

    public static final MapCodec<KerbBlock> CODEC = simpleCodec(KerbBlock::new);
    public static final EnumProperty<StairsShape> SHAPE = BlockStateProperties.STAIRS_SHAPE;
    /** How deep the lip is and how high, in sixteenths. */
    private static final double DEEP = 5, HIGH = 8;

    private final Map<BlockState, VoxelShape> shapes = new HashMap<>();

    public KerbBlock(BlockBehaviour.Properties properties) {
        this(properties, DEEP, HIGH);
    }

    /** Anything that stands along the edge its {@code facing} names, so deep and so high in sixteenths. */
    protected KerbBlock(BlockBehaviour.Properties properties, double deep, double high) {
        super(properties);
        registerDefaultState(stateDefinition.any().setValue(FACING, Direction.NORTH).setValue(SHAPE, StairsShape.STRAIGHT));
        for (BlockState state : stateDefinition.getPossibleStates()) {
            Direction f = state.getValue(FACING);
            VoxelShape lip = Turned.box(f, 0, 0, 0, 16, high, deep);
            shapes.put(state, switch (state.getValue(SHAPE)) {
                case STRAIGHT -> lip;
                case INNER_LEFT -> Shapes.or(lip, Turned.box(f, 0, 0, deep, deep, high, 16));
                case INNER_RIGHT -> Shapes.or(lip, Turned.box(f, 16 - deep, 0, deep, 16, high, 16));
                case OUTER_LEFT -> Turned.box(f, 0, 0, 0, deep, high, deep);
                case OUTER_RIGHT -> Turned.box(f, 16 - deep, 0, 0, 16, high, deep);
            });
        }
    }

    @Override
    protected MapCodec<? extends HorizontalDirectionalBlock> codec() {
        return CODEC;
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(FACING, SHAPE);
    }

    @Override
    public BlockState getStateForPlacement(BlockPlaceContext context) {
        // (the lip on the side toward whoever places it, or on the side of the block it is placed against: as the
        // kerb always was)
        Direction face = context.getClickedFace();
        BlockState state = defaultBlockState().setValue(FACING,
                face.getAxis().isHorizontal() ? face : context.getHorizontalDirection().getOpposite());
        return state.setValue(SHAPE, shapeOf(state, context.getLevel(), context.getClickedPos()));
    }

    /**
     * A kerb beside this one came or changed: work the shape out again. Anything else beside it changes nothing,
     * unless it took the place of the kerb a corner turned toward: a corner CityWorld laid keeps its shape when a
     * player builds beside it.
     */
    @Override
    protected BlockState updateShape(BlockState state, LevelReader level, ScheduledTickAccess ticks, BlockPos pos,
            Direction direction, BlockPos neighbourPos, BlockState neighbour, RandomSource random) {
        if (!direction.getAxis().isHorizontal())
            return super.updateShape(state, level, ticks, pos, direction, neighbourPos, neighbour, random);
        Direction facing = state.getValue(FACING);
        StairsShape shape = state.getValue(SHAPE);
        boolean outer = shape == StairsShape.OUTER_LEFT || shape == StairsShape.OUTER_RIGHT;
        boolean partner = shape != StairsShape.STRAIGHT && direction == (outer ? facing : facing.getOpposite());
        if (joins(neighbour) || partner)
            return state.setValue(SHAPE, shapeOf(state, level, pos));
        return state;
    }

    /** Is this one of its own kind, with which it turns corners? */
    private boolean joins(BlockState other) {
        return other.getBlock().getClass() == getClass();
    }

    /** The game's own rule for a stair (StairBlock.getStairsShape), among kerbs. */
    protected StairsShape shapeOf(BlockState state, BlockGetter level, BlockPos pos) {
        Direction facing = state.getValue(FACING);
        BlockState ahead = level.getBlockState(pos.relative(facing));
        if (joins(ahead)) {
            Direction its = ahead.getValue(FACING);
            if (its.getAxis() != facing.getAxis() && canTurn(state, level, pos, its.getOpposite()))
                return its == facing.getCounterClockWise() ? StairsShape.OUTER_LEFT : StairsShape.OUTER_RIGHT;
        }
        BlockState behind = level.getBlockState(pos.relative(facing.getOpposite()));
        if (joins(behind)) {
            Direction its = behind.getValue(FACING);
            if (its.getAxis() != facing.getAxis() && canTurn(state, level, pos, its))
                return its == facing.getCounterClockWise() ? StairsShape.INNER_LEFT : StairsShape.INNER_RIGHT;
        }
        return StairsShape.STRAIGHT;
    }

    private boolean canTurn(BlockState state, BlockGetter level, BlockPos pos, Direction side) {
        BlockState there = level.getBlockState(pos.relative(side));
        return !joins(there) || there.getValue(FACING) != state.getValue(FACING);
    }

    /** Mirrored, the lip is on the mirrored side and a corner's left is its right. */
    @Override
    protected BlockState mirror(BlockState state, Mirror mirror) {
        if (mirror == Mirror.NONE)
            return state;
        StairsShape swapped = switch (state.getValue(SHAPE)) {
            case INNER_LEFT -> StairsShape.INNER_RIGHT;
            case INNER_RIGHT -> StairsShape.INNER_LEFT;
            case OUTER_LEFT -> StairsShape.OUTER_RIGHT;
            case OUTER_RIGHT -> StairsShape.OUTER_LEFT;
            default -> StairsShape.STRAIGHT;
        };
        return state.setValue(FACING, mirror.mirror(state.getValue(FACING))).setValue(SHAPE, swapped);
    }

    @Override
    protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        return shapes.get(state);
    }
}
