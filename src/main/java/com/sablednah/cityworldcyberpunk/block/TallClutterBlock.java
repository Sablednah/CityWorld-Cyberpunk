package com.sablednah.cityworldcyberpunk.block;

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
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.HorizontalDirectionalBlock;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.DoubleBlockHalf;
import net.minecraft.world.level.block.state.properties.EnumProperty;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.VoxelShape;

/**
 * A piece two blocks high (a vending machine): a lower and an upper half, as a door is, with vanilla's
 * {@code half} property, so CityWorld's spawn files stand both halves when they place it. One box per half, given
 * facing north and turned with {@code facing}.
 */
public class TallClutterBlock extends HorizontalDirectionalBlock {

    public static final EnumProperty<DoubleBlockHalf> HALF = BlockStateProperties.DOUBLE_BLOCK_HALF;
    private static final VoxelShape CANOPY = Block.box(0, 9, 0, 16, 11, 16);
    private final double x0, z0, x1, z1;
    /** The upper half is a canopy over the lower (a market stall's roof), not more of the box. */
    private final boolean canopy;

    public TallClutterBlock(BlockBehaviour.Properties properties, double x0, double z0, double x1, double z1) {
        this(properties, x0, z0, x1, z1, false);
    }

    public TallClutterBlock(BlockBehaviour.Properties properties, double x0, double z0, double x1, double z1,
            boolean canopy) {
        super(properties);
        this.canopy = canopy;
        this.x0 = x0;
        this.z0 = z0;
        this.x1 = x1;
        this.z1 = z1;
        registerDefaultState(stateDefinition.any().setValue(FACING, Direction.NORTH).setValue(HALF, DoubleBlockHalf.LOWER));
    }

    @Override
    protected MapCodec<? extends HorizontalDirectionalBlock> codec() {
        return simpleCodec(p -> new TallClutterBlock(p, x0, z0, x1, z1, canopy));
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(FACING, HALF);
    }

    @Override
    public BlockState getStateForPlacement(BlockPlaceContext context) {
        BlockPos pos = context.getClickedPos();
        Level level = context.getLevel();
        if (pos.getY() >= level.getMaxY() || !level.getBlockState(pos.above()).canBeReplaced(context))
            return null;
        return defaultBlockState().setValue(FACING, context.getHorizontalDirection().getOpposite());
    }

    @Override
    public void setPlacedBy(Level level, BlockPos pos, BlockState state, LivingEntity placer, ItemStack stack) {
        level.setBlock(pos.above(), state.setValue(HALF, DoubleBlockHalf.UPPER), Block.UPDATE_ALL);
    }

    @Override
    protected BlockState updateShape(BlockState state, LevelReader level, ScheduledTickAccess ticks, BlockPos pos,
            Direction direction, BlockPos neighbourPos, BlockState neighbour, RandomSource random) {
        boolean lower = state.getValue(HALF) == DoubleBlockHalf.LOWER;
        // the other half gone: this one goes too (it drops nothing; the half that was broken dropped the item)
        if (direction == (lower ? Direction.UP : Direction.DOWN)
                && !(neighbour.is(this) && neighbour.getValue(HALF) != state.getValue(HALF)))
            return Blocks.AIR.defaultBlockState();
        return state;
    }

    @Override
    protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        if (canopy && state.getValue(HALF) == DoubleBlockHalf.UPPER)
            return CANOPY;
        double top = state.getValue(HALF) == DoubleBlockHalf.LOWER ? 16 : 14;
        return switch (state.getValue(FACING)) {
        case EAST -> Block.box(16 - z1, 0, x0, 16 - z0, top, x1);
        case SOUTH -> Block.box(16 - x1, 0, 16 - z1, 16 - x0, top, 16 - z0);
        case WEST -> Block.box(z0, 0, 16 - x1, z1, top, 16 - x0);
        default -> Block.box(x0, 0, z0, x1, top, z1);
        };
    }
}
