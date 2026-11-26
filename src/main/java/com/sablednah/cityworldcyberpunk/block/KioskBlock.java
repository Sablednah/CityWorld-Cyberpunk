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
 * A street kiosk: a booth two blocks high, its counter and canopy toward {@code facing}, a lit name board on its
 * roof. Booths side by side facing the same way share a wall ({@code left} and {@code right}: left is the west
 * side of a booth facing north), so two make a longer bar. One block in four trades ({@code kind}).
 */
public class KioskBlock extends HorizontalDirectionalBlock {

    public enum Kind implements StringRepresentable {
        NOODLE, NEWS, PARTS, TEA;

        @Override
        public String getSerializedName() {
            return name().toLowerCase(Locale.ROOT);
        }
    }

    /** A booth's side: a wall, open to the booth beside it, or a second counter where the bar turns a corner. */
    public enum Side implements StringRepresentable {
        WALL, OPEN, COUNTER;

        @Override
        public String getSerializedName() {
            return name().toLowerCase(Locale.ROOT);
        }
    }

    public static final MapCodec<KioskBlock> CODEC = simpleCodec(KioskBlock::new);
    public static final EnumProperty<DoubleBlockHalf> HALF = BlockStateProperties.DOUBLE_BLOCK_HALF;
    public static final EnumProperty<Kind> KIND = EnumProperty.create("kind", Kind.class);
    /**
     * Each side (left is the west side of a booth facing north): open where a booth facing the same way stands
     * beside it, or one standing across its end with its back to it (a bar round a corner); the booth across the
     * end has an open {@code back} and a counter down the side that carries the first booth's counter on.
     */
    public static final EnumProperty<Side> LEFT = EnumProperty.create("left", Side.class),
            RIGHT = EnumProperty.create("right", Side.class);
    public static final BooleanProperty BACK = BooleanProperty.create("back");
    public static final Map<Kind, Supplier<? extends Item>> ITEMS = new EnumMap<>(Kind.class);

    private static final Map<Direction, VoxelShape> LOWER = new EnumMap<>(Direction.class), UPPER = new EnumMap<>(Direction.class);
    static {
        LOWER.put(Direction.NORTH, Block.box(0, 0, 4, 16, 16, 16));
        LOWER.put(Direction.EAST, Block.box(0, 0, 0, 12, 16, 16));
        LOWER.put(Direction.SOUTH, Block.box(0, 0, 0, 16, 16, 12));
        LOWER.put(Direction.WEST, Block.box(4, 0, 0, 16, 16, 16));
        UPPER.put(Direction.NORTH, Block.box(0, 0, 4, 16, 14, 16));
        UPPER.put(Direction.EAST, Block.box(0, 0, 0, 12, 14, 16));
        UPPER.put(Direction.SOUTH, Block.box(0, 0, 0, 16, 14, 12));
        UPPER.put(Direction.WEST, Block.box(4, 0, 0, 16, 14, 16));
    }

    public KioskBlock(BlockBehaviour.Properties properties) {
        super(properties);
        registerDefaultState(stateDefinition.any().setValue(FACING, Direction.NORTH).setValue(HALF, DoubleBlockHalf.LOWER)
                .setValue(KIND, Kind.NOODLE).setValue(LEFT, Side.WALL).setValue(RIGHT, Side.WALL).setValue(BACK, false));
    }

    @Override
    protected MapCodec<? extends HorizontalDirectionalBlock> codec() {
        return CODEC;
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(FACING, HALF, KIND, LEFT, RIGHT, BACK);
    }

    /** The world's side that is this booth's left: west for one facing north. */
    private static Direction leftOf(BlockState state) {
        return state.getValue(FACING).getCounterClockWise();
    }

    private static boolean booth(BlockState state, BlockState neighbour) {
        return neighbour.getBlock() instanceof KioskBlock && neighbour.getValue(HALF) == state.getValue(HALF);
    }

    /** A side: open to a booth facing as this one does, or to one with its back to this one. */
    private static Side side(BlockState state, BlockGetter level, BlockPos pos, Direction toward) {
        BlockState neighbour = level.getBlockState(pos.relative(toward));
        if (!booth(state, neighbour))
            return Side.WALL;
        Direction faces = neighbour.getValue(FACING);
        return faces == state.getValue(FACING) || faces == toward ? Side.OPEN : Side.WALL;
    }

    private static BlockState joined(BlockState state, BlockGetter level, BlockPos pos) {
        Direction facing = state.getValue(FACING), left = leftOf(state), right = left.getOpposite();
        Side l = side(state, level, pos, left), r = side(state, level, pos, right);
        // a booth behind this one that faces sideways: this one stands across its end, the bar turns the corner
        BlockState behind = level.getBlockState(pos.relative(facing.getOpposite()));
        boolean back = booth(state, behind) && behind.getValue(FACING).getAxis() != facing.getAxis();
        if (back) {
            if (behind.getValue(FACING) == left && l == Side.WALL)
                l = Side.COUNTER;
            else if (behind.getValue(FACING) == right && r == Side.WALL)
                r = Side.COUNTER;
        }
        return state.setValue(LEFT, l).setValue(RIGHT, r).setValue(BACK, back);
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
        if (direction == (lower ? Direction.UP : Direction.DOWN)
                && !(neighbour.is(this) && neighbour.getValue(HALF) != state.getValue(HALF)))
            return Blocks.AIR.defaultBlockState();
        return direction.getAxis().isHorizontal() ? joined(state, level, pos) : state;
    }

    @Override
    protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        return (state.getValue(HALF) == DoubleBlockHalf.UPPER ? UPPER : LOWER).get(state.getValue(FACING));
    }

    @Override
    protected ItemStack getCloneItemStack(LevelReader level, BlockPos pos, BlockState state, boolean includeData) {
        Supplier<? extends Item> item = ITEMS.get(state.getValue(KIND));
        return item == null ? super.getCloneItemStack(level, pos, state, includeData) : new ItemStack(item.get());
    }

    @Override
    protected BlockState mirror(BlockState state, net.minecraft.world.level.block.Mirror mirror) {
        BlockState out = super.mirror(state, mirror);
        return mirror == net.minecraft.world.level.block.Mirror.NONE ? out
                : out.setValue(LEFT, state.getValue(RIGHT)).setValue(RIGHT, state.getValue(LEFT));
    }
}
