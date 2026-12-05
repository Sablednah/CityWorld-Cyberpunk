package com.sablednah.cityworldcyberpunk.block;

import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;

import com.sablednah.cityworldcyberpunk.RatThings;
import com.sablednah.cityworldcyberpunk.entity.RatEntity;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.util.RandomSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.LevelReader;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.PipeBlock;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.BooleanProperty;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

/**
 * A rat cage, a block at a time (owner, 2026-11-29: "a multiblock cage. as many in a cuboid link to form a cage that
 * size"). Cage blocks side by side are one cage: each has bars only on the faces where no other cage block stands,
 * a tray under it where none is below, and is open inside, so the rats in it have the run of the whole. A cell may
 * hold a bed and a tube (the items, used on it); they come back when it is broken.
 *
 * <p>Sneaking and punching a cell puts your rat in (the one on your shoulder, else your nearest that is following
 * you: RatThings.onPunch); sneaking and using it with an empty hand takes one out, on to your shoulder if it is
 * yours and the shoulder is free.
 */
public class RatCageBlock extends Block {

    public static final BooleanProperty NORTH = BlockStateProperties.NORTH, EAST = BlockStateProperties.EAST,
            SOUTH = BlockStateProperties.SOUTH, WEST = BlockStateProperties.WEST, UP = BlockStateProperties.UP,
            DOWN = BlockStateProperties.DOWN;
    public static final BooleanProperty BED = BooleanProperty.create("bed"), TUBE = BooleanProperty.create("tube");

    private final VoxelShape[] shapes = new VoxelShape[64];

    public RatCageBlock(BlockBehaviour.Properties properties) {
        super(properties);
        registerDefaultState(stateDefinition.any().setValue(NORTH, false).setValue(EAST, false).setValue(SOUTH, false)
                .setValue(WEST, false).setValue(UP, false).setValue(DOWN, false).setValue(BED, false).setValue(TUBE, false));
        for (int mask = 0; mask < 64; mask++) {
            VoxelShape s = Shapes.empty();
            if ((mask & 1) == 0)
                s = Shapes.or(s, Block.box(0, 0, 0, 16, 16, 1)); // north
            if ((mask & 2) == 0)
                s = Shapes.or(s, Block.box(15, 0, 0, 16, 16, 16)); // east
            if ((mask & 4) == 0)
                s = Shapes.or(s, Block.box(0, 0, 15, 16, 16, 16)); // south
            if ((mask & 8) == 0)
                s = Shapes.or(s, Block.box(0, 0, 0, 1, 16, 16)); // west
            if ((mask & 16) == 0)
                s = Shapes.or(s, Block.box(0, 15, 0, 16, 16, 16)); // up
            if ((mask & 32) == 0)
                s = Shapes.or(s, Block.box(0, 0, 0, 16, 1, 16)); // down: the tray
            shapes[mask] = s;
        }
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(NORTH, EAST, SOUTH, WEST, UP, DOWN, BED, TUBE);
    }

    private static int mask(BlockState state) {
        return (state.getValue(NORTH) ? 1 : 0) | (state.getValue(EAST) ? 2 : 0) | (state.getValue(SOUTH) ? 4 : 0)
                | (state.getValue(WEST) ? 8 : 0) | (state.getValue(UP) ? 16 : 0) | (state.getValue(DOWN) ? 32 : 0);
    }

    @Override
    public VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        VoxelShape s = shapes[mask(state)];
        return s.isEmpty() ? Block.box(6, 6, 6, 10, 10, 10) : s; // a cell in the middle of a cage: something to aim at
    }

    @Override
    public VoxelShape getCollisionShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        return shapes[mask(state)];
    }

    @Override
    public BlockState getStateForPlacement(BlockPlaceContext context) {
        BlockState state = defaultBlockState();
        for (Direction d : Direction.values())
            state = state.setValue(PipeBlock.PROPERTY_BY_DIRECTION.get(d),
                    context.getLevel().getBlockState(context.getClickedPos().relative(d)).getBlock() instanceof RatCageBlock);
        return state;
    }

    @Override
    public BlockState updateShape(BlockState state, Direction direction, BlockState neighbour,
            net.minecraft.world.level.LevelAccessor level, BlockPos pos, BlockPos neighbourPos) {
        return state.setValue(PipeBlock.PROPERTY_BY_DIRECTION.get(direction), neighbour.getBlock() instanceof RatCageBlock);
    }

    /** A bed or a tube, used on a cell that has none, goes into it. */
    protected com.sablednah.cityworldcyberpunk.compat.ItemInteractionResult useItemOn(ItemStack stack, BlockState state, Level level, BlockPos pos, Player player,
            InteractionHand hand, BlockHitResult hit) {
        BooleanProperty fits = stack.is(RatThings.BED.get()) ? BED : stack.is(RatThings.TUBE.get()) ? TUBE : null;
        if (fits == null || state.getValue(fits))
            return com.sablednah.cityworldcyberpunk.compat.ItemInteractionResult.PASS_TO_DEFAULT_BLOCK_INTERACTION;
        if (!level.isClientSide()) {
            level.setBlock(pos, state.setValue(fits, true), Block.UPDATE_ALL);
            if (!player.isCreative())
                stack.shrink(1);
        }
        return com.sablednah.cityworldcyberpunk.compat.ItemInteractionResult.sidedSuccess(level.isClientSide());
    }

    /** Sneaking, with an empty hand: a rat comes out of the cage. */
    protected InteractionResult useWithoutItem(BlockState state, Level level, BlockPos pos, Player player, BlockHitResult hit) {
        if (!player.isShiftKeyDown())
            return InteractionResult.PASS;
        if (level.isClientSide())
            return InteractionResult.sidedSuccess(level.isClientSide());
        List<BlockPos> cage = cells(level, pos, 256);
        RatEntity nearest = null;
        for (RatEntity rat : level.getEntitiesOfClass(RatEntity.class, new AABB(pos).inflate(24), RatEntity::isCaged))
            if (cage.contains(rat.cage()) && (nearest == null || rat.distanceToSqr(player) < nearest.distanceToSqr(player)))
                nearest = rat;
        if (nearest == null)
            return InteractionResult.PASS;
        nearest.setCage(null);
        if (nearest.isOwnedBy(player) && RatEntity.perchedOn(player) == null)
            nearest.perchOn(player);
        else
            nearest.moveTo(player.getX(), player.getY(), player.getZ(), player.getYRot(), 0);
        return InteractionResult.sidedSuccess(level.isClientSide());
    }

    /** Every cell of the cage this cell belongs to: the cage blocks joined to it face to face, up to {@code most}. */
    public static List<BlockPos> cells(BlockGetter level, BlockPos start, int most) {
        List<BlockPos> out = new ArrayList<>();
        if (start == null || !(level.getBlockState(start).getBlock() instanceof RatCageBlock))
            return out;
        Set<BlockPos> seen = new HashSet<>();
        ArrayDeque<BlockPos> open = new ArrayDeque<>();
        open.add(start.immutable());
        seen.add(start.immutable());
        while (!open.isEmpty() && out.size() < most) {
            BlockPos at = open.poll();
            out.add(at);
            for (Direction d : Direction.values()) {
                BlockPos next = at.relative(d);
                if (seen.add(next) && level.getBlockState(next).getBlock() instanceof RatCageBlock)
                    open.add(next);
            }
        }
        return out;
    }

    // 1.20.1: one use() for a block, with or without an item (compat/ItemInteractionResult)
    @Override
    public net.minecraft.world.InteractionResult use(net.minecraft.world.level.block.state.BlockState state,
            net.minecraft.world.level.Level level, net.minecraft.core.BlockPos pos, net.minecraft.world.entity.player.Player player,
            net.minecraft.world.InteractionHand hand, net.minecraft.world.phys.BlockHitResult hit) {
        com.sablednah.cityworldcyberpunk.compat.ItemInteractionResult withItem = useItemOn(player.getItemInHand(hand), state, level, pos,
                player, hand, hit);
        if (withItem != com.sablednah.cityworldcyberpunk.compat.ItemInteractionResult.PASS_TO_DEFAULT_BLOCK_INTERACTION)
            return withItem.result();
        return hand == net.minecraft.world.InteractionHand.MAIN_HAND ? useWithoutItem(state, level, pos, player, hit)
                : net.minecraft.world.InteractionResult.PASS;
    }
}
