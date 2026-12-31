package com.sablednah.cityworldcyberpunk.mixin;

import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;

import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import com.llamalad7.mixinextras.injector.wrapoperation.WrapOperation;
import com.sablednah.cityworldcyberpunk.platform.BoosterRailBlock;

import net.minecraft.world.entity.vehicle.minecart.AbstractMinecart;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;

/** Which way a cart that stands against a block on one of the mod's boosters is sent off. */
@Mixin(AbstractMinecart.class)
abstract class AbstractMinecartMixin {

    @WrapOperation(method = "getRedstoneDirection", at = @At(value = "INVOKE", target = "Lnet/minecraft/world/level/block/state/BlockState;is(Lnet/minecraft/world/level/block/Block;)Z"))
    private boolean cyberpunk$booster(BlockState rail, Block asked, Operation<Boolean> is) {
        return BoosterRailBlock.is(rail, asked, is);
    }
}
