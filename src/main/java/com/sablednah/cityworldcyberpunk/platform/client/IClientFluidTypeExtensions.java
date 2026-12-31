package com.sablednah.cityworldcyberpunk.platform.client;

import java.util.IdentityHashMap;
import java.util.Map;

import org.joml.Vector4f;
import org.jspecify.annotations.Nullable;

import com.sablednah.cityworldcyberpunk.platform.BaseFlowingFluid;
import com.sablednah.cityworldcyberpunk.platform.FluidType;

import net.minecraft.client.Camera;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.renderer.fog.FogData;
import net.minecraft.client.renderer.fog.environment.FogEnvironment;
import net.minecraft.resources.Identifier;
import net.minecraft.world.level.material.FluidState;

/** How a liquid looks: its two pictures, their tint, and the fog round whoever has their eyes in it (mixin/client/FogRendererMixin). */
public interface IClientFluidTypeExtensions {

    Map<FluidType, IClientFluidTypeExtensions> LOOKS = new IdentityHashMap<>();

    /** The look of a liquid of the mod, or null: it is another's. */
    static @Nullable IClientFluidTypeExtensions of(FluidState state) {
        return state.getType() instanceof BaseFlowingFluid fluid ? LOOKS.get(fluid.getFluidType()) : null;
    }

    int getTintColor();

    Identifier getStillTexture();

    Identifier getFlowingTexture();

    Vector4f modifyFogColor(Camera camera, float partialTick, ClientLevel level, int renderDistance, float darkenWorldAmount,
            Vector4f fluidFogColor);

    void modifyFogRender(Camera camera, @Nullable FogEnvironment environment, float renderDistance, float partialTick, FogData fog);
}
