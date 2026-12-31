package com.sablednah.cityworldcyberpunk.mixin;

import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;

import com.llamalad7.mixinextras.injector.ModifyExpressionValue;
import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import com.llamalad7.mixinextras.injector.wrapoperation.WrapOperation;
import com.llamalad7.mixinextras.sugar.Local;
import com.sablednah.cityworldcyberpunk.block.MetalLadderBlock;
import com.sablednah.cityworldcyberpunk.platform.Swimming;

import net.minecraft.tags.FluidTags;
import net.minecraft.tags.TagKey;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.material.Fluid;
import net.minecraft.world.level.material.FluidState;

/** How a living body moves in one of the mod's liquids (as in water with its eyes under, heavier while it stands in it) and up its ladders. */
@Mixin(LivingEntity.class)
abstract class LivingEntityMixin {

    private LivingEntity cyberpunk$self() {
        return (LivingEntity) (Object) this;
    }

    @ModifyExpressionValue(method = "shouldTravelInFluid", at = @At(value = "INVOKE", target = "Lnet/minecraft/world/entity/LivingEntity;isInLiquid()Z"))
    private boolean cyberpunk$travel(boolean inLiquid, @Local(argsOnly = true) FluidState at) {
        return inLiquid || at.is(Swimming.CHEMICALS) && Swimming.in(cyberpunk$self());
    }

    @ModifyExpressionValue(method = "travelInFluid", at = @At(value = "INVOKE", target = "Lnet/minecraft/world/entity/LivingEntity;isInWater()Z"))
    private boolean cyberpunk$travelAsInWater(boolean inWater) {
        return inWater || Swimming.under(cyberpunk$self());
    }

    /** The jump key held in one deeper than any water or lava about: up through it, by the way the game has for lava. */
    private boolean cyberpunk$rises() {
        LivingEntity self = cyberpunk$self();
        double depth = Swimming.depth(self);
        return depth > self.getFluidHeight(FluidTags.WATER) && depth > self.getFluidHeight(FluidTags.LAVA);
    }

    @ModifyExpressionValue(method = "aiStep", at = @At(value = "INVOKE", target = "Lnet/minecraft/world/entity/LivingEntity;isInLava()Z"))
    private boolean cyberpunk$rise(boolean inLava) {
        return inLava || cyberpunk$rises();
    }

    @WrapOperation(method = "aiStep", at = @At(value = "INVOKE", target = "Lnet/minecraft/world/entity/LivingEntity;getFluidHeight(Lnet/minecraft/tags/TagKey;)D"))
    private double cyberpunk$riseFrom(LivingEntity self, TagKey<Fluid> liquid, Operation<Double> height) {
        return height.call(self, cyberpunk$rises() ? Swimming.CHEMICALS : liquid);
    }

    @WrapOperation(method = "aiStep", at = @At(value = "INVOKE", target = "Lnet/minecraft/world/entity/LivingEntity;isInShallowFluid(Lnet/minecraft/tags/TagKey;)Z"))
    private boolean cyberpunk$riseFromShallow(LivingEntity self, TagKey<Fluid> liquid, Operation<Boolean> shallow) {
        return shallow.call(self, cyberpunk$rises() ? Swimming.CHEMICALS : liquid);
    }

    /** (A magma cube has a leap of its own out of lava, and none out of these.) */
    @WrapOperation(method = "aiStep", at = @At(value = "INVOKE", target = "Lnet/minecraft/world/entity/LivingEntity;jumpInLiquid(Lnet/minecraft/tags/TagKey;)V"))
    private void cyberpunk$riseIn(LivingEntity self, TagKey<Fluid> liquid, Operation<Void> jump) {
        jump.call(self, liquid == FluidTags.LAVA && cyberpunk$rises() ? Swimming.CHEMICALS : liquid);
    }

    /** An open trapdoor over the top of a ladder is climbed through: over one of the mod's as over the game's. */
    @WrapOperation(method = "trapdoorUsableAsLadder", at = @At(value = "INVOKE", target = "Lnet/minecraft/world/level/block/state/BlockState;is(Ljava/lang/Object;)Z"))
    private boolean cyberpunk$ladder(BlockState below, Object asked, Operation<Boolean> is) {
        return is.call(below, asked) || asked == Blocks.LADDER && below.getBlock() instanceof MetalLadderBlock;
    }
}
