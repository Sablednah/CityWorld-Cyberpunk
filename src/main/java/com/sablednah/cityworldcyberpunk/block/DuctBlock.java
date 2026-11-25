package com.sablednah.cityworldcyberpunk.block;

import com.mojang.serialization.MapCodec;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.util.RandomSource;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.LevelReader;
import net.minecraft.world.level.ScheduledTickAccess;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.HorizontalDirectionalBlock;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.BooleanProperty;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

/**
 * A wall duct: a square duct a little off its wall that joins the ducts above, below and beside it on the same wall
 * (same block, same facing), so a run branches into a T or a cross the way redstone does; a duct with one neighbour
 * or none turns back into the wall (the model's elbow). {@code left} is clockwise of {@code facing}, as on the
 * neon signs. A duct also joins what it serves (tag {@code duct_joins}). CityWorld's spawn rows and stacks lay runs, and its neighbour pass joins them.
 */
public class DuctBlock extends HorizontalDirectionalBlock {

    public static final MapCodec<DuctBlock> CODEC = simpleCodec(DuctBlock::new);
    public static final BooleanProperty UP = BlockStateProperties.UP, DOWN = BlockStateProperties.DOWN,
            LEFT = BooleanProperty.create("left"), RIGHT = BooleanProperty.create("right");
    /** What a duct joins besides another duct on its wall (data: block tag cityworld_cyberpunk:duct_joins). */
    public static final net.minecraft.tags.TagKey<Block> JOINS = net.minecraft.tags.TagKey.create(
            net.minecraft.core.registries.Registries.BLOCK,
            net.minecraft.resources.Identifier.fromNamespaceAndPath("cityworld_cyberpunk", "duct_joins"));

    public DuctBlock(BlockBehaviour.Properties properties) {
        super(properties);
        registerDefaultState(stateDefinition.any().setValue(FACING, Direction.NORTH).setValue(UP, false)
                .setValue(DOWN, false).setValue(LEFT, false).setValue(RIGHT, false));
    }

    @Override
    protected MapCodec<? extends HorizontalDirectionalBlock> codec() {
        return CODEC;
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(FACING, UP, DOWN, LEFT, RIGHT);
    }

    @Override
    public BlockState getStateForPlacement(BlockPlaceContext context) {
        Direction face = context.getClickedFace();
        Direction facing = face.getAxis().isHorizontal() ? face : context.getHorizontalDirection().getOpposite();
        // placed on another duct's side, take its facing, so a branch can be built off a run
        BlockState against = context.getLevel().getBlockState(context.getClickedPos().relative(face.getOpposite()));
        if (against.is(this))
            facing = against.getValue(FACING);
        return joined(defaultBlockState().setValue(FACING, facing), context.getLevel(), context.getClickedPos());
    }

    private boolean joins(BlockState state, BlockGetter level, BlockPos pos) {
        BlockState there = level.getBlockState(pos);
        // another duct on the same wall, or what a duct serves (an air-conditioner, a vent box, a fan, a grille)
        return there.is(this) ? there.getValue(FACING) == state.getValue(FACING) : there.is(JOINS);
    }

    private BlockState joined(BlockState state, BlockGetter level, BlockPos pos) {
        Direction facing = state.getValue(FACING);
        return state.setValue(UP, joins(state, level, pos.above())).setValue(DOWN, joins(state, level, pos.below()))
                .setValue(LEFT, joins(state, level, pos.relative(facing.getClockWise())))
                .setValue(RIGHT, joins(state, level, pos.relative(facing.getCounterClockWise())));
    }

    @Override
    protected BlockState updateShape(BlockState state, LevelReader level, ScheduledTickAccess ticks, BlockPos pos,
            Direction direction, BlockPos neighbourPos, BlockState neighbour, RandomSource random) {
        return joined(state, level, pos);
    }

    @Override
    protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        // the duct's whole cross through the block, against its wall
        VoxelShape upright = box(state.getValue(FACING), 5, 0, 9, 11, 16, 16);
        VoxelShape across = box(state.getValue(FACING), 0, 5, 9, 16, 11, 16);
        return Shapes.or(upright, across);
    }

    /** A box drawn for facing north (wall to the south), turned to the block's facing. */
    private static VoxelShape box(Direction facing, double x0, double y0, double z0, double x1, double y1, double z1) {
        return switch (facing) {
            case SOUTH -> Block.box(16 - x1, y0, 16 - z1, 16 - x0, y1, 16 - z0);
            case WEST -> Block.box(z0, y0, 16 - x1, z1, y1, 16 - x0);
            case EAST -> Block.box(16 - z1, y0, x0, 16 - z0, y1, x1);
            default -> Block.box(x0, y0, z0, x1, y1, z1);
        };
    }
}
