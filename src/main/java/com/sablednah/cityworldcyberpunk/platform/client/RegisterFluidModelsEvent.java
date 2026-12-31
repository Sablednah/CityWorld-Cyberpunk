package com.sablednah.cityworldcyberpunk.platform.client;

import java.util.function.Supplier;

import net.fabricmc.fabric.api.client.render.fluid.v1.FluidRenderingRegistry;
import net.minecraft.client.renderer.block.FluidModel;
import net.minecraft.world.level.material.Fluid;

/** The step at which a liquid is given its pictures and tint. */
public final class RegisterFluidModelsEvent {

    public void register(FluidModel.Unbaked model, Supplier<? extends Fluid> still, Supplier<? extends Fluid> flowing) {
        FluidRenderingRegistry.register(still.get(), flowing.get(), model);
    }
}
