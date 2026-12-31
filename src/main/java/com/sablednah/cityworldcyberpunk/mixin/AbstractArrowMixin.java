package com.sablednah.cityworldcyberpunk.mixin;

import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;

import com.llamalad7.mixinextras.injector.ModifyExpressionValue;
import com.sablednah.cityworldcyberpunk.platform.Swimming;

import net.minecraft.world.entity.projectile.arrow.AbstractArrow;

/** A burning arrow goes out in the mod's liquids. */
@Mixin(AbstractArrow.class)
abstract class AbstractArrowMixin {

    @ModifyExpressionValue(method = "tick", at = @At(value = "INVOKE", target = "Lnet/minecraft/world/entity/projectile/arrow/AbstractArrow;isInWaterOrRain()Z"))
    private boolean cyberpunk$out(boolean wet) {
        return wet || Swimming.in((AbstractArrow) (Object) this);
    }
}
