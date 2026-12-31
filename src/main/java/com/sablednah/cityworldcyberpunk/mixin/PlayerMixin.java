package com.sablednah.cityworldcyberpunk.mixin;

import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;

import com.llamalad7.mixinextras.injector.ModifyExpressionValue;
import com.sablednah.cityworldcyberpunk.platform.Swimming;

import net.minecraft.world.entity.player.Player;

/** A player with their eyes in one of the mod's liquids is under it: the sounds of that, and swimming on. */
@Mixin(Player.class)
abstract class PlayerMixin {

    @ModifyExpressionValue(method = "updateIsUnderwater", at = @At(value = "INVOKE", target = "Lnet/minecraft/world/entity/player/Player;isEyeInFluid(Lnet/minecraft/tags/TagKey;)Z"))
    private boolean cyberpunk$under(boolean underWater) {
        return underWater || Swimming.under((Player) (Object) this);
    }
}
