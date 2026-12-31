package com.sablednah.cityworldcyberpunk.platform.client;

import net.fabricmc.fabric.api.client.rendering.v1.BlockRenderLayerMap;
import net.minecraft.client.renderer.chunk.ChunkSectionLayer;
import net.minecraft.world.level.material.Fluid;

/** Which layer of the world a liquid is drawn in. */
public final class ItemBlockRenderTypes {

    private ItemBlockRenderTypes() {
    }

    public static void setRenderLayer(Fluid fluid, ChunkSectionLayer layer) {
        BlockRenderLayerMap.putFluid(fluid, layer);
    }
}
