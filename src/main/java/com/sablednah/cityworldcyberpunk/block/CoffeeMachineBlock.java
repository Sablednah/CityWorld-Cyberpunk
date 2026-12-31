package com.sablednah.cityworldcyberpunk.block;

import java.util.Map;

import org.joml.Vector3f;

import com.sablednah.cityworldcyberpunk.ServerOptions;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.network.chat.Component;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.stats.Stats;
import net.minecraft.util.RandomSource;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.SimpleMenuProvider;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.BrewingStandBlock;
import net.minecraft.world.level.block.HorizontalDirectionalBlock;
import net.minecraft.world.level.block.Mirror;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.entity.BrewingStandBlockEntity;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.EnumProperty;
import net.minecraft.world.level.block.state.properties.IntegerProperty;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.VoxelShape;

/**
 * A coffee machine for a worktop, and in all it does the game's brewing stand (owner, 2026-12-28: "Would be cool is it
 * worked like a brewing stand - but was just looking like a coffee machine"). Its block entity IS the brewing stand's,
 * the game's own type with this block added to it (CyberpunkMod), so brewing, fuel, hoppers and a comparator are the
 * game's code; what is here is the look. Each bottle put in it shows as a mug under one of its three spouts (the
 * stand's own {@code has_bottle_*}), a little steam over it. {@code facing} is the way its front faces.
 */
public class CoffeeMachineBlock extends BrewingStandBlock {

    public static final EnumProperty<Direction> FACING = HorizontalDirectionalBlock.FACING;
    /** A bean-to-cup machine, or one for pods. */
    public static final IntegerProperty STYLE = IntegerProperty.create("style", 0, 1);
    private static final Map<Direction, VoxelShape> SHAPE = Map.of(Direction.NORTH, Block.box(2, 0, 3.5, 14, 14, 15),
            Direction.EAST, Block.box(1, 0, 2, 12.5, 14, 14), Direction.SOUTH, Block.box(2, 0, 1, 14, 14, 12.5),
            Direction.WEST, Block.box(3.5, 0, 2, 15, 14, 14));

    public CoffeeMachineBlock(BlockBehaviour.Properties properties) {
        super(properties);
        registerDefaultState(defaultBlockState().setValue(FACING, Direction.NORTH).setValue(STYLE, 0));
    }


    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        super.createBlockStateDefinition(builder);
        builder.add(FACING, STYLE);
    }

    @Override
    public BlockState getStateForPlacement(BlockPlaceContext context) {
        return defaultBlockState().setValue(FACING, context.getHorizontalDirection().getOpposite());
    }

    protected InteractionResult useWithoutItem(BlockState state, Level level, BlockPos pos, Player player, BlockHitResult hit) {
        // (a plain use opens it, so its look is changed with a sneak; the block entity stays: the block is the same)
        if (player.isSecondaryUseActive() && player.getMainHandItem().isEmpty() && ServerOptions.styleByHand()) {
            if (!level.isClientSide()) {
                level.setBlock(pos, state.cycle(STYLE), Block.UPDATE_ALL);
                level.playSound(null, pos, SoundEvents.ITEM_FRAME_ROTATE_ITEM, SoundSource.BLOCKS, 0.6F, 1.0F);
            }
            return InteractionResult.sidedSuccess(level.isClientSide());
        }
        if (!level.isClientSide() && level.getBlockEntity(pos) instanceof BrewingStandBlockEntity stand) {
            player.openMenu(new SimpleMenuProvider(stand, stand.hasCustomName() ? stand.getDisplayName()
                    : Component.translatable("container.cityworld_citykit.coffee_machine")));
            player.awardStat(Stats.INTERACT_WITH_BREWINGSTAND);
        }
        return InteractionResult.sidedSuccess(level.isClientSide());
    }

    /** 1.20.1: the game has no white smoke yet: a pinch of white dust, which hangs and rises as slowly. */
    private static final DustParticleOptions STEAM = new DustParticleOptions(new Vector3f(0.95F, 0.95F, 0.95F), 0.6F);

    /** A wisp of steam now and then over each mug, and none from a machine nobody is using. */
    @Override
    public void animateTick(BlockState state, Level level, BlockPos pos, RandomSource random) {
        int cup = random.nextInt(HAS_BOTTLE.length);
        if (!state.getValue(HAS_BOTTLE[cup]) || random.nextInt(3) != 0)
            return;
        Direction front = state.getValue(FACING), left = front.getClockWise(); // (the left of whoever stands before it)
        double aside = (1 - cup) * 3.5 / 16, ahead = 2.0 / 16;
        level.addParticle(STEAM, pos.getX() + 0.5 + left.getStepX() * aside + front.getStepX() * ahead,
                pos.getY() + 5.5 / 16, pos.getZ() + 0.5 + left.getStepZ() * aside + front.getStepZ() * ahead, 0.0, 0.01, 0.0);
    }

    @Override
    public VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        return SHAPE.get(state.getValue(FACING));
    }

    @Override
    public BlockState rotate(BlockState state, Rotation rotation) {
        return state.setValue(FACING, rotation.rotate(state.getValue(FACING)));
    }

    @Override
    public BlockState mirror(BlockState state, Mirror mirror) {
        return state.rotate(mirror.getRotation(state.getValue(FACING)));
    }

    // 1.20.1: one use() for a block, with or without an item (compat/ItemInteractionResult)
    @Override
    public net.minecraft.world.InteractionResult use(BlockState state, net.minecraft.world.level.Level level, net.minecraft.core.BlockPos pos,
            net.minecraft.world.entity.player.Player player, net.minecraft.world.InteractionHand hand,
            net.minecraft.world.phys.BlockHitResult hit) {
        return hand == net.minecraft.world.InteractionHand.MAIN_HAND ? useWithoutItem(state, level, pos, player, hit)
                : net.minecraft.world.InteractionResult.PASS;
    }
}
