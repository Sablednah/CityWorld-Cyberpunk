package com.sablednah.cityworldcyberpunk.mixin;

import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;

import com.llamalad7.mixinextras.injector.ModifyReturnValue;
import com.sablednah.cityworldcyberpunk.platform.Swimming;

import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.goal.FloatGoal;

/** A creature keeps its head above the mod's liquids. */
@Mixin(FloatGoal.class)
abstract class FloatGoalMixin {

    @Shadow
    @Final
    private Mob mob;

    @ModifyReturnValue(method = "canUse", at = @At("RETURN"))
    private boolean cyberpunk$float(boolean floats) {
        return floats || Swimming.deep(mob);
    }
}
