package com.sablednah.cityworldcyberpunk.mixin;

import java.util.HashSet;
import java.util.Set;

import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;

import com.llamalad7.mixinextras.injector.ModifyExpressionValue;
import com.llamalad7.mixinextras.injector.ModifyReturnValue;
import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import com.llamalad7.mixinextras.injector.wrapoperation.WrapOperation;
import com.sablednah.cityworldcyberpunk.platform.Swimming;

import net.minecraft.tags.TagKey;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityFluidInteraction;
import net.minecraft.world.level.material.Fluid;
import net.minecraft.world.level.material.FluidState;

/** The mod's liquids carry a body, and it swims in them (platform/Swimming). */
@Mixin(Entity.class)
abstract class EntityMixin {

    private Entity cyberpunk$self() {
        return (Entity) (Object) this;
    }

    @Shadow
    @Final
    private EntityFluidInteraction fluidInteraction;

    /** (The liquids whose stream carries a body, looked for once a tick: water and lava, and here the mod's.) */
    @ModifyExpressionValue(method = "<clinit>", at = @At(value = "INVOKE", target = "Ljava/util/Set;of(Ljava/lang/Object;Ljava/lang/Object;)Ljava/util/Set;"))
    private static Set<TagKey<Fluid>> cyberpunk$lookFor(Set<TagKey<Fluid>> liquids) {
        Set<TagKey<Fluid>> all = new HashSet<>(liquids);
        all.add(Swimming.CHEMICALS);
        return all;
    }

    @ModifyReturnValue(method = "updateFluidInteraction", at = @At("RETURN"))
    private boolean cyberpunk$push(boolean inLiquid) {
        return Swimming.push(cyberpunk$self(), fluidInteraction) || inLiquid;
    }

    @ModifyExpressionValue(method = "updateSwimming", at = @At(value = "INVOKE", target = "Lnet/minecraft/world/entity/Entity;isInWater()Z"))
    private boolean cyberpunk$swimOn(boolean inWater) {
        return inWater || Swimming.in(cyberpunk$self());
    }

    @ModifyExpressionValue(method = "updateSwimming", at = @At(value = "INVOKE", target = "Lnet/minecraft/world/entity/Entity;isUnderWater()Z"))
    private boolean cyberpunk$startSwimming(boolean under) {
        return under || Swimming.under(cyberpunk$self());
    }

    @WrapOperation(method = "updateSwimming", at = @At(value = "INVOKE", target = "Lnet/minecraft/world/level/material/FluidState;is(Lnet/minecraft/tags/TagKey;)Z"))
    private boolean cyberpunk$startSwimmingAt(FluidState at, TagKey<Fluid> water, Operation<Boolean> is) {
        return is.call(at, water) || at.is(Swimming.CHEMICALS);
    }

    @ModifyReturnValue(method = "isInShallowWater", at = @At("RETURN"))
    private boolean cyberpunk$shallow(boolean shallow) {
        return shallow || Swimming.in(cyberpunk$self()) && !Swimming.under(cyberpunk$self());
    }

    @ModifyReturnValue(method = "isVisuallyCrawling", at = @At("RETURN"))
    private boolean cyberpunk$crawling(boolean crawling) {
        return crawling && !Swimming.in(cyberpunk$self());
    }

    @ModifyReturnValue(method = "canSpawnSprintParticle", at = @At("RETURN"))
    private boolean cyberpunk$sprintDust(boolean dust) {
        return dust && !Swimming.in(cyberpunk$self());
    }
}
