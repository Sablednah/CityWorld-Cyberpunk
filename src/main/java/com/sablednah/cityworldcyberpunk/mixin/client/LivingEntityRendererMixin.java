package com.sablednah.cityworldcyberpunk.mixin.client;

import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;

import com.llamalad7.mixinextras.injector.ModifyExpressionValue;
import com.llamalad7.mixinextras.sugar.Local;
import com.sablednah.cityworldcyberpunk.platform.Swimming;

import net.minecraft.client.renderer.entity.LivingEntityRenderer;
import net.minecraft.world.entity.LivingEntity;

/** A body that swims in one of the mod's liquids is drawn as one that swims in water. */
@Mixin(LivingEntityRenderer.class)
abstract class LivingEntityRendererMixin {

    @ModifyExpressionValue(method = "extractRenderState(Lnet/minecraft/world/entity/LivingEntity;Lnet/minecraft/client/renderer/entity/state/LivingEntityRenderState;F)V",
            at = @At(value = "INVOKE", target = "Lnet/minecraft/world/entity/LivingEntity;isInWater()Z"))
    private boolean cyberpunk$inWater(boolean inWater, @Local(argsOnly = true) LivingEntity entity) {
        return inWater || Swimming.in(entity);
    }
}
