package com.sablednah.cityworldcyberpunk.block;

import java.util.EnumMap;
import java.util.Map;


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
    public VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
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
    protected com.sablednah.cityworldcyberpunk.compat.ItemInteractionResult useItemOn(net.minecraft.world.item.ItemStack stack, BlockState state, Level level, BlockPos pos,
            Player player, net.minecraft.world.InteractionHand hand, BlockHitResult hit) {
        String address;
        // (1.20.1: a book's pages are its tag's "pages", plain text in a book and quill, a text component's JSON in a
        // signed book)
        var pages = stack.getTag() == null ? null : stack.getTag().getList("pages", net.minecraft.nbt.Tag.TAG_STRING);
        if (stack.is(net.minecraft.world.item.Items.WRITABLE_BOOK))
            address = pages == null || pages.isEmpty() ? "" : pages.getString(0);
        else if (stack.is(net.minecraft.world.item.Items.WRITTEN_BOOK)) {
            String first = pages == null || pages.isEmpty() ? "" : pages.getString(0);
            net.minecraft.network.chat.Component page = null;
            try {
                page = net.minecraft.network.chat.Component.Serializer.fromJson(first);
            } catch (RuntimeException notJson) {
            }
            address = page == null ? first : page.getString();
        } else
            return com.sablednah.cityworldcyberpunk.compat.ItemInteractionResult.PASS_TO_DEFAULT_BLOCK_INTERACTION;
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
        return com.sablednah.cityworldcyberpunk.compat.ItemInteractionResult.sidedSuccess(level.isClientSide());
    }

    /** The next picture: the screen's choice is kept by its bottom-left panel. */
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
