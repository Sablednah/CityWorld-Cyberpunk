package com.sablednah.cityworldcyberpunk.mixin;

import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;

import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import com.llamalad7.mixinextras.injector.wrapoperation.WrapOperation;
import com.mojang.datafixers.DSL;
import com.mojang.datafixers.types.Type;

import net.minecraft.world.entity.EntityType;

/**
 * An entity type is built with its name, by which the game looks for how to read an older version's; a mod's is not among
 * those, and the game says so as an error each time. One built with no name is not looked for (as Fabric API has it on later
 * versions).
 */
@Mixin(EntityType.Builder.class)
abstract class EntityTypeBuilderMixin {

    @WrapOperation(method = "build", at = @At(value = "INVOKE", target = "Lnet/minecraft/Util;fetchChoiceType(Lcom/mojang/datafixers/DSL$TypeReference;Ljava/lang/String;)Lcom/mojang/datafixers/types/Type;"))
    private Type<?> cyberpunk$noName(DSL.TypeReference kind, String name, Operation<Type<?>> look) {
        return name == null ? null : look.call(kind, name);
    }
}
