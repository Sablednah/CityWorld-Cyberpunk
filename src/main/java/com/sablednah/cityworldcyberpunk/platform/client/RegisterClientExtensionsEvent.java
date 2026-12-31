package com.sablednah.cityworldcyberpunk.platform.client;

import com.sablednah.cityworldcyberpunk.platform.FluidType;

/** The step at which a liquid is given the fog round whoever is in it. */
public final class RegisterClientExtensionsEvent {

    public void registerFluidType(IClientFluidTypeExtensions look, FluidType type) {
        IClientFluidTypeExtensions.LOOKS.put(type, look);
    }
}
