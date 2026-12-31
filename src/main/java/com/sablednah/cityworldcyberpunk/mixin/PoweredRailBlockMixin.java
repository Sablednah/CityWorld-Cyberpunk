package com.sablednah.cityworldcyberpunk.mixin;

import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;

import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import com.llamalad7.mixinextras.injector.wrapoperation.WrapOperation;
import com.sablednah.cityworldcyberpunk.platform.BoosterRailBlock;

import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.PoweredRailBlock;
import net.minecraft.world.level.block.state.BlockState;

/** A lit booster lights the next one along, whichever of the kinds the two are (the game's own is one). */
@Mixin(PoweredRailBlock.class)
abstract class PoweredRailBlockMixin {

    @WrapOperation(method = "isSameRailWithPower", at = @At(value = "INVOKE", target = "Lnet/minecraft/world/level/block/state/BlockState;is(Ljava/lang/Object;)Z"))
    private boolean cyberpunk$booster(BlockState next, Object me, Operation<Boolean> is) {
        return is.call(next, me) || BoosterRailBlock.boosts(next) && me instanceof Block own && BoosterRailBlock.boosts(own.defaultBlockState());
    }
}
