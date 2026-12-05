package com.sablednah.cityworldcyberpunk.block;

import com.sablednah.cityworldcyberpunk.entity.SeatEntity;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.util.RandomSource;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.LevelReader;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.HorizontalDirectionalBlock;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.EnumProperty;
import net.minecraft.world.level.block.state.properties.StairsShape;
import net.minecraft.world.phys.BlockHitResult;

/**
 * A sofa: sat on by using it, and it turns a corner (owner, 2026-11-27: "Can sofas connect in L shapes as well").
 * {@code facing} is the way its front faces, as for any clutter; {@code shape} is a stair's: an inner corner (the
 * elbow of an L, a back along two sides) where the sofa in FRONT of it faces across it, an outer corner (the back
 * no more than a post) where the sofa BEHIND it does. Left and right are the sitter's.
 */
public class SofaBlock extends ClutterBlock {

    public static final EnumProperty<StairsShape> SHAPE = BlockStateProperties.STAIRS_SHAPE;

    private final double x0, y0, z0, x1, y1, z1, seat;

    public SofaBlock(BlockBehaviour.Properties properties, double x0, double y0, double z0, double x1, double y1, double z1,
            double seat) {
        super(properties, x0, y0, z0, x1, y1, z1);
        this.x0 = x0;
        this.y0 = y0;
        this.z0 = z0;
        this.x1 = x1;
        this.y1 = y1;
        this.z1 = z1;
        this.seat = seat;
        registerDefaultState(defaultBlockState().setValue(SHAPE, StairsShape.STRAIGHT));
    }


    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        super.createBlockStateDefinition(builder);
        builder.add(SHAPE);
    }

    @Override
    public BlockState getStateForPlacement(BlockPlaceContext context) {
        BlockState state = super.getStateForPlacement(context);
        return state.setValue(SHAPE, shapeOf(state, context.getLevel(), context.getClickedPos()));
    }

    @Override
    public BlockState updateShape(BlockState state, Direction direction, BlockState neighbour,
            net.minecraft.world.level.LevelAccessor level, BlockPos pos, BlockPos neighbourPos) {
        return direction.getAxis().isHorizontal() ? state.setValue(SHAPE, shapeOf(state, level, pos))
                : super.updateShape(state, direction, neighbour, level, pos, neighbourPos);
    }

    /** The sitter's left is the front turned clockwise seen from above (facing north, the sitter's left is east). */
    private static StairsShape shapeOf(BlockState state, BlockGetter level, BlockPos pos) {
        Direction front = state.getValue(FACING);
        BlockState ahead = level.getBlockState(pos.relative(front));
        if (ahead.getBlock() instanceof SofaBlock && ahead.getValue(FACING).getAxis() != front.getAxis())
            // the next sofa's back runs on from this one's side: a back on the side its own back is on
            return ahead.getValue(FACING).getOpposite() == front.getClockWise() ? StairsShape.INNER_LEFT : StairsShape.INNER_RIGHT;
        BlockState behind = level.getBlockState(pos.relative(front.getOpposite()));
        if (behind.getBlock() instanceof SofaBlock && behind.getValue(FACING).getAxis() != front.getAxis())
            return behind.getValue(FACING) == front.getClockWise() ? StairsShape.OUTER_LEFT : StairsShape.OUTER_RIGHT;
        return StairsShape.STRAIGHT;
    }

    protected InteractionResult useWithoutItem(BlockState state, Level level, BlockPos pos, Player player, BlockHitResult hit) {
        return SeatEntity.sit(level, pos, player, seat / 16.0, state.getValue(FACING));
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
