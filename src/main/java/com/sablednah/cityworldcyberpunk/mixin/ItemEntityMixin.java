package com.sablednah.cityworldcyberpunk.mixin;

import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;

import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import com.llamalad7.mixinextras.injector.wrapoperation.WrapOperation;
import com.sablednah.cityworldcyberpunk.platform.Swimming;

import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.phys.Vec3;

/** What is thrown into one of the mod's liquids floats, as on water. */
@Mixin(ItemEntity.class)
abstract class ItemEntityMixin {

    @WrapOperation(method = "tick", at = @At(value = "INVOKE", target = "Lnet/minecraft/world/entity/item/ItemEntity;applyGravity()V"))
    private void cyberpunk$float(ItemEntity item, Operation<Void> fall) {
        if (Swimming.depth(item) > 0.1) {
            Vec3 going = item.getDeltaMovement();
            item.setDeltaMovement(going.x * 0.99, going.y + (going.y < 0.06 ? 5.0E-4 : 0), going.z * 0.99);
        } else
            fall.call(item);
    }
}
