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
import net.minecraft.world.level.block.state.properties.DoubleBlockHalf;
import net.minecraft.world.level.block.state.properties.EnumProperty;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.VoxelShape;

/**
 * A parked food truck: six blocks, three long and two high, each one {@code part} (cab, body, rear) and
 * {@code half} of it. Its serving hatch faces {@code facing}; its nose points to the left of someone looking at the
 * hatch (west, for a truck facing north). A player's item parks the whole truck; breaking any part takes it all
 * (the body's lower half drops the item). CityWorld stands one from a structure template. In three liveries.
 */
public class TruckBlock extends HorizontalDirectionalBlock {

    public enum Part implements StringRepresentable {
        CAB, BODY, REAR;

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
    public static final Map<Livery, Supplier<? extends Item>> ITEMS = new EnumMap<>(Livery.class);

    private static final Map<Direction, VoxelShape> LOWER = new EnumMap<>(Direction.class), UPPER = new EnumMap<>(Direction.class);
    static {
        LOWER.put(Direction.NORTH, Block.box(0, 0, 1, 16, 16, 16));
        LOWER.put(Direction.EAST, Block.box(0, 0, 0, 15, 16, 16));
        LOWER.put(Direction.SOUTH, Block.box(0, 0, 0, 16, 16, 15));
        LOWER.put(Direction.WEST, Block.box(1, 0, 0, 16, 16, 16));
        UPPER.put(Direction.NORTH, Block.box(0, 0, 1, 16, 13, 16));
        UPPER.put(Direction.EAST, Block.box(0, 0, 0, 15, 13, 16));
        UPPER.put(Direction.SOUTH, Block.box(0, 0, 0, 16, 13, 15));
        UPPER.put(Direction.WEST, Block.box(1, 0, 0, 16, 13, 16));
    }

    public TruckBlock(BlockBehaviour.Properties properties) {
        super(properties);
        registerDefaultState(stateDefinition.any().setValue(FACING, Direction.NORTH).setValue(HALF, DoubleBlockHalf.LOWER)
                .setValue(PART, Part.BODY).setValue(LIVERY, Livery.BLUE));
    }

    @Override
    protected MapCodec<? extends HorizontalDirectionalBlock> codec() {
        return CODEC;
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(FACING, HALF, PART, LIVERY);
    }

    /** From the body toward the cab: the left of someone looking at the hatch. */
    private static Direction nose(BlockState state) {
        return state.getValue(FACING).getCounterClockWise();
    }

    @Override
    public BlockState getStateForPlacement(BlockPlaceContext context) {
        // the clicked cell is the body's: the cab and the rear either side of it, all six cells free
        BlockState state = defaultBlockState().setValue(FACING, context.getHorizontalDirection().getOpposite());
        BlockPos pos = context.getClickedPos();
        Level level = context.getLevel();
        Direction nose = nose(state);
        if (pos.getY() >= level.getMaxY())
            return null;
        for (int k = -1; k <= 1; k++)
            for (int up = 0; up <= 1; up++) {
                BlockPos at = pos.relative(nose, k).above(up);
                if (!(k == 0 && up == 0) && !level.getBlockState(at).canBeReplaced())
                    return null;
            }
        return state;
    }

    @Override
    public void setPlacedBy(Level level, BlockPos pos, BlockState state, LivingEntity placer, ItemStack stack) {
        Direction nose = nose(state);
        Part[] parts = { Part.REAR, Part.BODY, Part.CAB };
        for (int k = -1; k <= 1; k++)
            for (int up = 0; up <= 1; up++)
                if (!(k == 0 && up == 0))
                    level.setBlock(pos.relative(nose, k).above(up), state.setValue(PART, parts[k + 1])
                            .setValue(HALF, up == 0 ? DoubleBlockHalf.LOWER : DoubleBlockHalf.UPPER), Block.UPDATE_ALL);
    }

    private boolean isPart(BlockState state, BlockState other, Part part, DoubleBlockHalf half) {
        return other.is(this) && other.getValue(PART) == part && other.getValue(HALF) == half
                && other.getValue(FACING) == state.getValue(FACING);
    }

    @Override
    protected BlockState updateShape(BlockState state, LevelReader level, ScheduledTickAccess ticks, BlockPos pos,
            Direction direction, BlockPos neighbourPos, BlockState neighbour, RandomSource random) {
        // a part whose neighbour in the truck is gone goes too, so breaking one takes the whole truck
        boolean lower = state.getValue(HALF) == DoubleBlockHalf.LOWER;
        Part part = state.getValue(PART);
        Direction nose = nose(state);
        if (direction == (lower ? Direction.UP : Direction.DOWN)
                && !isPart(state, neighbour, part, lower ? DoubleBlockHalf.UPPER : DoubleBlockHalf.LOWER))
            return Blocks.AIR.defaultBlockState();
        if (direction == nose && part != Part.CAB
                && !isPart(state, neighbour, part == Part.REAR ? Part.BODY : Part.CAB, state.getValue(HALF)))
            return Blocks.AIR.defaultBlockState();
        if (direction == nose.getOpposite() && part != Part.REAR
                && !isPart(state, neighbour, part == Part.CAB ? Part.BODY : Part.REAR, state.getValue(HALF)))
            return Blocks.AIR.defaultBlockState();
        return state;
    }

    @Override
    protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        return (state.getValue(HALF) == DoubleBlockHalf.UPPER ? UPPER : LOWER).get(state.getValue(FACING));
    }

    @Override
    protected ItemStack getCloneItemStack(LevelReader level, BlockPos pos, BlockState state, boolean includeData) {
        Supplier<? extends Item> item = ITEMS.get(state.getValue(LIVERY));
        return item == null ? super.getCloneItemStack(level, pos, state, includeData) : new ItemStack(item.get());
    }
}
