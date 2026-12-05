package com.sablednah.cityworldcyberpunk.block;


import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.util.RandomSource;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.LevelReader;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.HorizontalDirectionalBlock;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.ChestType;
import net.minecraft.world.level.block.state.properties.EnumProperty;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.VoxelShape;

/**
 * A dumpster, a block and a half tall, that joins a second one beside it into a double the way a chest does: the
 * same {@code type} property (single, left, right) with vanilla's meaning, so CityWorld's spawn files pair it with
 * {@code "row": 2} as they would chests. LEFT is the half whose partner is clockwise of its facing. Each half is its
 * own bin of three rows under its own lid (a real dumpster has two), which lifts while it is open.
 */
public class DumpsterBlock extends HorizontalDirectionalBlock implements net.minecraft.world.level.block.EntityBlock {

    public static final EnumProperty<ChestType> TYPE = BlockStateProperties.CHEST_TYPE;
    public static final net.minecraft.world.level.block.state.properties.BooleanProperty OPEN = BlockStateProperties.OPEN;

    public DumpsterBlock(BlockBehaviour.Properties properties) {
        super(properties);
        registerDefaultState(stateDefinition.any().setValue(FACING, Direction.NORTH).setValue(TYPE, ChestType.SINGLE)
                .setValue(OPEN, false));
    }


    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(FACING, TYPE, OPEN);
    }

    public static Direction partnerSide(BlockState state) {
        Direction facing = state.getValue(FACING);
        return state.getValue(TYPE) == ChestType.LEFT ? facing.getClockWise() : facing.getCounterClockWise();
    }

    @Override
    public BlockState getStateForPlacement(BlockPlaceContext context) {
        Direction facing = context.getHorizontalDirection().getOpposite();
        BlockState state = defaultBlockState().setValue(FACING, facing);
        if (context.isSecondaryUseActive())
            return state; // sneaking: a single, like a chest
        for (ChestType type : new ChestType[] { ChestType.LEFT, ChestType.RIGHT }) {
            BlockState mine = state.setValue(TYPE, type);
            BlockState there = context.getLevel().getBlockState(context.getClickedPos().relative(partnerSide(mine)));
            if (there.is(this) && there.getValue(TYPE) == ChestType.SINGLE && there.getValue(FACING) == facing)
                return mine;
        }
        return state;
    }

    @Override
    public BlockState updateShape(BlockState state, Direction direction, BlockState neighbour,
            net.minecraft.world.level.LevelAccessor level, BlockPos pos, BlockPos neighbourPos) {
        if (!direction.getAxis().isHorizontal())
            return state;
        if (neighbour.is(this) && neighbour.getValue(FACING) == state.getValue(FACING)) {
            ChestType theirs = neighbour.getValue(TYPE);
            // the neighbour has just joined us: take the other half
            if (state.getValue(TYPE) == ChestType.SINGLE && theirs != ChestType.SINGLE
                    && partnerSide(neighbour) == direction.getOpposite())
                return state.setValue(TYPE, theirs.getOpposite());
        } else if (state.getValue(TYPE) != ChestType.SINGLE && partnerSide(state) == direction) {
            return state.setValue(TYPE, ChestType.SINGLE); // our partner has gone
        }
        return state;
    }

    /** The box for a north-facing one, from x0 to x1, turned to {@code facing}. */
    private static VoxelShape box(Direction facing, double x0, double x1) {
        double z0 = 2, z1 = 15, h = 22;
        return switch (facing) {
        case EAST -> Block.box(16 - z1, 0, x0, 16 - z0, h, x1);
        case SOUTH -> Block.box(16 - x1, 0, 16 - z1, 16 - x0, h, 16 - z0);
        case WEST -> Block.box(z0, 0, 16 - x1, z1, h, 16 - x0);
        default -> Block.box(x0, 0, z0, x1, h, z1);
        };
    }

    @Override
    public VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        // facing north, clockwise is east (+x): a left half runs out to x 16, a right half in from x 0
        return switch (state.getValue(TYPE)) {
        case LEFT -> box(state.getValue(FACING), 1, 16);
        case RIGHT -> box(state.getValue(FACING), 0, 15);
        default -> box(state.getValue(FACING), 1, 15);
        };
    }

    @Override
    public net.minecraft.world.level.block.entity.BlockEntity newBlockEntity(BlockPos pos, BlockState state) {
        return new BinBlockEntity(pos, state);
    }

    protected net.minecraft.world.InteractionResult useWithoutItem(BlockState state, net.minecraft.world.level.Level level,
            BlockPos pos, net.minecraft.world.entity.player.Player player, net.minecraft.world.phys.BlockHitResult hit) {
        return BinBlock.open(level, pos, player);
    }

    // 1.21.1: as BinBlock's
    @Override
    public void onRemove(BlockState state, net.minecraft.world.level.Level level, BlockPos pos, BlockState newState,
            boolean moved) {
        BinBlock.dropContents(state, newState, level, pos);
        super.onRemove(state, level, pos, newState, moved);
    }

    @Override
    public void tick(BlockState state, net.minecraft.server.level.ServerLevel level, BlockPos pos, RandomSource random) {
        if (level.getBlockEntity(pos) instanceof BinBlockEntity bin)
            bin.recheckOpen();
    }

    @Override
    public boolean hasAnalogOutputSignal(BlockState state) {
        return true;
    }

    @Override
    public int getAnalogOutputSignal(BlockState state, net.minecraft.world.level.Level level, BlockPos pos) {
        return net.minecraft.world.inventory.AbstractContainerMenu.getRedstoneSignalFromBlockEntity(level.getBlockEntity(pos));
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
