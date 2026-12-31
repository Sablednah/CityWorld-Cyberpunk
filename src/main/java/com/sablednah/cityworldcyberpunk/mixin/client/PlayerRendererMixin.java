package com.sablednah.cityworldcyberpunk.mixin.client;

import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;

import com.llamalad7.mixinextras.injector.ModifyExpressionValue;
import com.llamalad7.mixinextras.sugar.Local;
import com.sablednah.cityworldcyberpunk.platform.Swimming;

import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.client.renderer.entity.player.PlayerRenderer;

/** A player who swims in one of the mod's liquids is drawn as one who swims in water. */
@Mixin(PlayerRenderer.class)
abstract class PlayerRendererMixin {

    @ModifyExpressionValue(method = "setupRotations(Lnet/minecraft/client/player/AbstractClientPlayer;Lcom/mojang/blaze3d/vertex/PoseStack;FFFF)V",
            at = @At(value = "INVOKE", target = "Lnet/minecraft/client/player/AbstractClientPlayer;isInWater()Z"))
    private boolean cyberpunk$inWater(boolean inWater, @Local(argsOnly = true) AbstractClientPlayer player) {
        return inWater || Swimming.in(player);
    }
}
