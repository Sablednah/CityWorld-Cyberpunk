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
import net.minecraft.world.level.block.RenderShape;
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
 * A parked food truck: four blocks long, two wide and two and a half high (owner, 2026-11-26). It stands in sixteen
 * cells: four {@code part}s along it (cab, galley, body, rear), two rows deep ({@code back}: the row away from the
 * serving side) and two high ({@code half}). The four cells along the serving side carry the models, which reach
 * across the row behind and up past the cell above; the row behind is only solid. Its serving hatch faces
 * {@code facing}; its nose points to the left of someone looking at the hatch (west, for a truck facing north).
 * A player's item parks the whole truck; breaking any part takes it all (the galley's lower front cell drops the
 * item). CityWorld stands one from a structure template. In three liveries.
 */
public class TruckBlock extends HorizontalDirectionalBlock {

    public enum Part implements StringRepresentable {
        CAB, GALLEY, BODY, REAR;

        @Override
        public String getSerializedName() {
            return name().toLowerCase(Locale.ROOT);
        }
    }

    public enum Livery implements StringRepresentable {
        BLUE, RED, WHITE;

        @Override
        public String getSerializedName() {
            return name().toLowerCase(Locale.ROOT);
        }
    }

    public static final MapCodec<TruckBlock> CODEC = simpleCodec(TruckBlock::new);
    public static final EnumProperty<DoubleBlockHalf> HALF = BlockStateProperties.DOUBLE_BLOCK_HALF;
    public static final EnumProperty<Part> PART = EnumProperty.create("part", Part.class);
    public static final EnumProperty<Livery> LIVERY = EnumProperty.create("livery", Livery.class);
    public static final BooleanProperty BACK = BooleanProperty.create("back");
    public static final Map<Livery, Supplier<? extends Item>> ITEMS = new EnumMap<>(Livery.class);

    /** The parts from the rear to the nose. */
    private static final Part[] ALONG = { Part.REAR, Part.BODY, Part.GALLEY, Part.CAB };
    /** Front row, then back row; each by facing: a pixel in on the truck's own side, whole on the side it shares. */
    private static final Map<Direction, VoxelShape> FRONT = new EnumMap<>(Direction.class), REAR_ROW = new EnumMap<>(Direction.class);
    static {
        FRONT.put(Direction.NORTH, Block.box(0, 0, 1, 16, 16, 16));
        FRONT.put(Direction.EAST, Block.box(0, 0, 0, 15, 16, 16));
        FRONT.put(Direction.SOUTH, Block.box(0, 0, 0, 16, 16, 15));
        FRONT.put(Direction.WEST, Block.box(1, 0, 0, 16, 16, 16));
        REAR_ROW.put(Direction.NORTH, Block.box(0, 0, 0, 16, 16, 15));
        REAR_ROW.put(Direction.EAST, Block.box(1, 0, 0, 16, 16, 16));
        REAR_ROW.put(Direction.SOUTH, Block.box(0, 0, 1, 16, 16, 16));
        REAR_ROW.put(Direction.WEST, Block.box(0, 0, 0, 15, 16, 16));
    }

    public TruckBlock(BlockBehaviour.Properties properties) {
        super(properties);
        registerDefaultState(stateDefinition.any().setValue(FACING, Direction.NORTH).setValue(HALF, DoubleBlockHalf.LOWER)
                .setValue(PART, Part.GALLEY).setValue(LIVERY, Livery.BLUE).setValue(BACK, false));
    }

    @Override
    protected MapCodec<? extends HorizontalDirectionalBlock> codec() {
        return CODEC;
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(FACING, HALF, PART, LIVERY, BACK);
    }

    /** From the rear toward the cab: the left of someone looking at the hatch. */
    private static Direction nose(BlockState state) {
        return state.getValue(FACING).getCounterClockWise();
    }

    /** The cell of a part, row and half, counted from the galley's lower front cell. */
    private static BlockPos cell(BlockPos galley, BlockState state, int along, boolean back, boolean upper) {
        BlockPos pos = galley.relative(nose(state), along - 2); // the galley is ALONG[2]
        if (back)
            pos = pos.relative(state.getValue(FACING).getOpposite());
        return upper ? pos.above() : pos;
    }

    @Override
    public BlockState getStateForPlacement(BlockPlaceContext context) {
        // the clicked cell is the galley's, on the serving side: every one of the sixteen cells must be free
        BlockState state = defaultBlockState().setValue(FACING, context.getHorizontalDirection().getOpposite());
        BlockPos pos = context.getClickedPos();
        Level level = context.getLevel();
        if (pos.getY() >= level.getMaxY())
            return null;
        for (int along = 0; along < ALONG.length; along++)
            for (int row = 0; row < 2; row++)
                for (int up = 0; up < 2; up++) {
                    BlockPos at = cell(pos, state, along, row == 1, up == 1);
                    if (!at.equals(pos) && !level.getBlockState(at).canBeReplaced())
                        return null;
                }
        return state;
    }

    @Override
    public void setPlacedBy(Level level, BlockPos pos, BlockState state, LivingEntity placer, ItemStack stack) {
        for (int along = 0; along < ALONG.length; along++)
            for (int row = 0; row < 2; row++)
                for (int up = 0; up < 2; up++) {
                    BlockPos at = cell(pos, state, along, row == 1, up == 1);
                    if (!at.equals(pos))
                        level.setBlock(at, state.setValue(PART, ALONG[along]).setValue(BACK, row == 1)
                                .setValue(HALF, up == 0 ? DoubleBlockHalf.LOWER : DoubleBlockHalf.UPPER), Block.UPDATE_ALL);
                }
    }

    private boolean isTruck(BlockState state, BlockState other) {
        return other.is(this) && other.getValue(FACING) == state.getValue(FACING);
    }

    @Override
    protected BlockState updateShape(BlockState state, LevelReader level, ScheduledTickAccess ticks, BlockPos pos,
            Direction direction, BlockPos neighbourPos, BlockState neighbour, RandomSource random) {
        // a cell whose neighbour in the truck is gone goes too, so breaking one takes the whole truck
        boolean lower = state.getValue(HALF) == DoubleBlockHalf.LOWER, back = state.getValue(BACK);
        Part part = state.getValue(PART);
        Direction nose = nose(state), facing = state.getValue(FACING);
        boolean inside = direction == (lower ? Direction.UP : Direction.DOWN)
                || direction == (back ? facing : facing.getOpposite())
                || (direction == nose && part != Part.CAB) || (direction == nose.getOpposite() && part != Part.REAR);
        return inside && !isTruck(state, neighbour) ? Blocks.AIR.defaultBlockState() : state;
    }

    @Override
    protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        VoxelShape shape = (state.getValue(BACK) ? REAR_ROW : FRONT).get(state.getValue(FACING));
        // the upper cells stand half a block past their own top: the truck is two and a half high
        return state.getValue(HALF) == DoubleBlockHalf.UPPER ? TALL.computeIfAbsent(shape, s -> {
            var box = s.bounds();
            return Block.box(box.minX * 16, 0, box.minZ * 16, box.maxX * 16, 24, box.maxZ * 16);
        }) : shape;
    }

    private static final Map<VoxelShape, VoxelShape> TALL = new java.util.concurrent.ConcurrentHashMap<>();

    @Override
    protected RenderShape getRenderShape(BlockState state) {
        return state.getValue(BACK) ? RenderShape.INVISIBLE : RenderShape.MODEL;
    }

    @Override
    protected ItemStack getCloneItemStack(LevelReader level, BlockPos pos, BlockState state, boolean includeData) {
        Supplier<? extends Item> item = ITEMS.get(state.getValue(LIVERY));
        return item == null ? super.getCloneItemStack(level, pos, state, includeData) : new ItemStack(item.get());
    }
}
