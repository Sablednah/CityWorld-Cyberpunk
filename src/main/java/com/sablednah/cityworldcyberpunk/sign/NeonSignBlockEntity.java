package com.sablednah.cityworldcyberpunk.sign;

import net.minecraft.core.BlockPos;
import net.minecraft.core.component.DataComponentGetter;
import net.minecraft.core.component.DataComponentMap;
import net.minecraft.world.level.block.entity.SignBlockEntity;
import net.minecraft.world.level.block.state.BlockState;

/** A sign whose text starts lit, in a neon colour (CityWorld's text lands on it and keeps both). */
public class NeonSignBlockEntity extends SignBlockEntity {

    public NeonSignBlockEntity(BlockPos pos, BlockState state) {
        super(NeonSigns.SIGN_ENTITY.get(), pos, state);
        applyImplicitComponents(DataComponentMap.EMPTY); // 26.x (26.3): the lit text it starts with (NeonSigns.lit)
    }

    @Override
    protected void applyImplicitComponents(DataComponentGetter components) {
        super.applyImplicitComponents(NeonSigns.lit(components, getBlockPos()));
    }
}
