package com.sablednah.cityworldcyberpunk.mixin.client;

import org.joml.Vector3f;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

import com.mojang.blaze3d.systems.RenderSystem;
import com.sablednah.cityworldcyberpunk.platform.client.IClientFluidTypeExtensions;

import net.minecraft.client.Camera;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.renderer.FogRenderer;
import net.minecraft.core.BlockPos;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.material.FluidState;

/** The fog round eyes that are in one of the mod's liquids: its colour, and how far one sees (client/ChemicalLooks). */
@Mixin(FogRenderer.class)
abstract class FogRendererMixin {

    @Shadow
    private static float fogRed;
    @Shadow
    private static float fogGreen;
    @Shadow
    private static float fogBlue;

    /** The look of the liquid the camera is in, or null: in none of the mod's. */
    @Unique
    private static IClientFluidTypeExtensions cyberpunk$look(Camera camera, BlockGetter level) {
        BlockPos at = camera.getBlockPosition();
        FluidState liquid = level.getFluidState(at);
        IClientFluidTypeExtensions look = IClientFluidTypeExtensions.of(liquid);
        return look != null && camera.getPosition().y < at.getY() + liquid.getHeight(level, at) ? look : null;
    }

    @Inject(method = "setupColor", at = @At("TAIL"))
    private static void cyberpunk$colour(Camera camera, float partialTick, ClientLevel level, int renderDistance, float darken, CallbackInfo done) {
        IClientFluidTypeExtensions look = cyberpunk$look(camera, level);
        if (look == null)
            return;
        Vector3f colour = look.modifyFogColor(camera, partialTick, level, renderDistance, darken, new Vector3f(fogRed, fogGreen, fogBlue));
        fogRed = colour.x();
        fogGreen = colour.y();
        fogBlue = colour.z();
        RenderSystem.clearColor(fogRed, fogGreen, fogBlue, 0.0F);
    }

    @Inject(method = "setupFog", at = @At("TAIL"))
    private static void cyberpunk$reach(Camera camera, FogRenderer.FogMode mode, float renderDistance, boolean thick, float partialTick,
            CallbackInfo done) {
        IClientFluidTypeExtensions look = cyberpunk$look(camera, camera.getEntity().level());
        if (look != null)
            look.modifyFogRender(camera, mode, renderDistance, partialTick, RenderSystem.getShaderFogStart(), RenderSystem.getShaderFogEnd(),
                    RenderSystem.getShaderFogShape());
    }
}
