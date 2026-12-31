package com.sablednah.cityworldcyberpunk.mixin.client;

import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;

import com.llamalad7.mixinextras.injector.ModifyExpressionValue;
import com.sablednah.cityworldcyberpunk.platform.Swimming;

import net.minecraft.client.player.LocalPlayer;

/** The player's own keys in one of the mod's liquids: a sprint begins, goes on and ends, and sneaking sinks, as in water. */
@Mixin(LocalPlayer.class)
abstract class LocalPlayerMixin {

    @ModifyExpressionValue(method = "aiStep", at = @At(value = "INVOKE", target = "Lnet/minecraft/client/player/LocalPlayer;isInWater()Z"))
    private boolean cyberpunk$in(boolean inWater) {
        return inWater || Swimming.in((LocalPlayer) (Object) this);
    }

    @ModifyExpressionValue(method = "aiStep", at = @At(value = "INVOKE", target = "Lnet/minecraft/client/player/LocalPlayer;isUnderWater()Z"))
    private boolean cyberpunk$under(boolean underWater) {
        return underWater || Swimming.canStart((LocalPlayer) (Object) this);
    }
}
