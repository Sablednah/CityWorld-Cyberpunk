package com.sablednah.cityworldcyberpunk.block;

import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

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
import net.minecraft.world.level.block.StairBlock;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BooleanProperty;
import net.minecraft.world.level.block.state.properties.Half;
import net.minecraft.world.level.block.state.properties.StairsShape;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

/**
 * Fire escape stairs: grate stairs with a handrail up either side. LEFT and RIGHT are as you climb, so a flight
 * keeps its rails however a structure piece is turned. A straight flight the right way up shows them; a corner or an
 * upside-down stair does not. A player adds or removes one by using a Fire Escape Railing on the stair's side.
 */
public class RailStairBlock extends StairBlock {

    public static final BooleanProperty LEFT = BooleanProperty.create("left");
    public static final BooleanProperty RIGHT = BooleanProperty.create("right");

    private final Map<BlockState, VoxelShape> shapes = new ConcurrentHashMap<>();

    public RailStairBlock(BlockState base, BlockBehaviour.Properties properties) {
        super(base, properties);
        registerDefaultState(defaultBlockState().setValue(LEFT, false).setValue(RIGHT, false));
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        super.createBlockStateDefinition(builder);
        builder.add(LEFT, RIGHT);
    }

    private static boolean railed(BlockState state) {
        return state.getValue(HALF) == Half.BOTTOM && state.getValue(SHAPE) == StairsShape.STRAIGHT
                && (state.getValue(LEFT) || state.getValue(RIGHT));
    }

    /** The rail along one side of a stair that climbs toward {@code facing}: over the low tread, then the high. */
    private static VoxelShape rail(Direction facing, Direction side) {
        boolean up = facing.getAxisDirection() == Direction.AxisDirection.POSITIVE;
        double e0 = side.getAxisDirection() == Direction.AxisDirection.POSITIVE ? 15 : 0, e1 = e0 + 1;
        double l0 = up ? 0 : 8, h0 = up ? 8 : 0;
        return facing.getAxis() == Direction.Axis.X
                ? Shapes.or(Block.box(l0, 0, e0, l0 + 8, 24, e1), Block.box(h0, 0, e0, h0 + 8, 32, e1))
                : Shapes.or(Block.box(e0, 0, l0, e1, 24, l0 + 8), Block.box(e0, 0, h0, e1, 32, h0 + 8));
    }

    @Override
    public VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        VoxelShape stairs = super.getShape(state, level, pos, context);
        if (!railed(state))
            return stairs;
        return shapes.computeIfAbsent(state, s -> {
            Direction facing = s.getValue(FACING);
            VoxelShape out = stairs;
            if (s.getValue(LEFT))
                out = Shapes.or(out, rail(facing, facing.getCounterClockWise()));
            if (s.getValue(RIGHT))
                out = Shapes.or(out, rail(facing, facing.getClockWise()));
            return out;
        });
    }

    @Override
    public BlockState mirror(BlockState state, Mirror mirror) {
        BlockState out = super.mirror(state, mirror);
        return mirror == Mirror.NONE ? out
                : out.setValue(LEFT, state.getValue(RIGHT)).setValue(RIGHT, state.getValue(LEFT));
    }

    protected com.sablednah.cityworldcyberpunk.compat.ItemInteractionResult useItemOn(ItemStack stack, BlockState state, Level level, BlockPos pos, Player player,
            InteractionHand hand, BlockHitResult hit) {
        if (!GrateBlock.isRailing(stack))
            return com.sablednah.cityworldcyberpunk.compat.ItemInteractionResult.PASS_TO_DEFAULT_BLOCK_INTERACTION;
        if (!level.isClientSide()) {
            Direction facing = state.getValue(FACING), left = facing.getCounterClockWise();
            double across = (hit.getLocation().x - pos.getX() - 0.5) * left.getStepX()
                    + (hit.getLocation().z - pos.getZ() - 0.5) * left.getStepZ();
            level.setBlock(pos, state.cycle(across > 0 ? LEFT : RIGHT), Block.UPDATE_ALL);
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
