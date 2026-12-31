package com.sablednah.cityworldcyberpunk.mixin.client;

import org.joml.Vector4f;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

import com.llamalad7.mixinextras.injector.ModifyReturnValue;
import com.sablednah.cityworldcyberpunk.platform.client.IClientFluidTypeExtensions;

import net.minecraft.client.Camera;
import net.minecraft.client.DeltaTracker;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.renderer.fog.FogData;
import net.minecraft.client.renderer.fog.FogRenderer;
import net.minecraft.core.BlockPos;
import net.minecraft.world.level.material.FluidState;

/** The fog round eyes that are in one of the mod's liquids: its colour, and how far one sees (client/ChemicalLooks). */
@Mixin(FogRenderer.class)
abstract class FogRendererMixin {

    /** The look of the liquid the camera is in, or null: in none of the mod's. */
    @Unique
    private static IClientFluidTypeExtensions cyberpunk$look(Camera camera, ClientLevel level) {
        BlockPos at = camera.blockPosition();
        FluidState liquid = level.getFluidState(at);
        IClientFluidTypeExtensions look = IClientFluidTypeExtensions.of(liquid);
        return look != null && camera.position().y < at.getY() + liquid.getHeight(level, at) ? look : null;
    }

    @Inject(method = "computeFogColor", at = @At("RETURN"))
    private void cyberpunk$colour(Camera camera, float partialTick, ClientLevel level, int renderDistance, float darken, Vector4f colour,
            CallbackInfo ci) {
        IClientFluidTypeExtensions look = cyberpunk$look(camera, level);
        if (look != null)
            look.modifyFogColor(camera, partialTick, level, renderDistance, darken, colour);
    }

    @ModifyReturnValue(method = "setupFog", at = @At("RETURN"))
    private FogData cyberpunk$reach(FogData fog, Camera camera, int renderDistance, DeltaTracker time, float darken, ClientLevel level) {
        IClientFluidTypeExtensions look = cyberpunk$look(camera, level);
        if (look != null)
            look.modifyFogRender(camera, null, renderDistance * 16, time.getGameTimeDeltaPartialTick(false), fog);
        return fog;
    }
}
