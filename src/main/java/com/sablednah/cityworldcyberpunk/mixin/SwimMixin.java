package com.sablednah.cityworldcyberpunk.mixin;

import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;

import com.llamalad7.mixinextras.injector.ModifyReturnValue;
import com.sablednah.cityworldcyberpunk.platform.Swimming;

import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.behavior.Swim;

/** The same as FloatGoalMixin, for the creatures that think the newer way (villagers, goats, axolotls). */
@Mixin(Swim.class)
abstract class SwimMixin {

    @ModifyReturnValue(method = "checkExtraStartConditions(Lnet/minecraft/server/level/ServerLevel;Lnet/minecraft/world/entity/Mob;)Z", at = @At("RETURN"))
    private boolean cyberpunk$float(boolean swims, ServerLevel level, Mob mob) {
        return swims || Swimming.deep(mob);
    }
}
