package com.sablednah.cityworldcyberpunk.mixin.client;

import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

import com.sablednah.cityworldcyberpunk.platform.client.RegisterRenderStateModifiersEvent;

import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.state.EntityRenderState;
import net.minecraft.world.entity.Entity;

/** An entity has been made ready to be drawn: what the mod notes of it besides (a villager who sits in a hover car). */
@Mixin(EntityRenderer.class)
abstract class EntityRendererMixin {

    @Inject(method = "createRenderState(Lnet/minecraft/world/entity/Entity;F)Lnet/minecraft/client/renderer/entity/state/EntityRenderState;", at = @At("RETURN"))
    private void cyberpunk$note(Entity entity, float partialTick, CallbackInfoReturnable<EntityRenderState> info) {
        RegisterRenderStateModifiersEvent.note((EntityRenderer<?, ?>) (Object) this, entity, info.getReturnValue());
    }
}
