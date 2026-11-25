package com.sablednah.cityworldcyberpunk.block;

import com.sablednah.cityworldcyberpunk.CyberBlockEntities;

import net.minecraft.core.BlockPos;
import net.minecraft.core.HolderLookup;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.protocol.Packet;
import net.minecraft.network.protocol.game.ClientGamePacketListener;
import net.minecraft.network.protocol.game.ClientboundBlockEntityDataPacket;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.storage.ValueInput;
import net.minecraft.world.level.storage.ValueOutput;
import net.minecraft.world.phys.AABB;

/**
 * A cable bracket's one fact: where the other end is ({@code cityworld_span}, dx dy dz from here, written by
 * CityWorld's {@code "run": "span"}), or nothing for a bracket at the far end or one standing alone. Sent to the
 * client with the chunk, where the renderer draws the cable.
 */
public class CableBlockEntity extends BlockEntity {

    public static final String SPAN = "cityworld_span";
    private int[] span;

    public CableBlockEntity(BlockPos pos, BlockState state) {
        super(CyberBlockEntities.CABLE.get(), pos, state);
    }

    /** The offset to the far bracket, or null. */
    public int[] span() {
        return span;
    }

    public void setSpan(int[] span) {
        this.span = span == null || span.length != 3 ? null : span.clone();
        setChanged();
    }

    @Override
    protected void loadAdditional(ValueInput input) {
        super.loadAdditional(input);
        span = input.getIntArray(SPAN).filter(a -> a.length == 3).orElse(null);
    }

    @Override
    protected void saveAdditional(ValueOutput output) {
        super.saveAdditional(output);
        if (span != null)
            output.putIntArray(SPAN, span);
    }

    @Override
    public CompoundTag getUpdateTag(HolderLookup.Provider registries) {
        return saveCustomOnly(registries);
    }

    @Override
    public Packet<ClientGamePacketListener> getUpdatePacket() {
        return ClientboundBlockEntityDataPacket.create(this);
    }

    /** The box the cable can be seen in: both ends and the sag below them. */
    public AABB renderBox() {
        BlockPos pos = getBlockPos();
        if (span == null)
            return new AABB(pos);
        return new AABB(pos).minmax(new AABB(pos.offset(span[0], span[1], span[2]))).inflate(1, 3, 1);
    }
}
