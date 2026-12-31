package com.sablednah.cityworldcyberpunk.platform.client;

import com.sablednah.cityworldcyberpunk.platform.FluidType;
import com.sablednah.cityworldcyberpunk.platform.ForgeFlowingFluid;

import net.fabricmc.fabric.api.client.render.fluid.v1.FluidRenderHandlerRegistry;
import net.fabricmc.fabric.api.client.render.fluid.v1.SimpleFluidRenderHandler;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.world.level.material.Fluid;

/** Asks each liquid of the mod how it looks ({@link FluidType#initializeClient}), and has it drawn so. */
public final class FluidLooks {

    private FluidLooks() {
    }

    public static void init() {
        for (Fluid fluid : BuiltInRegistries.FLUID)
            if (fluid instanceof ForgeFlowingFluid ours) {
                FluidType type = ours.getFluidType();
                if (!IClientFluidTypeExtensions.LOOKS.containsKey(type))
                    type.initializeClient(look -> IClientFluidTypeExtensions.LOOKS.put(type, look));
                IClientFluidTypeExtensions look = IClientFluidTypeExtensions.LOOKS.get(type);
                FluidRenderHandlerRegistry.INSTANCE.register(fluid,
                        new SimpleFluidRenderHandler(look.getStillTexture(), look.getFlowingTexture(), look.getTintColor()));
            }
    }
}
