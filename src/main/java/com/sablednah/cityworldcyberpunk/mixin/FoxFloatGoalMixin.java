package com.sablednah.cityworldcyberpunk.mixin;

import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;

import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import com.llamalad7.mixinextras.injector.wrapoperation.WrapOperation;
import com.sablednah.cityworldcyberpunk.platform.Swimming;

import net.minecraft.world.entity.animal.fox.Fox;

/** The same as FloatGoalMixin, for a fox, which has its own. */
@Mixin(targets = "net.minecraft.world.entity.animal.fox.Fox$FoxFloatGoal")
abstract class FoxFloatGoalMixin {

    @WrapOperation(method = "canUse", at = @At(value = "INVOKE", target = "Lnet/minecraft/world/entity/animal/fox/Fox;isInLava()Z"))
    private boolean cyberpunk$float(Fox fox, Operation<Boolean> inLava) {
        return inLava.call(fox) || Swimming.depth(fox) > 0.25;
    }
}
