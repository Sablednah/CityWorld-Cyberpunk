package com.sablednah.cityworldcyberpunk.block;

import java.util.Map;

import com.mojang.serialization.MapCodec;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.util.RandomSource;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.LevelReader;
import net.minecraft.world.level.ScheduledTickAccess;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.HorizontalDirectionalBlock;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.DoubleBlockHalf;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.VoxelShape;

/**
 * A piece that joins the next one of its kind (block/RunBlock) and stands two blocks high: a rail of clothes, its bar
 * at a grown person's head. One box, {@code top} high in all, given facing north; each half joins the same half.
 */
public class TallRunBlock extends RunBlock {

    private final double x0, z0, x1, z1, top;
    private final Map<Direction, VoxelShape> lower, upper;
    private final boolean twoSided;

    public TallRunBlock(BlockBehaviour.Properties properties, double x0, double z0, double x1, double z1, double top, boolean twoSided) {
        super(properties, x0, 0, z0, x1, 16, z1, twoSided);
        this.x0 = x0;
        this.z0 = z0;
        this.x1 = x1;
        this.z1 = z1;
        this.top = top;
        this.twoSided = twoSided;
        this.lower = TwoHigh.shapes(x0, z0, x1, z1, 16);
        this.upper = TwoHigh.shapes(x0, z0, x1, z1, top - 16);
        registerDefaultState(defaultBlockState().setValue(TwoHigh.HALF, DoubleBlockHalf.LOWER));
    }

    @Override
    protected MapCodec<? extends HorizontalDirectionalBlock> codec() {
        return simpleCodec(p -> new TallRunBlock(p, x0, z0, x1, z1, top, twoSided));
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        super.createBlockStateDefinition(builder);
        builder.add(TwoHigh.HALF);
    }

    @Override
    protected boolean carriesOn(BlockState state, BlockState other) {
        return state.getValue(TwoHigh.HALF) == other.getValue(TwoHigh.HALF);
    }

    @Override
    public BlockState getStateForPlacement(BlockPlaceContext context) {
        return TwoHigh.room(context) ? super.getStateForPlacement(context) : null;
    }

    @Override
    public void setPlacedBy(Level level, BlockPos pos, BlockState state, LivingEntity placer, ItemStack stack) {
        TwoHigh.crown(level, pos, state);
    }

    @Override
    protected BlockState updateShape(BlockState state, LevelReader level, ScheduledTickAccess ticks, BlockPos pos,
            Direction direction, BlockPos neighbourPos, BlockState neighbour, RandomSource random) {
        return direction.getAxis().isVertical() ? TwoHigh.beside(state, direction, neighbour)
                : super.updateShape(state, level, ticks, pos, direction, neighbourPos, neighbour, random);
    }

    @Override
    protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        return (TwoHigh.lower(state) ? lower : upper).get(state.getValue(FACING));
    }
}
