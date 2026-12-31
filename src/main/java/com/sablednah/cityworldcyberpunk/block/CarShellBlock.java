package com.sablednah.cityworldcyberpunk.block;

import java.util.EnumMap;
import java.util.Map;

import com.mojang.serialization.MapCodec;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;
import net.minecraft.util.StringRepresentable;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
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
import net.minecraft.world.level.block.state.properties.EnumProperty;
import net.minecraft.world.level.pathfinder.PathComputationType;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

/**
 * A car that stays where it is: two blocks, {@code part=front} and {@code part=back} one cell behind it, {@code facing} the
 * way its nose points. Each half is drawn a cell past its own block all round, so the whole is four blocks long and a
 * little over two wide; what stops a walker is as big (the bonnet lower than the roof). Either half broken takes the other.
 * <p>
 * Which car it is (a paint, or one of the wrecks) is dealt by the place of its front, the same for both halves.
 */
public class CarShellBlock extends HorizontalDirectionalBlock {

    /** Which end of the car a block is. */
    public enum Part implements StringRepresentable {
        FRONT("front"), BACK("back");

        private final String name;

        Part(String name) {
            this.name = name;
        }

        @Override
        public String getSerializedName() {
            return name;
        }
    }

    public static final MapCodec<CarShellBlock> CODEC = simpleCodec(CarShellBlock::new);
    public static final EnumProperty<Part> PART = EnumProperty.create("part", Part.class);
    // (in sixteenths, the nose to the north: the body and the bonnet, then the cabin over it)
    private static final Map<Direction, VoxelShape> FRONTS = turned(new double[][] { { -8, 0, -15, 24, 12, 16 }, { -6, 12, 6, 22, 29, 16 } });
    private static final Map<Direction, VoxelShape> BACKS = turned(new double[][] { { -8, 0, 0, 24, 15, 31 }, { -6, 15, 0, 22, 29, 19 } });

    private static final Map<Direction, VoxelShape> VAN_FRONTS = turned(new double[][] { { -8, 0, -15, 24, 12, 16 }, { -7, 12, 6, 23, 30, 16 } });
    private static final Map<Direction, VoxelShape> VAN_BACKS = turned(new double[][] { { -8, 0, 0, 24, 30, 31 } });

    private final boolean van;

    public CarShellBlock(BlockBehaviour.Properties properties) {
        this(properties, false);
    }

    /** {@code van}: a box as high as the roof all the way back, in place of a cabin and a boot. */
    public CarShellBlock(BlockBehaviour.Properties properties, boolean van) {
        super(properties);
        this.van = van;
        registerDefaultState(stateDefinition.any().setValue(FACING, Direction.NORTH).setValue(PART, Part.FRONT));
    }

    @Override
    protected MapCodec<? extends HorizontalDirectionalBlock> codec() {
        return CODEC;
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(FACING, PART);
    }

    private static Map<Direction, VoxelShape> turned(double[][] boxes) {
        Map<Direction, VoxelShape> out = new EnumMap<>(Direction.class);
        for (Direction facing : Direction.Plane.HORIZONTAL) {
            VoxelShape shape = Shapes.empty();
            for (double[] b : boxes)
                shape = Shapes.or(shape, switch (facing) {
                case SOUTH -> Block.box(16 - b[3], b[1], 16 - b[5], 16 - b[0], b[4], 16 - b[2]);
                case EAST -> Block.box(16 - b[5], b[1], b[0], 16 - b[2], b[4], b[3]);
                case WEST -> Block.box(b[2], b[1], 16 - b[3], b[5], b[4], 16 - b[0]);
                default -> Block.box(b[0], b[1], b[2], b[3], b[4], b[5]);
                });
            out.put(facing, shape);
        }
        return out;
    }

    /** The way from this half to the other. */
    private static Direction toOther(BlockState state) {
        return state.getValue(PART) == Part.FRONT ? state.getValue(FACING).getOpposite() : state.getValue(FACING);
    }

    @Override
    public BlockState getStateForPlacement(BlockPlaceContext context) {
        Direction facing = context.getHorizontalDirection(); // put down tail first, its nose the way the player looks
        BlockPos nose = context.getClickedPos().relative(facing);
        Level level = context.getLevel();
        return level.getBlockState(nose).canBeReplaced(context) && level.getWorldBorder().isWithinBounds(nose)
                ? defaultBlockState().setValue(FACING, facing).setValue(PART, Part.BACK) : null;
    }

    @Override
    public void setPlacedBy(Level level, BlockPos pos, BlockState state, LivingEntity placer, ItemStack stack) {
        level.setBlock(pos.relative(state.getValue(FACING)), state.setValue(PART, Part.FRONT), Block.UPDATE_ALL);
    }

    @Override
    protected BlockState updateShape(BlockState state, LevelReader level, ScheduledTickAccess ticks, BlockPos pos,
            Direction direction, BlockPos neighbourPos, BlockState neighbour, RandomSource random) {
        // the other half gone: this one goes too (the loot table drops the car from its front only)
        if (direction == toOther(state) && !(neighbour.is(this) && neighbour.getValue(PART) != state.getValue(PART)))
            return Blocks.AIR.defaultBlockState();
        return state;
    }

    @Override
    public BlockState playerWillDestroy(Level level, BlockPos pos, BlockState state, Player player) {
        // (as a bed: whoever builds without counting gets nothing from the front when they break the back)
        if (!level.isClientSide() && player.preventsBlockDrops() && state.getValue(PART) == Part.BACK) {
            BlockPos front = pos.relative(toOther(state));
            BlockState there = level.getBlockState(front);
            if (there.is(this) && there.getValue(PART) == Part.FRONT) {
                level.setBlock(front, Blocks.AIR.defaultBlockState(), Block.UPDATE_ALL | Block.UPDATE_SUPPRESS_DROPS);
                level.levelEvent(player, 2001, front, Block.getId(there));
            }
        }
        return super.playerWillDestroy(level, pos, state, player);
    }

    @Override
    protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        boolean front = state.getValue(PART) == Part.FRONT;
        return (van ? front ? VAN_FRONTS : VAN_BACKS : front ? FRONTS : BACKS).get(state.getValue(FACING));
    }

    @Override
    protected boolean propagatesSkylightDown(BlockState state) {
        return true;
    }

    @Override
    protected boolean isPathfindable(BlockState state, PathComputationType type) {
        return false;
    }

    /** Both halves deal their looks by where the front stands: one car, not the nose of one and the tail of another. */
    @Override
    protected long getSeed(BlockState state, BlockPos pos) {
        return Mth.getSeed(state.getValue(PART) == Part.FRONT ? pos : pos.relative(toOther(state)));
    }
}
