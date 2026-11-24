package com.sablednah.cityworldcyberpunk.block;

import com.mojang.serialization.MapCodec;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.HorizontalDirectionalBlock;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.IntegerProperty;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.VoxelShape;

/**
 * A neon sign: a thin lit plate against a wall. One block per colour ({@code pink_neon_sign} ...), eight designs
 * each as a block state, so worldgen names the one it wants in a spawn file —
 * {@code cityworld_cyberpunk:pink_neon_sign[design=3]} — and a player right-clicks a placed sign to step through
 * them. {@code facing} is the way the sign faces, away from its wall; CityWorld's {@code facade} placement sets it.
 *
 * <p>The designs are strokes, not words: signage in this genre is there for density and light, and is not meant
 * to be read. Nothing here animates (the flicker rule in PLAN.md applies when something does).</p>
 */
public class NeonSignBlock extends HorizontalDirectionalBlock {

    public static final MapCodec<NeonSignBlock> CODEC = simpleCodec(NeonSignBlock::new);

    public static final int DESIGNS = 8;
    public static final IntegerProperty DESIGN = IntegerProperty.create("design", 0, DESIGNS - 1);

    private static final VoxelShape NORTH = Block.box(0, 0, 14, 16, 16, 16), SOUTH = Block.box(0, 0, 0, 16, 16, 2),
            WEST = Block.box(14, 0, 0, 16, 16, 16), EAST = Block.box(0, 0, 0, 2, 16, 16);

    public NeonSignBlock(BlockBehaviour.Properties properties) {
        super(properties);
        registerDefaultState(stateDefinition.any().setValue(FACING, Direction.NORTH).setValue(DESIGN, 0));
    }

    @Override
    protected MapCodec<? extends HorizontalDirectionalBlock> codec() {
        return CODEC;
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(FACING, DESIGN);
    }

    @Override
    public BlockState getStateForPlacement(BlockPlaceContext context) {
        // against the wall the player clicked: the sign faces back out of it; on a floor or ceiling, toward them
        Direction face = context.getClickedFace();
        Direction facing = face.getAxis().isHorizontal() ? face : context.getHorizontalDirection().getOpposite();
        // a different design each time, so a street of hand-placed signs is not eight of one
        int design = Math.floorMod(context.getClickedPos().hashCode(), DESIGNS);
        return defaultBlockState().setValue(FACING, facing).setValue(DESIGN, design);
    }

    /** An empty hand steps a placed sign to its next design. */
    @Override
    protected InteractionResult useWithoutItem(BlockState state, Level level, BlockPos pos, Player player,
            BlockHitResult hit) {
        if (!level.isClientSide())
            level.setBlock(pos, state.cycle(DESIGN), Block.UPDATE_ALL);
        return InteractionResult.SUCCESS;
    }

    @Override
    protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        return switch (state.getValue(FACING)) {
            case SOUTH -> SOUTH;
            case WEST -> WEST;
            case EAST -> EAST;
            default -> NORTH;
        };
    }
}
