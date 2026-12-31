package com.sablednah.cityworldcyberpunk.mixin;

import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;

import com.llamalad7.mixinextras.injector.ModifyExpressionValue;
import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import com.llamalad7.mixinextras.injector.wrapoperation.WrapOperation;
import com.sablednah.cityworldcyberpunk.entity.RailTrainEntity;
import com.sablednah.cityworldcyberpunk.platform.BoosterRailBlock;

import net.minecraft.world.entity.vehicle.AbstractMinecart;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;

/** What NeoForge asks a cart and a rail, and the game does not. */
@Mixin(AbstractMinecart.class)
abstract class AbstractMinecartMixin {

    /** A cart that takes passengers picks up any animal it meets: a train does not (RailTrainEntity.canBeRidden). */
    @ModifyExpressionValue(method = "tick", at = @At(value = "INVOKE", target = "Lnet/minecraft/world/entity/vehicle/AbstractMinecart;getMinecartType()Lnet/minecraft/world/entity/vehicle/AbstractMinecart$Type;"))
    private AbstractMinecart.Type cyberpunk$picksUp(AbstractMinecart.Type type) {
        return (Object) this instanceof RailTrainEntity train && !train.canBeRidden() ? null : type;
    }

    /** A cart on one of the mod's boosters is sped, held or sent off as on a powered rail. */
    @WrapOperation(method = "moveAlongTrack", at = @At(value = "INVOKE", target = "Lnet/minecraft/world/level/block/state/BlockState;is(Lnet/minecraft/world/level/block/Block;)Z"))
    private boolean cyberpunk$booster(BlockState rail, Block asked, Operation<Boolean> is) {
        return BoosterRailBlock.is(rail, asked, is);
    }
}
