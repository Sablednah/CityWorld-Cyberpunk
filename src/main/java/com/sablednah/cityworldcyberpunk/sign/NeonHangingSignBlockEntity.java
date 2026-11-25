package com.sablednah.cityworldcyberpunk.sign;

import net.minecraft.core.BlockPos;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.block.entity.HangingSignBlockEntity;
import net.minecraft.world.level.block.entity.SignText;
import net.minecraft.world.level.block.state.BlockState;

/**
 * A hanging sign whose text starts lit. It stays a {@link HangingSignBlockEntity} (the game opens the hanging-sign
 * editor for that class, and sizes its lines by it) and names its own type through {@link #getType()}, which
 * NeoForge reads everywhere a block entity's type is asked.
 */
public class NeonHangingSignBlockEntity extends HangingSignBlockEntity {

    public NeonHangingSignBlockEntity(BlockPos pos, BlockState state) {
        super(pos, state);
    }

    @Override
    public BlockEntityType<?> getType() {
        return NeonSigns.HANGING_SIGN_ENTITY.get();
    }

    @Override
    protected SignText createDefaultSignText() {
        return NeonSigns.litText(getBlockPos());
    }
}
