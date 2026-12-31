package com.sablednah.cityworldcyberpunk.platform.client;

import java.util.IdentityHashMap;
import java.util.Map;

import org.joml.Vector3f;
import org.jetbrains.annotations.Nullable;

import com.mojang.blaze3d.shaders.FogShape;
import com.sablednah.cityworldcyberpunk.platform.ForgeFlowingFluid;
import com.sablednah.cityworldcyberpunk.platform.FluidType;

import net.minecraft.client.Camera;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.renderer.FogRenderer;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.level.material.FluidState;

/** How a liquid looks: its two pictures, their tint, and the fog round whoever has their eyes in it (mixin/client/FogRendererMixin). */
public interface IClientFluidTypeExtensions {

    Map<FluidType, IClientFluidTypeExtensions> LOOKS = new IdentityHashMap<>();

    /** The look of a liquid of the mod, or null: it is another's. */
    static @Nullable IClientFluidTypeExtensions of(FluidState state) {
        return state.getType() instanceof ForgeFlowingFluid fluid ? LOOKS.get(fluid.getFluidType()) : null;
    }

    int getTintColor();

    ResourceLocation getStillTexture();

    ResourceLocation getFlowingTexture();

    Vector3f modifyFogColor(Camera camera, float partialTick, ClientLevel level, int renderDistance, float darkenWorldAmount,
            Vector3f fluidFogColor);

    void modifyFogRender(Camera camera, FogRenderer.FogMode mode, float renderDistance, float partialTick, float nearDistance, float farDistance,
            FogShape shape);
}
