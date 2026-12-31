package com.sablednah.cityworldcyberpunk.platform.client;

import net.fabricmc.fabric.api.blockrenderlayer.v1.BlockRenderLayerMap;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.world.level.material.Fluid;

/** Which layer of the world a liquid is drawn in. */
public final class ItemBlockRenderTypes {

    private ItemBlockRenderTypes() {
    }

    public static void setRenderLayer(Fluid fluid, RenderType layer) {
        BlockRenderLayerMap.INSTANCE.putFluid(fluid, layer);
    }
}
