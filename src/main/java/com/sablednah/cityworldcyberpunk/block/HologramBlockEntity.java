package com.sablednah.cityworldcyberpunk.block;

import com.sablednah.cityworldcyberpunk.HoloBlocks;

import net.minecraft.core.BlockPos;
import net.minecraft.core.HolderLookup;
import net.minecraft.core.component.DataComponentGetter;
import net.minecraft.core.component.DataComponentMap;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.NbtOps;
import net.minecraft.network.protocol.Packet;
import net.minecraft.network.protocol.game.ClientGamePacketListener;
import net.minecraft.network.protocol.game.ClientboundBlockEntityDataPacket;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.storage.ValueInput;
import net.minecraft.world.level.storage.ValueOutput;

import com.mojang.serialization.Codec;
import com.mojang.serialization.DataResult;

/** Which block a hologram shows. Saved as {@code shown}; CityWorld's wrapper writes {@code cityworld_wrapped}. */
public class HologramBlockEntity extends BlockEntity {

    private BlockState shown = Blocks.QUARTZ_BLOCK.defaultBlockState();

    /**
     * 26.3 writes a block state as {@code {id, properties}}; the mod's structure templates (and any block entity
     * saved by an older game) carry {@code {Name, Properties}}, which 26.3's codec refuses, and the hologram fell
     * back to quartz. Read either.
     */
    private static final Codec<BlockState> LEGACY = CompoundTag.CODEC.comapFlatMap(tag -> {
        if (!tag.contains("Name"))
            return DataResult.error(() -> "no Name");
        CompoundTag modern = new CompoundTag();
        modern.putString("id", tag.getStringOr("Name", ""));
        tag.getCompound("Properties").ifPresent(props -> modern.put("properties", props));
        return BlockState.CODEC.parse(NbtOps.INSTANCE, modern);
    }, state -> (CompoundTag) BlockState.CODEC.encodeStart(NbtOps.INSTANCE, state).getOrThrow());
    private static final Codec<BlockState> SHOWN = Codec.withAlternative(BlockState.CODEC, LEGACY);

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
    protected void loadAdditional(ValueInput input) {
        super.loadAdditional(input);
        shown = input.read("shown", SHOWN).or(() -> input.read("cityworld_wrapped", SHOWN))
                .filter(state -> !state.isAir() && !(state.getBlock() instanceof HologramBlock))
                .orElse(Blocks.QUARTZ_BLOCK.defaultBlockState());
    }

    @Override
    protected void saveAdditional(ValueOutput output) {
        super.saveAdditional(output);
        output.store("shown", BlockState.CODEC, shown);
    }

    @Override
    protected void applyImplicitComponents(DataComponentGetter components) {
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
    public void removeComponentsFromTag(ValueOutput output) {
        super.removeComponentsFromTag(output);
        output.discard("shown");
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
