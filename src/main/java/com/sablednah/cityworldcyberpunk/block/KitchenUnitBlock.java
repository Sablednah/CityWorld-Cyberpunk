package com.sablednah.cityworldcyberpunk.block;

import com.mojang.serialization.MapCodec;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.RandomSource;
import net.minecraft.world.Containers;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.inventory.AbstractContainerMenu;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.LevelReader;
import net.minecraft.world.level.ScheduledTickAccess;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.EntityBlock;
import net.minecraft.world.level.block.HorizontalDirectionalBlock;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.EnumProperty;
import net.minecraft.world.level.block.state.properties.StairsShape;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

/**
 * A kitchen's lower unit, and what stands in a run with it under the same worktop: a sink unit, a washer, a
 * dryer. A whole block to stand things on, a cupboard of nine slots behind its door, and it turns a corner as a
 * sofa does (block/SofaBlock, whose rule this is): {@code facing} is the way its doors face, {@code shape} a
 * stair's, an inner corner where the piece of the run in FRONT of it faces across it (the elbow of an L along two
 * walls), an outer corner where the one BEHIND it does (round the end of an island). Only the plain unit has
 * corner models; the others keep the state so that every piece of a run is one class and is asked again together.
 */
public class KitchenUnitBlock extends HorizontalDirectionalBlock implements EntityBlock, KitchenRun, CupboardBlockEntity.Holder {

    public static final EnumProperty<StairsShape> SHAPE = BlockStateProperties.STAIRS_SHAPE;
    private final int door;

    /** {@code door}: what it sounds like opened: 0 a wooden door, 1 a machine's. */
    public KitchenUnitBlock(BlockBehaviour.Properties properties, int door) {
        super(properties);
        this.door = door;
        registerDefaultState(stateDefinition.any().setValue(FACING, Direction.NORTH).setValue(SHAPE, StairsShape.STRAIGHT));
    }

    @Override
    protected MapCodec<? extends HorizontalDirectionalBlock> codec() {
        return simpleCodec(p -> new KitchenUnitBlock(p, door));
    }

    @Override
    public int rows() {
        return 1;
    }

    @Override
    public int door() {
        return door;
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(FACING, SHAPE);
    }

    @Override
    public BlockState getStateForPlacement(BlockPlaceContext context) {
        BlockState state = defaultBlockState().setValue(FACING, context.getHorizontalDirection().getOpposite());
        return state.setValue(SHAPE, shapeOf(state, context.getLevel(), context.getClickedPos()));
    }

    @Override
    protected BlockState updateShape(BlockState state, LevelReader level, ScheduledTickAccess ticks, BlockPos pos,
            Direction direction, BlockPos neighbourPos, BlockState neighbour, RandomSource random) {
        return direction.getAxis().isHorizontal() ? state.setValue(SHAPE, shapeOf(state, level, pos)) : state;
    }

    private static boolean across(BlockState other, Direction front) {
        return other.getBlock() instanceof KitchenRun && other.hasProperty(FACING)
                && other.getValue(FACING).getAxis() != front.getAxis();
    }

    /** As block/SofaBlock.shapeOf: left is the front turned clockwise seen from above. */
    static StairsShape shapeOf(BlockState state, BlockGetter level, BlockPos pos) {
        Direction front = state.getValue(FACING);
        BlockState ahead = level.getBlockState(pos.relative(front));
        if (across(ahead, front))
            return ahead.getValue(FACING).getOpposite() == front.getClockWise() ? StairsShape.INNER_LEFT : StairsShape.INNER_RIGHT;
        BlockState behind = level.getBlockState(pos.relative(front.getOpposite()));
        if (across(behind, front))
            return behind.getValue(FACING) == front.getClockWise() ? StairsShape.OUTER_LEFT : StairsShape.OUTER_RIGHT;
        return StairsShape.STRAIGHT;
    }

    @Override
    protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        return Shapes.block();
    }

    @Override
    public BlockEntity newBlockEntity(BlockPos pos, BlockState state) {
        return new CupboardBlockEntity(pos, state);
    }

    @Override
    protected InteractionResult useWithoutItem(BlockState state, Level level, BlockPos pos, Player player, BlockHitResult hit) {
        return CupboardBlockEntity.open(level, pos, player);
    }

    @Override
    protected void affectNeighborsAfterRemoval(BlockState state, ServerLevel level, BlockPos pos, boolean moved) {
        Containers.updateNeighboursAfterDestroy(state, level, pos);
    }

    @Override
    protected void tick(BlockState state, ServerLevel level, BlockPos pos, RandomSource random) {
        if (level.getBlockEntity(pos) instanceof CupboardBlockEntity cupboard)
            cupboard.recheckOpen();
    }

    @Override
    protected boolean hasAnalogOutputSignal(BlockState state) {
        return true;
    }

    @Override
    protected int getAnalogOutputSignal(BlockState state, Level level, BlockPos pos, Direction direction) {
        return AbstractContainerMenu.getRedstoneSignalFromBlockEntity(level.getBlockEntity(pos));
    }
}
