package com.sablednah.cityworldcyberpunk.mixin;

import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;

import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import com.llamalad7.mixinextras.injector.wrapoperation.WrapOperation;
import com.sablednah.cityworldcyberpunk.platform.BoosterRailBlock;

import net.minecraft.world.entity.vehicle.minecart.NewMinecartBehavior;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;

/** The same for the minecarts of the "minecart improvements" experiment. */
@Mixin(NewMinecartBehavior.class)
abstract class BoosterRailNewMixin {

    @WrapOperation(method = { "calculateHaltTrackSpeed", "calculateBoostTrackSpeed" }, at = @At(value = "INVOKE", target = "Lnet/minecraft/world/level/block/state/BlockState;is(Lnet/minecraft/world/level/block/Block;)Z"))
    private boolean cyberpunk$booster(BlockState rail, Block asked, Operation<Boolean> is) {
        return BoosterRailBlock.is(rail, asked, is);
    }
}
