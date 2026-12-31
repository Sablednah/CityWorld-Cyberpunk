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
import net.minecraft.world.level.block.SimpleWaterloggedBlock;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.AttachFace;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.BooleanProperty;
import net.minecraft.world.level.block.state.properties.EnumProperty;
import net.minecraft.world.level.material.FluidState;
import net.minecraft.world.level.material.Fluids;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.VoxelShape;

/**
 * A fluorescent strip light (owner, 2026-12-28: "a flouresant strip light - a good one and a flickering broken one -
 * we can use in office and shops - but mainly as a swap out for the end rods in the subways"): a slim fitting the
 * length of its cell, flat against a ceiling, a floor or a wall. Its state is a lever's: {@code face} (ceiling,
 * floor, wall) and a horizontal {@code facing}. On a ceiling or a floor the tube runs along {@code facing}'s axis;
 * on a wall it lies level against the wall behind it, and {@code facing} points out of that wall into the room.
 *
 * <p>Unlike a lever it asks nothing of what it is fixed to: it stays where it is put (it stands in for an end rod,
 * which hangs from anything), and nothing pops it off. (CityWorld: City Kit has the same block: kept the same by hand.) It is walked through. The flickering one is the same
 * block with a lower light: its flicker is a moving picture on the client and nothing the server does.</p>
 */
public class StripLightBlock extends HorizontalDirectionalBlock implements SimpleWaterloggedBlock {

    public static final MapCodec<StripLightBlock> CODEC = simpleCodec(StripLightBlock::new);
    public static final EnumProperty<AttachFace> FACE = BlockStateProperties.ATTACH_FACE;
    public static final BooleanProperty WATERLOGGED = BlockStateProperties.WATERLOGGED;

    /** The fitting, in sixteenths: so wide across its tube, and so deep from what it is fixed to. */
    public static final double WIDE = 6.0, DEEP = 2.5;
    private static final double SIDE = (16.0 - WIDE) / 2.0;

    public StripLightBlock(BlockBehaviour.Properties properties) {
        super(properties);
        registerDefaultState(stateDefinition.any().setValue(FACE, AttachFace.CEILING).setValue(FACING, Direction.NORTH)
                .setValue(WATERLOGGED, false));
    }

    @Override
    protected MapCodec<? extends HorizontalDirectionalBlock> codec() {
        return CODEC;
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(FACE, FACING, WATERLOGGED);
    }

    /** On the face that was clicked: under a ceiling or on a floor along the way the player looks, on a wall level. */
    @Override
    public BlockState getStateForPlacement(BlockPlaceContext context) {
        Direction clicked = context.getClickedFace();
        BlockState state = defaultBlockState().setValue(WATERLOGGED,
                context.getLevel().getFluidState(context.getClickedPos()).getType() == Fluids.WATER);
        if (clicked.getAxis() == Direction.Axis.Y)
            return state.setValue(FACE, clicked == Direction.UP ? AttachFace.FLOOR : AttachFace.CEILING)
                    .setValue(FACING, context.getHorizontalDirection());
        return state.setValue(FACE, AttachFace.WALL).setValue(FACING, clicked);
    }

    @Override
    protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        Direction facing = state.getValue(FACING);
        boolean alongZ = facing.getAxis() == Direction.Axis.Z;
        return switch (state.getValue(FACE)) {
        case CEILING -> alongZ ? Block.box(SIDE, 16 - DEEP, 0, 16 - SIDE, 16, 16) : Block.box(0, 16 - DEEP, SIDE, 16, 16, 16 - SIDE);
        case FLOOR -> alongZ ? Block.box(SIDE, 0, 0, 16 - SIDE, DEEP, 16) : Block.box(0, 0, SIDE, 16, DEEP, 16 - SIDE);
        // (against the wall behind it: the side facing points away from)
        case WALL -> switch (facing) {
            case SOUTH -> Block.box(0, SIDE, 0, 16, 16 - SIDE, DEEP);
            case EAST -> Block.box(0, SIDE, 0, DEEP, 16 - SIDE, 16);
            case WEST -> Block.box(16 - DEEP, SIDE, 0, 16, 16 - SIDE, 16);
            default -> Block.box(0, SIDE, 16 - DEEP, 16, 16 - SIDE, 16);
        };
        };
    }

    @Override
    protected BlockState updateShape(BlockState state, LevelReader level, ScheduledTickAccess ticks, BlockPos pos,
            Direction direction, BlockPos neighbourPos, BlockState neighbour, RandomSource random) {
        if (state.getValue(WATERLOGGED))
            ticks.scheduleTick(pos, Fluids.WATER, Fluids.WATER.getTickDelay(level));
        return super.updateShape(state, level, ticks, pos, direction, neighbourPos, neighbour, random);
    }

    @Override
    protected FluidState getFluidState(BlockState state) {
        return state.getValue(WATERLOGGED) ? Fluids.WATER.getSource(false) : super.getFluidState(state);
    }
}
