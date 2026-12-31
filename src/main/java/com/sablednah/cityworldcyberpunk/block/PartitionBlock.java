package com.sablednah.cityworldcyberpunk.block;

import java.util.Map;
import java.util.function.Function;

import org.jetbrains.annotations.Nullable;

import com.mojang.serialization.MapCodec;
import com.sablednah.cityworldcyberpunk.CyberpunkMod;
import com.sablednah.cityworldcyberpunk.compat.Boxes;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.tags.TagKey;
import net.minecraft.util.StringRepresentable;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.CrossCollisionBlock;
import net.minecraft.world.level.block.IronBarsBlock;
import net.minecraft.world.level.block.Mirror;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.BooleanProperty;
import net.minecraft.world.level.block.state.properties.EnumProperty;
import net.minecraft.world.level.material.Fluids;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;
import com.sablednah.cityworldcyberpunk.platform.Tags;

/**
 * An office's cubicle wall: a thin panel that joins its neighbours as a pane does, a block and a half high in one
 * block (as a fence's collision is): too high to step over, low enough to talk across. {@code north}, {@code east},
 * {@code south} and {@code west} say where it reaches: to the next partition, to a wall, and to a pane of glass or
 * iron bars, which stand in the middle of their own cell: {@code pane} is true when one of them is met, and the
 * panel then runs on to it. The cell above it wants to be free: its top half is drawn there.
 * <p>
 * It may stand in a row of desks, in a desk's place ({@code desk}: on which sides one stands beside it). Then the
 * desk's own top runs on to the panel, in that desk's look ({@code worktop}), and the row is one long desk with
 * screens through it. What counts as a desk is a block tag for each look, so another mod's desk can join.
 * <p>
 * Or it runs along the backs of a row of desks ({@code desk}: {@code back_} and the side they are on). Then their tops
 * run on to it as well (owner, 2026-12-29: "might need backs of desks to connect to dividers as well"), on each half of
 * the cell its panel runs through; and past a partition that stands in that row in a desk's place.
 * <p>
 * The last of a run fills its cell all the same, with a post at the far edge ({@link #reaches}).
 */
public class PartitionBlock extends CrossCollisionBlock {

    /**
     * On which of its sides a desk stands beside it: one, the two along x, the two along z, or none; {@code BACK_}: the
     * desks there have their backs to it.
     */
    public enum Desk implements StringRepresentable {
        NONE("none"), NORTH("north"), EAST("east"), SOUTH("south"), WEST("west"), X("x"), Z("z"),
        BACK_NORTH("back_north"), BACK_EAST("back_east"), BACK_SOUTH("back_south"), BACK_WEST("back_west"),
        BACK_X("back_x"), BACK_Z("back_z");

        private final String name;

        Desk(String name) {
            this.name = name;
        }

        /** The same sides, the desks there with their backs to it. */
        Desk back() {
            return switch (this) {
                case NORTH -> BACK_NORTH;
                case EAST -> BACK_EAST;
                case SOUTH -> BACK_SOUTH;
                case WEST -> BACK_WEST;
                case X -> BACK_X;
                case Z -> BACK_Z;
                default -> this;
            };
        }

        /** The sides alone, whichever way the desks there face. */
        Desk sides() {
            return switch (this) {
                case BACK_NORTH -> NORTH;
                case BACK_EAST -> EAST;
                case BACK_SOUTH -> SOUTH;
                case BACK_WEST -> WEST;
                case BACK_X -> X;
                case BACK_Z -> Z;
                default -> this;
            };
        }

        boolean isBack() {
            return sides() != this;
        }

        boolean at(Direction side) {
            return switch (this) {
                case NONE -> false;
                case NORTH -> side == Direction.NORTH;
                case EAST -> side == Direction.EAST;
                case SOUTH -> side == Direction.SOUTH;
                case WEST -> side == Direction.WEST;
                case X -> side.getAxis() == Direction.Axis.X;
                case Z -> side.getAxis() == Direction.Axis.Z;
                default -> sides().at(side);
            };
        }

        static Desk of(@Nullable Direction side) {
            return side == null ? NONE : switch (side) {
                case NORTH -> NORTH;
                case EAST -> EAST;
                case SOUTH -> SOUTH;
                case WEST -> WEST;
                default -> NONE;
            };
        }

        Desk moved(Function<Direction, Direction> by) {
            return switch (this) {
                case NONE -> NONE;
                case NORTH -> of(by.apply(Direction.NORTH));
                case EAST -> of(by.apply(Direction.EAST));
                case SOUTH -> of(by.apply(Direction.SOUTH));
                case WEST -> of(by.apply(Direction.WEST));
                case X -> by.apply(Direction.EAST).getAxis() == Direction.Axis.X ? X : Z;
                case Z -> by.apply(Direction.NORTH).getAxis() == Direction.Axis.Z ? Z : X;
                default -> sides().moved(by).back();
            };
        }

        @Override
        public String getSerializedName() {
            return name;
        }
    }

    /** Whose top runs on to the panel: a tag of desks each, and how deep and thick that desk's top is. */
    public enum Worktop implements StringRepresentable {
        LAMINATE("laminate", 0, 14), STEEL("steel", 1, 14.5), BLACK("black", 1, 14.5);

        private final String name;
        private final double in, under;
        private final TagKey<Block> desks;

        /** @param in how far the top stands back from the cell's front and back; @param under its underside */
        Worktop(String name, double in, double under) {
            this.name = name;
            this.in = in;
            this.under = under;
            this.desks = TagKey.create(Registries.BLOCK, ResourceLocation.fromNamespaceAndPath(CyberpunkMod.MODID, "worktop/" + name));
        }

        static @Nullable Worktop of(BlockState desk) {
            for (Worktop top : values())
                if (desk.is(top.desks))
                    return top;
            return null;
        }

        /** The run of it from the cell's edge on that side to the panel in the middle. */
        VoxelShape from(Direction side) {
            return switch (side) {
                case WEST -> Block.box(0, under, in, 8, 16, 16 - in);
                case EAST -> Block.box(8, under, in, 16, 16, 16 - in);
                case NORTH -> Block.box(in, under, 0, 16 - in, 16, 8);
                default -> Block.box(in, under, 8, 16 - in, 16, 16);
            };
        }

        /** The run of it from the backs of the desks on that side to the panel, on the half of the cell toward {@code half}. */
        VoxelShape fromBacks(Direction side, Direction half) {
            boolean alongX = side.getAxis() == Direction.Axis.X;
            Direction x = alongX ? side : half, z = alongX ? half : side;
            double x0 = x == Direction.WEST ? 0 : 8, z0 = z == Direction.NORTH ? 0 : 8;
            return Block.box(x0, under, z0, x0 + 8, 16, z0 + 8);
        }

        @Override
        public String getSerializedName() {
            return name;
        }
    }

    public static final MapCodec<PartitionBlock> CODEC = simpleCodec(PartitionBlock::new);
    public static final EnumProperty<Desk> DESK = EnumProperty.create("desk", Desk.class);
    public static final EnumProperty<Worktop> WORKTOP = EnumProperty.create("worktop", Worktop.class);
    public static final BooleanProperty PANE = BooleanProperty.create("pane");

    private final Function<BlockState, VoxelShape> solid;

    public PartitionBlock(BlockBehaviour.Properties properties) {
        super(1.0F, 1.0F, 24.0F, 24.0F, 24.0F, properties);
        registerDefaultState(stateDefinition.any().setValue(NORTH, false).setValue(EAST, false).setValue(SOUTH, false)
                .setValue(WEST, false).setValue(WATERLOGGED, false).setValue(PANE, false).setValue(DESK, Desk.NONE)
                .setValue(WORKTOP, Worktop.LAMINATE));
        Map<Direction, VoxelShape> arms = Boxes.rotateHorizontal(Block.box(7, 0, 0, 9, 24, 8));
        solid = Boxes.forEachState(this, joins -> {
            BlockState state = joins;
            for (Direction side : Direction.Plane.HORIZONTAL)
                state = state.setValue(PROPERTY_BY_DIRECTION.get(side), reaches(joins, side));
            VoxelShape shape = Block.box(7, 0, 7, 9, 24, 9);
            for (Direction side : Direction.Plane.HORIZONTAL)
                if (state.getValue(PROPERTY_BY_DIRECTION.get(side)))
                    shape = Shapes.or(shape, arms.get(side));
            for (Direction side : Direction.Plane.HORIZONTAL)
                if (!state.getValue(DESK).at(side))
                    continue;
                else if (!state.getValue(DESK).isBack())
                    shape = Shapes.or(shape, state.getValue(WORKTOP).from(side));
                else
                    for (Direction half : new Direction[] { side.getClockWise(), side.getCounterClockWise() })
                        if (state.getValue(PROPERTY_BY_DIRECTION.get(half)))
                            shape = Shapes.or(shape, state.getValue(WORKTOP).fromBacks(side, half));
            return shape;
        });
    }

    @Override
    protected MapCodec<? extends CrossCollisionBlock> codec() {
        return CODEC;
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(NORTH, EAST, SOUTH, WEST, WATERLOGGED, PANE, DESK, WORKTOP);
    }

    /**
     * Whether the panel runs to that side of its cell: where it joins something, and at the end of a run on to the far
     * edge (owner, 2026-12-29: "might need them to fill block width regardless"). Joined to nothing it stands across the
     * row of desks it is in, else along x. The block state file draws the same.
     */
    private static boolean reaches(BlockState state, Direction side) {
        if (state.getValue(PROPERTY_BY_DIRECTION.get(side)))
            return true;
        int joins = 0;
        for (Direction other : Direction.Plane.HORIZONTAL)
            joins += state.getValue(PROPERTY_BY_DIRECTION.get(other)) ? 1 : 0;
        if (joins > 0)
            return joins == 1 && state.getValue(PROPERTY_BY_DIRECTION.get(side.getOpposite()));
        Desk desk = state.getValue(DESK);
        boolean rowAlongX = desk.at(Direction.EAST) || desk.at(Direction.WEST);
        return rowAlongX == (side.getAxis() == Direction.Axis.Z);
    }

    /** What is thin and stands in the middle of its cell: a pane of glass, iron bars. */
    private static boolean isPane(BlockState other) {
        return other.getBlock() instanceof IronBarsBlock || other.is(Tags.Blocks.GLASS_PANES);
    }

    /** Another partition, a wall (a whole block, a block of glass) or a pane; never the desk that stands in it. */
    private static boolean joins(BlockState other) {
        return other.getBlock() instanceof PartitionBlock || isPane(other) || !isExceptionForConnection(other)
                && (other.isSolidRender(net.minecraft.world.level.EmptyBlockGetter.INSTANCE, BlockPos.ZERO) || other.is(Tags.Blocks.GLASS_BLOCKS));
    }

    /**
     * The look of the desk on that side, or null: there is none, or it is not one of the row (its front or its back is
     * what the panel's cell touches), or the panel only runs on from it and would meet it end on.
     */
    private static @Nullable Worktop deskAt(Direction side, BlockState other, BlockState panel) {
        Worktop top = Worktop.of(other);
        if (top == null)
            return null;
        Direction facing = other.getOptionalValue(BlockStateProperties.HORIZONTAL_FACING)
                .orElse(other.getOptionalValue(BlockStateProperties.FACING).orElse(null));
        if (facing != null && facing.getAxis() == side.getAxis())
            return null;
        boolean across = panel.getValue(PROPERTY_BY_DIRECTION.get(side.getClockWise()))
                || panel.getValue(PROPERTY_BY_DIRECTION.get(side.getCounterClockWise()));
        return !across && panel.getValue(PROPERTY_BY_DIRECTION.get(side.getOpposite())) ? null : top;
    }

    /**
     * The look of the row of desks on that side that has its back to this panel, or null: a desk facing away from it, or
     * a partition that stands in such a row in a desk's place and has that row's top on every half this panel runs
     * through (else a stub of it would hang where there is no desk).
     */
    private static @Nullable Worktop backAt(Direction side, BlockState other, BlockState panel) {
        boolean one = panel.getValue(PROPERTY_BY_DIRECTION.get(side.getClockWise())),
                two = panel.getValue(PROPERTY_BY_DIRECTION.get(side.getCounterClockWise()));
        if (!one && !two)
            return null;
        if (other.getBlock() instanceof PartitionBlock) {
            Desk row = other.getValue(DESK);
            return row.isBack() || one && !row.at(side.getClockWise()) || two && !row.at(side.getCounterClockWise()) ? null
                    : other.getValue(WORKTOP);
        }
        Worktop top = Worktop.of(other);
        return top != null && other.getOptionalValue(BlockStateProperties.HORIZONTAL_FACING)
                .orElse(other.getOptionalValue(BlockStateProperties.FACING).orElse(null)) == side ? top : null;
    }

    /** The state with every join worked out from what stands on its four sides. */
    private static BlockState joined(BlockState state, Function<Direction, BlockState> beside) {
        boolean pane = false;
        for (Direction side : Direction.Plane.HORIZONTAL) {
            BlockState other = beside.apply(side);
            state = state.setValue(PROPERTY_BY_DIRECTION.get(side), joins(other));
            pane |= isPane(other);
        }
        Desk desk = Desk.NONE;
        Worktop look = Worktop.LAMINATE;
        for (boolean backs : new boolean[] { false, true }) {
            if (desk != Desk.NONE)
                break; // (it stands in a row: what has its back to it as well stays as it is)
            for (Direction low : new Direction[] { Direction.WEST, Direction.NORTH }) {
                Direction high = low.getOpposite();
                Worktop one = backs ? backAt(low, beside.apply(low), state) : deskAt(low, beside.apply(low), state),
                        other = backs ? backAt(high, beside.apply(high), state) : deskAt(high, beside.apply(high), state);
                if (one != null && other != null) {
                    desk = low == Direction.WEST ? Desk.X : Desk.Z;
                    look = one;
                    break;
                }
                if (desk == Desk.NONE && (one != null || other != null)) {
                    desk = Desk.of(one != null ? low : high);
                    look = one != null ? one : other;
                }
            }
            if (backs)
                desk = desk.back();
        }
        return state.setValue(PANE, pane).setValue(DESK, desk).setValue(WORKTOP, look);
    }

    @Override
    public BlockState getStateForPlacement(BlockPlaceContext context) {
        BlockGetter level = context.getLevel();
        BlockPos pos = context.getClickedPos();
        return joined(defaultBlockState().setValue(WATERLOGGED, level.getFluidState(pos).getType() == Fluids.WATER),
                side -> level.getBlockState(pos.relative(side)));
    }

    @Override
    protected BlockState updateShape(BlockState state, Direction direction, BlockState neighbour, net.minecraft.world.level.LevelAccessor level,
            BlockPos pos, BlockPos neighbourPos) {
        if (state.getValue(WATERLOGGED))
            level.scheduleTick(pos, Fluids.WATER, Fluids.WATER.getTickDelay(level));
        // (every side is read again: whether a desk counts depends on which way the panel runs)
        return direction.getAxis().isHorizontal()
                ? joined(state, side -> side == direction ? neighbour : level.getBlockState(pos.relative(side)))
                : super.updateShape(state, direction, neighbour, level, pos, neighbourPos);
    }

    @Override
    protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        return solid.apply(state);
    }

    @Override
    protected VoxelShape getCollisionShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        return solid.apply(state);
    }

    @Override
    protected BlockState rotate(BlockState state, Rotation rotation) {
        return super.rotate(state, rotation).setValue(DESK, state.getValue(DESK).moved(rotation::rotate));
    }

    @Override
    protected BlockState mirror(BlockState state, Mirror mirror) {
        return super.mirror(state, mirror).setValue(DESK, state.getValue(DESK).moved(mirror::mirror));
    }
}
