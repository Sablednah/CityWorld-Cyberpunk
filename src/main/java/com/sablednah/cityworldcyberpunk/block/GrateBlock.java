package com.sablednah.cityworldcyberpunk.block;

import com.sablednah.cityworldcyberpunk.FireEscapeBlocks;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Mirror;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.BooleanProperty;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

/**
 * A fire escape's landing: a bar grating two pixels thick at the bottom of its cell, with a rail along any of its
 * four edges (a balcony's rail stands on the edge of its floor, not down the middle of the next block). The rails are
 * the block's own state, so a structure piece carries them and nothing has to join up; a player adds or removes one
 * by using a Fire Escape Railing on the grate, near the edge wanted.
 */
public class GrateBlock extends Block {

    public static final BooleanProperty NORTH = BlockStateProperties.NORTH;
    public static final BooleanProperty EAST = BlockStateProperties.EAST;
    public static final BooleanProperty SOUTH = BlockStateProperties.SOUTH;
    public static final BooleanProperty WEST = BlockStateProperties.WEST;

    private static final VoxelShape[] OUTLINE = new VoxelShape[16], COLLISION = new VoxelShape[16];

    static {
        for (int i = 0; i < 16; i++) {
            OUTLINE[i] = shape(i, 16);
            COLLISION[i] = shape(i, 24); // as a fence: nobody hops a fire escape's rail
        }
    }

    private static VoxelShape shape(int rails, double top) {
        VoxelShape s = Block.box(0, 0, 0, 16, 2, 16);
        if ((rails & 1) != 0)
            s = Shapes.or(s, Block.box(0, 0, 0, 16, top, 1));
        if ((rails & 2) != 0)
            s = Shapes.or(s, Block.box(15, 0, 0, 16, top, 16));
        if ((rails & 4) != 0)
            s = Shapes.or(s, Block.box(0, 0, 15, 16, top, 16));
        if ((rails & 8) != 0)
            s = Shapes.or(s, Block.box(0, 0, 0, 1, top, 16));
        return s;
    }

    private static int rails(BlockState state) {
        return (state.getValue(NORTH) ? 1 : 0) | (state.getValue(EAST) ? 2 : 0) | (state.getValue(SOUTH) ? 4 : 0)
                | (state.getValue(WEST) ? 8 : 0);
    }

    public static BooleanProperty rail(Direction side) {
        return switch (side) {
            case EAST -> EAST;
            case SOUTH -> SOUTH;
            case WEST -> WEST;
            default -> NORTH;
        };
    }

    public GrateBlock(BlockBehaviour.Properties properties) {
        super(properties);
        registerDefaultState(stateDefinition.any().setValue(NORTH, false).setValue(EAST, false).setValue(SOUTH, false)
                .setValue(WEST, false));
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(NORTH, EAST, SOUTH, WEST);
    }

    @Override
    public VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        return OUTLINE[rails(state)];
    }

    @Override
    public VoxelShape getCollisionShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        return COLLISION[rails(state)];
    }

    @Override
    public BlockState rotate(BlockState state, Rotation rotation) {
        BlockState out = state;
        for (Direction d : Direction.Plane.HORIZONTAL)
            out = out.setValue(rail(rotation.rotate(d)), state.getValue(rail(d)));
        return out;
    }

    @Override
    public BlockState mirror(BlockState state, Mirror mirror) {
        BlockState out = state;
        for (Direction d : Direction.Plane.HORIZONTAL)
            out = out.setValue(rail(mirror.mirror(d)), state.getValue(rail(d)));
        return out;
    }

    /** The side of a block a click fell nearest. */
    static Direction nearestEdge(BlockPos pos, BlockHitResult hit) {
        double x = hit.getLocation().x - pos.getX(), z = hit.getLocation().z - pos.getZ();
        Direction best = Direction.NORTH;
        double least = z;
        if (1 - z < least) {
            least = 1 - z;
            best = Direction.SOUTH;
        }
        if (x < least) {
            least = x;
            best = Direction.WEST;
        }
        if (1 - x < least)
            best = Direction.EAST;
        return best;
    }

    static boolean isRailing(ItemStack stack) {
        return stack.getItem() == FireEscapeBlocks.RAILING.get().asItem();
    }

    protected com.sablednah.cityworldcyberpunk.compat.ItemInteractionResult useItemOn(ItemStack stack, BlockState state, Level level, BlockPos pos, Player player,
            InteractionHand hand, BlockHitResult hit) {
        if (!isRailing(stack))
            return com.sablednah.cityworldcyberpunk.compat.ItemInteractionResult.PASS_TO_DEFAULT_BLOCK_INTERACTION;
        if (!level.isClientSide()) {
            level.setBlock(pos, state.cycle(rail(nearestEdge(pos, hit))), Block.UPDATE_ALL);
            level.playSound(null, pos, SoundEvents.IRON_TRAPDOOR_CLOSE, SoundSource.BLOCKS, 0.6F, 1.2F);
        }
        return com.sablednah.cityworldcyberpunk.compat.ItemInteractionResult.sidedSuccess(level.isClientSide());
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
        return net.minecraft.world.InteractionResult.PASS;
    }
}
