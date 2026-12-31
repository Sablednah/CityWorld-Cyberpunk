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
import net.minecraft.world.level.material.FluidState;

/** The fog round whoever has their eyes in a liquid (mixin/client/FogRendererMixin); its pictures and tint are a model of its own. */
public interface IClientFluidTypeExtensions {

    Map<FluidType, IClientFluidTypeExtensions> LOOKS = new IdentityHashMap<>();

    /** The look of a liquid of the mod, or null: it is another's. */
    static @Nullable IClientFluidTypeExtensions of(FluidState state) {
        return state.getType() instanceof BaseFlowingFluid fluid ? LOOKS.get(fluid.getFluidType()) : null;
    }

    void modifyFogColor(Camera camera, float partialTick, ClientLevel level, int renderDistance, float darkenWorldAmount,
            Vector4f fluidFogColor);

    void modifyFogRender(Camera camera, @Nullable FogEnvironment environment, float renderDistance, float partialTick, FogData fog);
}
