package com.sablednah.cityworldcyberpunk.block;

import com.sablednah.cityworldcyberpunk.HoloBlocks;

import net.minecraft.core.BlockPos;
import net.minecraft.core.HolderLookup;
import net.minecraft.core.component.DataComponentMap;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.protocol.Packet;
import net.minecraft.network.protocol.game.ClientGamePacketListener;
import net.minecraft.network.protocol.game.ClientboundBlockEntityDataPacket;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;

/** Which block a hologram shows. Saved as {@code shown}; CityWorld's wrapper writes {@code cityworld_wrapped}. */
public class HologramBlockEntity extends BlockEntity {

    private BlockState shown = Blocks.QUARTZ_BLOCK.defaultBlockState();

    public HologramBlockEntity(BlockPos pos, BlockState state) {
        super(HoloBlocks.ENTITY.get(), pos, state);
    }

    public BlockState shown() {
        return shown;
    }

    public void show(BlockState state) {
        shown = state == null || state.isAir() || state.getBlock() instanceof HologramBlock
                ? Blocks.QUARTZ_BLOCK.defaultBlockState() : state;
        setChanged();
        if (level != null)
            level.sendBlockUpdated(getBlockPos(), getBlockState(), getBlockState(), Block.UPDATE_CLIENTS);
    }

    @Override
    protected void loadAdditional(CompoundTag input, HolderLookup.Provider registries) {
        super.loadAdditional(input, registries);
        shown = read(input, "shown").or(() -> read(input, "cityworld_wrapped"))
                .filter(state -> !state.isAir() && !(state.getBlock() instanceof HologramBlock))
                .orElse(Blocks.QUARTZ_BLOCK.defaultBlockState());
    }

    /** A block state under a key, or nothing where the key is absent or what is there is no block state. */
    private static java.util.Optional<BlockState> read(CompoundTag input, String key) {
        return input.contains(key) ? BlockState.CODEC.parse(net.minecraft.nbt.NbtOps.INSTANCE, input.get(key)).result()
                : java.util.Optional.empty();
    }

    @Override
    protected void saveAdditional(CompoundTag output, HolderLookup.Provider registries) {
        super.saveAdditional(output, registries);
        BlockState.CODEC.encodeStart(net.minecraft.nbt.NbtOps.INSTANCE, shown).result().ifPresent(tag -> output.put("shown", tag));
    }

    @Override
    protected void applyImplicitComponents(BlockEntity.DataComponentInput components) {
        super.applyImplicitComponents(components);
        BlockState state = components.get(HoloBlocks.SHOWN.get());
        if (state != null)
            shown = state;
    }

    @Override
    protected void collectImplicitComponents(DataComponentMap.Builder components) {
        super.collectImplicitComponents(components);
        components.set(HoloBlocks.SHOWN.get(), shown);
    }

    @Override
    public void removeComponentsFromTag(CompoundTag output) {
        super.removeComponentsFromTag(output);
        output.remove("shown");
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
