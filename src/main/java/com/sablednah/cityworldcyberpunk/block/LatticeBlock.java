package com.sablednah.cityworldcyberpunk.block;

import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

import com.mojang.serialization.MapCodec;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.util.RandomSource;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.LevelReader;
import net.minecraft.world.level.ScheduledTickAccess;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.RotatedPillarBlock;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.BooleanProperty;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

/**
 * A light lattice: a slim braced member half a block square, along any axis as a log lies. The frame a billboard
 * hangs on (owner, 2026-11-26: "trusswork should go up behind the billboard ... a lighter trusswork"). Where another
 * member runs into its side it grows a stub to meet it, so an upright and a rail make a T and two rails through an
 * upright a cross ({@code north} ... {@code down}); members side by side that run the same way stay apart.
 */
public class LatticeBlock extends RotatedPillarBlock {

    public static final MapCodec<LatticeBlock> CODEC = simpleCodec(LatticeBlock::new);
    private static final Map<Direction, BooleanProperty> STUBS = Map.of(Direction.NORTH, BlockStateProperties.NORTH,
            Direction.EAST, BlockStateProperties.EAST, Direction.SOUTH, BlockStateProperties.SOUTH, Direction.WEST,
            BlockStateProperties.WEST, Direction.UP, BlockStateProperties.UP, Direction.DOWN, BlockStateProperties.DOWN);
    private static final Map<BlockState, VoxelShape> SHAPES = new ConcurrentHashMap<>();

    public LatticeBlock(BlockBehaviour.Properties properties) {
        super(properties);
        BlockState state = defaultBlockState();
        for (BooleanProperty stub : STUBS.values())
            state = state.setValue(stub, false);
        registerDefaultState(state);
    }

    @Override
    public MapCodec<? extends RotatedPillarBlock> codec() {
        return CODEC;
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        super.createBlockStateDefinition(builder);
        builder.add(BlockStateProperties.NORTH, BlockStateProperties.EAST, BlockStateProperties.SOUTH,
                BlockStateProperties.WEST, BlockStateProperties.UP, BlockStateProperties.DOWN);
    }

    /** A stub that way: this member does not run that way itself, and the one beside it runs into it. */
    private static boolean meets(BlockState state, Direction toward, BlockState neighbour) {
        return state.getValue(AXIS) != toward.getAxis() && neighbour.getBlock() instanceof LatticeBlock
                && neighbour.getValue(AXIS) == toward.getAxis();
    }

    @Override
    public BlockState getStateForPlacement(BlockPlaceContext context) {
        BlockState state = super.getStateForPlacement(context);
        if (state == null)
            return null;
        for (Direction d : Direction.values())
            state = state.setValue(STUBS.get(d), meets(state, d, context.getLevel().getBlockState(context.getClickedPos().relative(d))));
        return state;
    }

    @Override
    protected BlockState updateShape(BlockState state, LevelReader level, ScheduledTickAccess ticks, BlockPos pos,
            Direction direction, BlockPos neighbourPos, BlockState neighbour, RandomSource random) {
        return state.setValue(STUBS.get(direction), meets(state, direction, neighbour));
    }

    @Override
    protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        return SHAPES.computeIfAbsent(state, s -> {
            VoxelShape shape = switch (s.getValue(AXIS)) {
            case X -> Block.box(0, 4, 4, 16, 12, 12);
            case Z -> Block.box(4, 4, 0, 12, 12, 16);
            default -> Block.box(4, 0, 4, 12, 16, 12);
            };
            for (Direction d : Direction.values())
                if (s.getValue(STUBS.get(d)))
                    shape = Shapes.or(shape, Block.box(d == Direction.WEST ? 0 : d == Direction.EAST ? 12 : 4,
                            d == Direction.DOWN ? 0 : d == Direction.UP ? 12 : 4, d == Direction.NORTH ? 0 : d == Direction.SOUTH ? 12 : 4,
                            d == Direction.WEST ? 4 : d == Direction.EAST ? 16 : 12, d == Direction.DOWN ? 4 : d == Direction.UP ? 16 : 12,
                            d == Direction.NORTH ? 4 : d == Direction.SOUTH ? 16 : 12));
            return shape;
        });
    }
}
