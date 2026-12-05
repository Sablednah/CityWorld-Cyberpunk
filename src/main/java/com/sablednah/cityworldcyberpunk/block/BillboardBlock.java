package com.sablednah.cityworldcyberpunk.block;

import java.util.EnumMap;
import java.util.Map;

import com.mojang.serialization.MapCodec;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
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
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.VoxelShape;

/**
 * A billboard panel: a thin screen against the back of its cell, its picture toward {@code facing}. Panels side by
 * side and one above another, facing the same way, are ONE screen: each finds the rectangle it is part of and draws
 * its own piece of the one picture (client/BillboardRenderer), so any rectangle a player builds or CityWorld lays
 * (a spawn file's row and stack) is a billboard of that size. The picture is an animation picked for the
 * rectangle's shape from those the client has (client/BillboardAds); using a panel steps the screen to the next.
 */
public class BillboardBlock extends HorizontalDirectionalBlock implements EntityBlock {

    public static final MapCodec<BillboardBlock> CODEC = simpleCodec(BillboardBlock::new);
    private static final Map<Direction, VoxelShape> SHAPES = new EnumMap<>(Direction.class);
    static {
        SHAPES.put(Direction.NORTH, Block.box(0, 0, 13, 16, 16, 16));
        SHAPES.put(Direction.EAST, Block.box(0, 0, 0, 3, 16, 16));
        SHAPES.put(Direction.SOUTH, Block.box(0, 0, 0, 16, 16, 3));
        SHAPES.put(Direction.WEST, Block.box(13, 0, 0, 16, 16, 16));
    }

    public BillboardBlock(BlockBehaviour.Properties properties) {
        super(properties);
        registerDefaultState(stateDefinition.any().setValue(FACING, Direction.NORTH));
    }

    @Override
    protected MapCodec<? extends HorizontalDirectionalBlock> codec() {
        return CODEC;
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(FACING);
    }

    @Override
    public BlockState getStateForPlacement(BlockPlaceContext context) {
        Direction face = context.getClickedFace();
        // against a wall it faces out from it; a panel put beside another faces as that one does
        BlockState beside = context.getLevel().getBlockState(context.getClickedPos().relative(face.getOpposite()));
        if (beside.is(this))
            return defaultBlockState().setValue(FACING, beside.getValue(FACING));
        return defaultBlockState().setValue(FACING,
                face.getAxis().isHorizontal() ? face : context.getHorizontalDirection().getOpposite());
    }

    @Override
    protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        return SHAPES.get(state.getValue(FACING));
    }

    @Override
    public BlockEntity newBlockEntity(BlockPos pos, BlockState state) {
        return new BillboardBlockEntity(pos, state);
    }

    /**
     * A book used on a screen gives it a video to play (for a client with a media mod: WATERMeDIA): the book's first
     * page is the address, a URL or a file under the game folder; an empty first page takes the video away.
     */
    @Override
    protected net.minecraft.world.ItemInteractionResult useItemOn(net.minecraft.world.item.ItemStack stack, BlockState state, Level level, BlockPos pos,
            Player player, net.minecraft.world.InteractionHand hand, BlockHitResult hit) {
        String address;
        var writable = stack.get(net.minecraft.core.component.DataComponents.WRITABLE_BOOK_CONTENT);
        var written = stack.get(net.minecraft.core.component.DataComponents.WRITTEN_BOOK_CONTENT);
        if (writable != null)
            address = writable.pages().isEmpty() ? "" : writable.pages().get(0).raw();
        else if (written != null)
            address = written.pages().isEmpty() ? "" : written.pages().get(0).raw().getString();
        else
            return net.minecraft.world.ItemInteractionResult.PASS_TO_DEFAULT_BLOCK_INTERACTION;
        if (!level.isClientSide() && level.getBlockEntity(pos) instanceof BillboardBlockEntity panel) {
            int[] g = panel.group();
            BlockPos origin = pos.relative(state.getValue(FACING).getClockWise(), g[0]).below(g[1]);
            if (level.getBlockEntity(origin) instanceof BillboardBlockEntity first) {
                String line = address.strip();
                first.setVideo(line.length() > 512 ? "" : line);
                player.displayClientMessage(net.minecraft.network.chat.Component.literal(
                        line.isEmpty() ? "This screen plays no video" : "This screen plays " + line), true);
            }
        }
        return net.minecraft.world.ItemInteractionResult.sidedSuccess(level.isClientSide());
    }

    /** The next picture: the screen's choice is kept by its bottom-left panel. */
    @Override
    protected InteractionResult useWithoutItem(BlockState state, Level level, BlockPos pos, Player player, BlockHitResult hit) {
        if (level.isClientSide())
            return InteractionResult.sidedSuccess(level.isClientSide());
        if (level.getBlockEntity(pos) instanceof BillboardBlockEntity panel) {
            int[] g = panel.group();
            BlockPos origin = pos.relative(state.getValue(FACING).getClockWise(), g[0]).below(g[1]);
            if (level.getBlockEntity(origin) instanceof BillboardBlockEntity first)
                first.step(player.isShiftKeyDown() ? -1 : 1);
        }
        return InteractionResult.sidedSuccess(level.isClientSide());
    }
}
