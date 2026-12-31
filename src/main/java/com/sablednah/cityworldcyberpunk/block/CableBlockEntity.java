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

    public static final String SPAN = "cityworld_span", SPANS = "cityworld_spans", BROKEN = "cityworld_broken";
    private int[] span;
    /** Every wire from this bracket, three ints (dx, dy, dz) each; CityWorld's {@code fan} writes several. */
    private int[] spans;
    /** Which of the wires have parted, one int each: 0 whole, else how far along, in hundredths (CityWorld 8.2, in a ruin). */
    private int[] broken;
    /** Clear air under this bracket and under each far one, looked at now and then by the client that draws them. */
    private int[] rooms;
    private long roomsAt = Long.MIN_VALUE;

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

    /** Where the wire parted, in hundredths of its length from this bracket, or 0: it still hangs. */
    public int brokenAt(int wire) {
        return broken == null || wire >= broken.length ? 0 : broken[wire];
    }

    public boolean anyBroken() {
        if (broken != null)
            for (int b : broken)
                if (b != 0)
                    return true;
        return false;
    }

    /** Clear air under this bracket (wire -1) or under the far end of a wire. */
    public int room(int wire) {
        int[] all = spans();
        if (level == null || all == null)
            return 0;
        long now = level.getGameTime();
        if (rooms == null || rooms.length != 1 + all.length / 3 || now - roomsAt > 100 || now < roomsAt) {
            int[] seen = new int[1 + all.length / 3];
            seen[0] = CableBreak.room(level, getBlockPos());
            for (int i = 0; i * 3 + 2 < all.length; i++)
                seen[1 + i] = CableBreak.room(level, getBlockPos().offset(all[i * 3], all[i * 3 + 1], all[i * 3 + 2]));
            rooms = seen;
            roomsAt = now;
        }
        return rooms[1 + wire];
    }

    public void setSpan(int[] span) {
        this.span = span == null || span.length != 3 ? null : span.clone();
        this.spans = null;
        this.broken = null;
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
        broken = null;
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
        // (a key that is not there answers an empty list)
        int[] one = input.getIntArray(SPAN), all = input.getIntArray(SPANS), parted = input.getIntArray(BROKEN);
        span = one.length == 3 ? one : null;
        spans = all.length >= 3 && all.length % 3 == 0 ? all : null;
        broken = parted.length == 0 ? null : parted;
        rooms = null;
    }

    @Override
    protected void saveAdditional(CompoundTag output) {
        super.saveAdditional(output);
        if (span != null)
            output.putIntArray(SPAN, span);
        if (spans != null)
            output.putIntArray(SPANS, spans);
        if (broken != null)
            output.putIntArray(BROKEN, broken);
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
        // (a broken one's ends hang well below both)
        return anyBroken() ? box.inflate(1, 3, 1).expandTowards(0, -8, 0) : box.inflate(1, 3, 1);
    }

    /** 1.20.1: what a renderer may draw of this block entity, for the game to cull by (client/CableRenderer). */
    @Override
    public net.minecraft.world.phys.AABB getRenderBoundingBox() {
        return renderBox();
    }
}
