package com.sablednah.cityworldcyberpunk.block;


import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.HorizontalDirectionalBlock;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.IntegerProperty;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.LevelReader;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.BooleanProperty;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.VoxelShape;

/**
 * A neon sign: a thin lit plate against a wall. One block per colour ({@code pink_neon_sign} ...), eight designs
 * each as a block state, so worldgen names the one it wants in a spawn file —
 * {@code cityworld_cyberpunk:pink_neon_sign[design=3]} — and a player right-clicks a placed sign to step through
 * them. {@code facing} is the way the sign faces, away from its wall; CityWorld's {@code facade} placement sets it.
 *
 * <p>Signs of one colour beside or above each other, facing the same way, join into one board (owner: "connect to
 * others next to them to form 1x1 1x2 2x1 2x2 and bigger"): {@code up}, {@code down}, {@code left} and {@code right}
 * say which edges have a neighbour, and the lit frame is drawn only round the board's outside. Left and right are
 * the viewer's, looking at the front: left is clockwise of {@code facing}. CityWorld's spawn files make boards with
 * {@code "row"} and {@code "stack"}; its neighbour pass sets these the way a player's placing does.</p>
 *
 * <p>The designs are strokes, not words: signage in this genre is there for density and light, and is not meant
 * to be read. Nothing here animates (the flicker rule in PLAN.md applies when something does).</p>
 */
public class NeonSignBlock extends HorizontalDirectionalBlock {


    public static final int DESIGNS = com.sablednah.cityworldcyberpunk.CyberBlocks.SIGN_DESIGNS;
    public static final IntegerProperty DESIGN = IntegerProperty.create("design", 0, DESIGNS - 1);
    public static final BooleanProperty UP = BlockStateProperties.UP, DOWN = BlockStateProperties.DOWN,
            LEFT = BooleanProperty.create("left"), RIGHT = BooleanProperty.create("right");
    /** A sign whose tube is going: it stutters two or three times and holds (an animated texture; not the red one). */
    public static final BooleanProperty FAILING = BooleanProperty.create("failing");

    private static final VoxelShape NORTH = Block.box(0, 0, 14, 16, 16, 16), SOUTH = Block.box(0, 0, 0, 16, 16, 2),
            WEST = Block.box(14, 0, 0, 16, 16, 16), EAST = Block.box(0, 0, 0, 2, 16, 16);

    public NeonSignBlock(BlockBehaviour.Properties properties) {
        super(properties);
        registerDefaultState(stateDefinition.any().setValue(FACING, Direction.NORTH).setValue(DESIGN, 0)
                .setValue(UP, false).setValue(DOWN, false).setValue(LEFT, false).setValue(RIGHT, false).setValue(FAILING, false));
    }


    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(FACING, DESIGN, UP, DOWN, LEFT, RIGHT, FAILING);
    }

    @Override
    public BlockState getStateForPlacement(BlockPlaceContext context) {
        // against the wall the player clicked: the sign faces back out of it; on a floor or ceiling, toward them
        Direction face = context.getClickedFace();
        Direction facing = face.getAxis().isHorizontal() ? face : context.getHorizontalDirection().getOpposite();
        // a different design each time, so a street of hand-placed signs is not eight of one
        int design = Math.floorMod(context.getClickedPos().hashCode(), DESIGNS);
        return joined(defaultBlockState().setValue(FACING, facing).setValue(DESIGN, design), context.getLevel(),
                context.getClickedPos());
    }

    /** Whether the block at {@code pos} is part of this board: the same sign, facing the same way. */
    private boolean joins(BlockState state, BlockGetter level, BlockPos pos) {
        BlockState there = level.getBlockState(pos);
        return there.is(this) && there.getValue(FACING) == state.getValue(FACING);
    }

    private BlockState joined(BlockState state, BlockGetter level, BlockPos pos) {
        Direction facing = state.getValue(FACING);
        return state.setValue(UP, joins(state, level, pos.above())).setValue(DOWN, joins(state, level, pos.below()))
                .setValue(LEFT, joins(state, level, pos.relative(facing.getClockWise())))
                .setValue(RIGHT, joins(state, level, pos.relative(facing.getCounterClockWise())));
    }

    @Override
    public BlockState updateShape(BlockState state, Direction direction, BlockState neighbour,
            net.minecraft.world.level.LevelAccessor level, BlockPos pos, BlockPos neighbourPos) {
        return joined(state, level, pos);
    }

    /** An empty hand steps a placed sign to its next design. */
    protected InteractionResult useWithoutItem(BlockState state, Level level, BlockPos pos, Player player,
            BlockHitResult hit) {
        if (!level.isClientSide())
            level.setBlock(pos, state.cycle(DESIGN), Block.UPDATE_ALL);
        return InteractionResult.sidedSuccess(level.isClientSide());
    }

    @Override
    public VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        return switch (state.getValue(FACING)) {
            case SOUTH -> SOUTH;
            case WEST -> WEST;
            case EAST -> EAST;
            default -> NORTH;
        };
    }

    // 1.20.1: one use() for a block, with or without an item (compat/ItemInteractionResult)
    @Override
    public net.minecraft.world.InteractionResult use(net.minecraft.world.level.block.state.BlockState state,
            net.minecraft.world.level.Level level, net.minecraft.core.BlockPos pos, net.minecraft.world.entity.player.Player player,
            net.minecraft.world.InteractionHand hand, net.minecraft.world.phys.BlockHitResult hit) {
        return hand == net.minecraft.world.InteractionHand.MAIN_HAND ? useWithoutItem(state, level, pos, player, hit)
                : net.minecraft.world.InteractionResult.PASS;
    }
}
