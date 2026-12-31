package com.sablednah.cityworldcyberpunk.mixin.client;

import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;

import com.llamalad7.mixinextras.injector.ModifyExpressionValue;
import com.sablednah.cityworldcyberpunk.platform.Swimming;

import net.minecraft.client.player.LocalPlayer;

/** Sprinting goes on while the player swims in one of the mod's liquids. */
@Mixin(LocalPlayer.class)
abstract class LocalPlayerMixin {

    @ModifyExpressionValue(method = "shouldStopSwimSprinting", at = @At(value = "INVOKE", target = "Lnet/minecraft/client/player/LocalPlayer;isInWater()Z"))
    private boolean cyberpunk$swimOn(boolean inWater) {
        return inWater || Swimming.in((LocalPlayer) (Object) this);
    }
}
