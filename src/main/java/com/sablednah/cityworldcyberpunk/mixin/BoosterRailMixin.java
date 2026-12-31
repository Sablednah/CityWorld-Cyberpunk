package com.sablednah.cityworldcyberpunk.mixin;

import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;

import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import com.llamalad7.mixinextras.injector.wrapoperation.WrapOperation;
import com.sablednah.cityworldcyberpunk.platform.BoosterRailBlock;

import net.minecraft.world.entity.vehicle.minecart.OldMinecartBehavior;
import net.minecraft.world.level.block.state.BlockState;

/** A cart on one of the mod's boosters is sped or held as on a powered rail: the game's usual minecarts. */
@Mixin(OldMinecartBehavior.class)
abstract class BoosterRailMixin {

    @WrapOperation(method = "moveAlongTrack", at = @At(value = "INVOKE", target = "Lnet/minecraft/world/level/block/state/BlockState;is(Ljava/lang/Object;)Z"))
    private boolean cyberpunk$booster(BlockState rail, Object asked, Operation<Boolean> is) {
        return BoosterRailBlock.is(rail, asked, is);
    }
}
