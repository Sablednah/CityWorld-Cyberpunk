package com.sablednah.cityworldcyberpunk.sign;

import net.minecraft.core.BlockPos;
import net.minecraft.world.level.block.entity.SignBlockEntity;
import net.minecraft.world.level.block.entity.SignText;
import net.minecraft.world.level.block.state.BlockState;

/** A sign whose text starts lit, in a neon colour (CityWorld's text lands on it and keeps both). */
public class NeonSignBlockEntity extends SignBlockEntity {

    public NeonSignBlockEntity(BlockPos pos, BlockState state) {
        super(NeonSigns.SIGN_ENTITY.get(), pos, state);
    }

    @Override
    protected SignText createDefaultSignText() {
        return NeonSigns.litText(getBlockPos());
    }
}
