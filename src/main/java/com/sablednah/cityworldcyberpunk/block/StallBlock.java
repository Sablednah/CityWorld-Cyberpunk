package com.sablednah.cityworldcyberpunk.block;

import java.util.EnumMap;
import java.util.Locale;
import java.util.Map;
import java.util.function.Supplier;

import com.mojang.serialization.MapCodec;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.util.RandomSource;
import net.minecraft.util.StringRepresentable;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.Item;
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
import net.minecraft.world.level.block.state.properties.BooleanProperty;
import net.minecraft.world.level.block.state.properties.DoubleBlockHalf;
import net.minecraft.world.level.block.state.properties.EnumProperty;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.VoxelShape;

/**
 * A market stall: a counter (the lower half) under a canopy (the upper half, drawn a block above its own cell so a
 * customer walks under it). The canopy joins the canopies beside it, as a fence joins a fence: {@code north},
 * {@code east}, {@code south} and {@code west} say which sides meet another stall, and only an open side gets the
 * canopy's overhang, so stalls in a row are one roof with nothing overlapping, and stalls round a corner make an L
 * (owner, 2026-11-25). One block in four colours ({@code color}), so stalls of any colours join, and CityWorld's
 * spawn files join a row of them as it is laid.
 */
public class StallBlock extends HorizontalDirectionalBlock {

    public enum Colour implements StringRepresentable {
        RED, BLUE, GREEN, YELLOW;

        @Override
        public String getSerializedName() {
            return name().toLowerCase(Locale.ROOT);
        }
    }

    /** The stall behind this one, where it stands across this one's end: which way it faces, as this one sees it. */
    public enum Corner implements StringRepresentable {
        NONE, LEFT, RIGHT;

        @Override
        public String getSerializedName() {
            return name().toLowerCase(Locale.ROOT);
        }
    }

    public static final MapCodec<StallBlock> CODEC = simpleCodec(StallBlock::new);
    /**
     * A stall behind this one that faces sideways (an L's other arm): this one's counter runs back to meet it, and
     * stops flush with its face where nothing joins on that side. Left is the west side of a stall facing north.
     */
    public static final EnumProperty<Corner> CORNER = EnumProperty.create("corner", Corner.class);
    /** The same for a stall standing in front of this one, facing sideways: the counter runs forward to meet it. */
    public static final EnumProperty<Corner> FRONT = EnumProperty.create("front", Corner.class);
    public static final EnumProperty<DoubleBlockHalf> HALF = BlockStateProperties.DOUBLE_BLOCK_HALF;
    public static final EnumProperty<Colour> COLOUR = EnumProperty.create("color", Colour.class);
    public static final BooleanProperty NORTH = BlockStateProperties.NORTH, EAST = BlockStateProperties.EAST,
            SOUTH = BlockStateProperties.SOUTH, WEST = BlockStateProperties.WEST;
    /** Each colour's item, for the pick-block key: set as the items are registered. */
    public static final Map<Colour, Supplier<? extends Item>> ITEMS = new EnumMap<>(Colour.class);

    private static final VoxelShape CANOPY = Block.box(0, 9, 0, 16, 11.5, 16);
    private static final Map<Direction, VoxelShape> COUNTER = new EnumMap<>(Direction.class);
    static {
        COUNTER.put(Direction.NORTH, Block.box(0, 0, 4, 16, 11, 13.5));
        COUNTER.put(Direction.EAST, Block.box(2.5, 0, 0, 12, 11, 16));
        COUNTER.put(Direction.SOUTH, Block.box(0, 0, 2.5, 16, 11, 12));
        COUNTER.put(Direction.WEST, Block.box(4, 0, 0, 13.5, 11, 16));
    }

    public StallBlock(BlockBehaviour.Properties properties) {
        super(properties);
        registerDefaultState(stateDefinition.any().setValue(FACING, Direction.NORTH).setValue(HALF, DoubleBlockHalf.LOWER)
                .setValue(COLOUR, Colour.RED).setValue(NORTH, false).setValue(EAST, false).setValue(SOUTH, false)
                .setValue(WEST, false).setValue(CORNER, Corner.NONE).setValue(FRONT, Corner.NONE));
    }

    @Override
    protected MapCodec<? extends HorizontalDirectionalBlock> codec() {
        return CODEC;
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(FACING, HALF, COLOUR, NORTH, EAST, SOUTH, WEST, CORNER, FRONT);
    }

    public static BooleanProperty side(Direction direction) {
        return switch (direction) {
        case EAST -> EAST;
        case SOUTH -> SOUTH;
        case WEST -> WEST;
        default -> NORTH;
        };
    }

    /** A stall's half joins the same half of the stall beside it. */
    private static boolean joins(BlockState state, BlockState neighbour) {
        return neighbour.getBlock() instanceof StallBlock && neighbour.getValue(HALF) == state.getValue(HALF);
    }

    private static BlockState joined(BlockState state, BlockGetter level, BlockPos pos) {
        for (Direction d : Direction.Plane.HORIZONTAL)
            state = state.setValue(side(d), joins(state, level.getBlockState(pos.relative(d))));
        Direction facing = state.getValue(FACING);
        return state.setValue(CORNER, sideways(state, level.getBlockState(pos.relative(facing.getOpposite()))))
                .setValue(FRONT, sideways(state, level.getBlockState(pos.relative(facing))));
    }

    /** A stall beside this one (behind or in front) that faces to this one's left or right, or none. */
    private static Corner sideways(BlockState state, BlockState other) {
        if (!joins(state, other))
            return Corner.NONE;
        Direction facing = state.getValue(FACING);
        return other.getValue(FACING) == facing.getCounterClockWise() ? Corner.LEFT
                : other.getValue(FACING) == facing.getClockWise() ? Corner.RIGHT : Corner.NONE;
    }

    @Override
    public BlockState getStateForPlacement(BlockPlaceContext context) {
        BlockPos pos = context.getClickedPos();
        Level level = context.getLevel();
        if (pos.getY() >= level.getMaxY() || !level.getBlockState(pos.above()).canBeReplaced(context))
            return null;
        return joined(defaultBlockState().setValue(FACING, context.getHorizontalDirection().getOpposite()), level, pos);
    }

    @Override
    public void setPlacedBy(Level level, BlockPos pos, BlockState state, LivingEntity placer, ItemStack stack) {
        level.setBlock(pos.above(), joined(state.setValue(HALF, DoubleBlockHalf.UPPER), level, pos.above()), Block.UPDATE_ALL);
    }

    @Override
    protected BlockState updateShape(BlockState state, LevelReader level, ScheduledTickAccess ticks, BlockPos pos,
            Direction direction, BlockPos neighbourPos, BlockState neighbour, RandomSource random) {
        boolean lower = state.getValue(HALF) == DoubleBlockHalf.LOWER;
        // the other half gone: this one goes too (it drops nothing; the half that was broken dropped the item)
        if (direction == (lower ? Direction.UP : Direction.DOWN)
                && !(neighbour.is(this) && neighbour.getValue(HALF) != state.getValue(HALF)))
            return Blocks.AIR.defaultBlockState();
        return direction.getAxis().isHorizontal() ? joined(state, level, pos) : state;
    }

    @Override
    protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        return state.getValue(HALF) == DoubleBlockHalf.UPPER ? CANOPY : COUNTER.get(state.getValue(FACING));
    }

    @Override
    protected ItemStack getCloneItemStack(LevelReader level, BlockPos pos, BlockState state, boolean includeData) {
        Supplier<? extends Item> item = ITEMS.get(state.getValue(COLOUR));
        return item == null ? super.getCloneItemStack(level, pos, state, includeData) : new ItemStack(item.get());
    }

    @Override
    protected BlockState rotate(BlockState state, net.minecraft.world.level.block.Rotation rotation) {
        BlockState out = super.rotate(state, rotation);
        for (Direction d : Direction.Plane.HORIZONTAL)
            out = out.setValue(side(rotation.rotate(d)), state.getValue(side(d)));
        return out;
    }

    @Override
    protected BlockState mirror(BlockState state, net.minecraft.world.level.block.Mirror mirror) {
        BlockState out = super.mirror(state, mirror);
        for (Direction d : Direction.Plane.HORIZONTAL)
            out = out.setValue(side(mirror.mirror(d)), state.getValue(side(d)));
        return out;
    }
}
