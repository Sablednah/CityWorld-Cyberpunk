package com.sablednah.cityworldcyberpunk;

import com.sablednah.cityworldcyberpunk.client.CableRenderer;

import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.common.Mod;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;

/** The client half: renderers. */
@Mod(value = CyberpunkMod.MODID, dist = Dist.CLIENT)
public class CyberpunkClient {

    public CyberpunkClient(IEventBus modEventBus) {
        modEventBus.addListener(EntityRenderersEvent.RegisterRenderers.class,
                event -> event.registerBlockEntityRenderer(CyberBlockEntities.CABLE.get(), context -> new CableRenderer()));
    }
}
