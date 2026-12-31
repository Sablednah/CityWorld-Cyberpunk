package com.sablednah.cityworldcyberpunk.block;

import com.mojang.serialization.MapCodec;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.util.RandomSource;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.EntityBlock;
import net.minecraft.world.level.block.HorizontalDirectionalBlock;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.IntegerProperty;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.VoxelShape;

/**
 * A bracket on a wall that a power cable hangs from. On its own it is a bracket; with a span (its block entity's
 * {@code cityworld_span}, the offset to the bracket at the other end) its renderer draws the cable between them,
 * sagging. CityWorld's spawn files place a pair with {@code "run": "span"}, which writes the span (7.4); {@code size}
 * is the cable's thickness (0 thin, 1 a feeder, 2 a main), any of them with {@code [size=*]}. In a ruin some have parted
 * ({@code cityworld_broken}, 8.2): their ends hang loose ({@link CableBreak}).
 */
public class CableBracketBlock extends HorizontalDirectionalBlock implements EntityBlock {

    public static final MapCodec<CableBracketBlock> CODEC = simpleCodec(CableBracketBlock::new);
    public static final IntegerProperty SIZE = IntegerProperty.create("size", 0, 2);
    private static final VoxelShape NORTH = Block.box(6, 7, 12, 10, 10, 16), SOUTH = Block.box(6, 7, 0, 10, 10, 4),
            WEST = Block.box(12, 7, 6, 16, 10, 10), EAST = Block.box(0, 7, 6, 4, 10, 10);

    public CableBracketBlock(BlockBehaviour.Properties properties) {
        super(properties);
        registerDefaultState(stateDefinition.any().setValue(FACING, Direction.NORTH).setValue(SIZE, 0));
    }

    @Override
    protected MapCodec<? extends HorizontalDirectionalBlock> codec() {
        return CODEC;
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(FACING, SIZE);
    }

    @Override
    public BlockState getStateForPlacement(BlockPlaceContext context) {
        Direction face = context.getClickedFace();
        return defaultBlockState().setValue(FACING,
                face.getAxis().isHorizontal() ? face : context.getHorizontalDirection().getOpposite());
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

    /** Client: a broken cable that is still live spits sparks from its frayed end now and then (not with steady lights). */
    @Override
    public void animateTick(BlockState state, Level level, BlockPos pos, RandomSource random) {
        if (random.nextInt(3) != 0 || !(level.getBlockEntity(pos) instanceof CableBlockEntity cable) || !cable.anyBroken()
                || CableBreak.steady.getAsBoolean() || !CableBreak.parts(state))
            return;
        int[] all = cable.spans();
        long seed = pos.asLong();
        for (int i = 0; i * 3 + 2 < all.length; i++) {
            int percent = cable.brokenAt(i);
            if (percent == 0)
                continue;
            int dx = all[i * 3], dy = all[i * 3 + 1], dz = all[i * 3 + 2];
            float length = (float) Math.sqrt(dx * dx + dy * dy + dz * dz);
            for (int side = 0; side < 2; side++) {
                boolean far = side == 1;
                if (!CableBreak.live(seed, i, far) || random.nextInt(2) != 0)
                    continue;
                BlockPos from = far ? pos.offset(dx, dy, dz) : pos;
                Direction facing = far ? farFacing(level.getBlockState(from), state, dx, dz) : state.getValue(FACING);
                float drop = CableBreak.drop(seed, i, far, length, percent, cable.room(far ? i : -1));
                float[] end = CableBreak.end(facing, drop);
                double x = from.getX() + end[0], y = from.getY() + end[1] - 0.12, z = from.getZ() + end[2];
                for (int n = 5 + random.nextInt(8); n > 0; n--)
                    level.addParticle(ParticleTypes.ELECTRIC_SPARK, x, y, z, (random.nextDouble() - 0.5) * 1.6,
                            random.nextDouble() * 0.9 - 0.7, (random.nextDouble() - 0.5) * 1.6);
            }
        }
    }

    /** Which way the far end's bracket looks: as it stands, or, where none was written, out from the wall it is fixed to. */
    public static Direction farFacing(BlockState there, BlockState near, int dx, int dz) {
        Direction facing = near.getValue(FACING);
        if (there.is(near.getBlock()))
            return there.getValue(FACING);
        return dx * facing.getStepX() + dz * facing.getStepZ() >= 2 ? facing.getOpposite() : facing;
    }

    @Override
    public BlockEntity newBlockEntity(BlockPos pos, BlockState state) {
        return new CableBlockEntity(pos, state);
    }
}
