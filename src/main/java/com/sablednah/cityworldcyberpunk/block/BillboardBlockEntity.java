package com.sablednah.cityworldcyberpunk.block;

import com.sablednah.cityworldcyberpunk.CyberBlockEntities;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.HolderLookup;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.protocol.Packet;
import net.minecraft.network.protocol.game.ClientGamePacketListener;
import net.minecraft.network.protocol.game.ClientboundBlockEntityDataPacket;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.HorizontalDirectionalBlock;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;

/**
 * A billboard panel's place in its screen, worked out from the panels round it and remembered for a second, and
 * (kept by the screen's bottom-left panel only) how far the screen's picture has been stepped on from the one its
 * place picks, and a video's address for a media mod to play.
 */
public class BillboardBlockEntity extends BlockEntity {

    /** The widest and tallest screen: a spawn file's row is at most 24. */
    public static final int MAX_WIDE = 24, MAX_HIGH = 16;
    private int step;
    private String video = "";
    private int[] group;
    private long groupAt = Long.MIN_VALUE;

    public BillboardBlockEntity(BlockPos pos, BlockState state) {
        super(CyberBlockEntities.BILLBOARD.get(), pos, state);
    }

    /** How far this screen's picture is stepped on from the one its place picks (the bottom-left panel's). */
    public int step() {
        return step;
    }

    /** A video's address (a URL, or a file under the game folder), or empty: the bottom-left panel's. */
    public String video() {
        return video;
    }

    public void step(int by) {
        step += by;
        changed();
    }

    public void setVideo(String address) {
        video = address == null ? "" : address;
        changed();
    }

    private void changed() {
        setChanged();
        if (level != null)
            level.sendBlockUpdated(getBlockPos(), getBlockState(), getBlockState(), Block.UPDATE_CLIENTS);
    }

    private boolean same(BlockPos pos, Direction facing) {
        BlockState state = level.getBlockState(pos);
        return state.is(getBlockState().getBlock()) && state.getValue(HorizontalDirectionalBlock.FACING) == facing;
    }

    /**
     * This panel's place in its screen: how many panels stand to its left (as someone looking at the picture sees
     * it) and below it, and the screen's width and height. The row and the column through this panel are counted,
     * which is the whole of it for a rectangle.
     */
    public int[] group() {
        if (level == null)
            return new int[] { 0, 0, 1, 1 };
        long now = level.getGameTime();
        if (group != null && now - groupAt >= 0 && now - groupAt < 20)
            return group;
        Direction facing = getBlockState().getValue(HorizontalDirectionalBlock.FACING), left = facing.getClockWise();
        BlockPos pos = getBlockPos();
        int l = 0, r = 0, d = 0, u = 0;
        while (l + r + 1 < MAX_WIDE && same(pos.relative(left, l + 1), facing))
            l++;
        while (l + r + 1 < MAX_WIDE && same(pos.relative(left, -(r + 1)), facing))
            r++;
        while (d + u + 1 < MAX_HIGH && same(pos.below(d + 1), facing))
            d++;
        while (d + u + 1 < MAX_HIGH && same(pos.above(u + 1), facing))
            u++;
        groupAt = now;
        return group = new int[] { l, d, l + r + 1, d + u + 1 };
    }

    @Override
    protected void loadAdditional(CompoundTag input, HolderLookup.Provider registries) {
        super.loadAdditional(input, registries);
        step = input.getInt("step"); // (a key that is not there reads as 0 and as "", the defaults)
        video = input.getString("video");
    }

    @Override
    protected void saveAdditional(CompoundTag output, HolderLookup.Provider registries) {
        super.saveAdditional(output, registries);
        if (step != 0)
            output.putInt("step", step);
        if (!video.isEmpty())
            output.putString("video", video);
    }

    @Override
    public CompoundTag getUpdateTag(HolderLookup.Provider registries) {
        return saveCustomOnly(registries);
    }

    @Override
    public Packet<ClientGamePacketListener> getUpdatePacket() {
        return ClientboundBlockEntityDataPacket.create(this);
    }
}
