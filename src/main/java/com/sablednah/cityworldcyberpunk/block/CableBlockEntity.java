package com.sablednah.cityworldcyberpunk.block;

import com.sablednah.cityworldcyberpunk.CyberBlockEntities;

import net.minecraft.core.BlockPos;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.protocol.Packet;
import net.minecraft.network.protocol.game.ClientGamePacketListener;
import net.minecraft.network.protocol.game.ClientboundBlockEntityDataPacket;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;

/**
 * A cable bracket's one fact: where the other end is ({@code cityworld_span}, dx dy dz from here, written by
 * CityWorld's {@code "run": "span"}), or nothing for a bracket at the far end or one standing alone. Sent to the
 * client with the chunk, where the renderer draws the cable.
 */
public class CableBlockEntity extends BlockEntity {

    public static final String SPAN = "cityworld_span", SPANS = "cityworld_spans";
    private int[] span;
    /** Every wire from this bracket, three ints (dx, dy, dz) each; CityWorld's {@code fan} writes several. */
    private int[] spans;

    public CableBlockEntity(BlockPos pos, BlockState state) {
        super(CyberBlockEntities.CABLE.get(), pos, state);
    }

    /** The offset to the far bracket, or null. */
    public int[] span() {
        return span;
    }

    /** Every wire's far end, three ints each, or null: {@code cityworld_spans}, else the one {@code cityworld_span}. */
    public int[] spans() {
        return spans != null ? spans : span;
    }

    public void setSpan(int[] span) {
        this.span = span == null || span.length != 3 ? null : span.clone();
        this.spans = null;
        setChanged();
    }

    /** One more wire from this bracket to the bracket at that offset (a player's spool: block/CableSpoolItem). */
    public void addSpan(int dx, int dy, int dz) {
        int[] have = spans();
        int[] all = have == null ? new int[3] : java.util.Arrays.copyOf(have, have.length + 3);
        all[all.length - 3] = dx;
        all[all.length - 2] = dy;
        all[all.length - 1] = dz;
        if (all.length == 3) {
            span = all;
            spans = null;
        } else {
            span = null;
            spans = all;
        }
        changed();
    }

    /** No wires from this bracket any more. */
    public void clearSpans() {
        span = null;
        spans = null;
        changed();
    }

    private void changed() {
        setChanged();
        if (level != null)
            level.sendBlockUpdated(getBlockPos(), getBlockState(), getBlockState(), net.minecraft.world.level.block.Block.UPDATE_CLIENTS);
    }

    @Override
    public void load(CompoundTag input) {
        super.load(input);
        // (1.21.1: a key that is not there reads as an empty array, which the lengths below turn away as well)
        int[] one = input.getIntArray(SPAN), all = input.getIntArray(SPANS);
        span = one.length == 3 ? one : null;
        spans = all.length >= 3 && all.length % 3 == 0 ? all : null;
    }

    @Override
    protected void saveAdditional(CompoundTag output) {
        super.saveAdditional(output);
        if (span != null)
            output.putIntArray(SPAN, span);
        if (spans != null)
            output.putIntArray(SPANS, spans);
    }

    @Override
    public CompoundTag getUpdateTag() {
        return saveWithoutMetadata();
    }

    @Override
    public Packet<ClientGamePacketListener> getUpdatePacket() {
        return ClientboundBlockEntityDataPacket.create(this);
    }

    /** The box the cable can be seen in: both ends and the sag below them. */
    public AABB renderBox() {
        BlockPos pos = getBlockPos();
        int[] all = spans();
        AABB box = new AABB(pos);
        if (all == null)
            return box;
        for (int i = 0; i + 2 < all.length; i += 3)
            box = box.minmax(new AABB(pos.offset(all[i], all[i + 1], all[i + 2])));
        return box.inflate(1, 3, 1);
    }

    /** 1.20.1: what a renderer may draw of this block entity, for the game to cull by (client/CableRenderer). */
    @Override
    public net.minecraft.world.phys.AABB getRenderBoundingBox() {
        return renderBox();
    }
}
