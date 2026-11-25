package com.sablednah.cityworldcyberpunk;

import com.sablednah.cityworldcyberpunk.client.CableRenderer;
import com.sablednah.cityworldcyberpunk.client.NeonSignRenderers;
import com.sablednah.cityworldcyberpunk.sign.NeonSigns;

import net.minecraft.client.renderer.Sheets;
import net.neoforged.fml.event.lifecycle.FMLClientSetupEvent;

import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.common.Mod;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;

/** The client half: renderers, and the signs' place on the sign sheet. */
@Mod(value = CyberpunkMod.MODID, dist = Dist.CLIENT)
public class CyberpunkClient {

    public CyberpunkClient(IEventBus modEventBus) {
        modEventBus.addListener(EntityRenderersEvent.RegisterRenderers.class, event -> {
            event.registerBlockEntityRenderer(CyberBlockEntities.CABLE.get(), context -> new CableRenderer());
            event.registerBlockEntityRenderer(NeonSigns.SIGN_ENTITY.get(), NeonSignRenderers.Standing::new);
            event.registerBlockEntityRenderer(NeonSigns.HANGING_SIGN_ENTITY.get(), NeonSignRenderers.Hanging::new);
        });
        // the signs' textures (entity/signs/neon, entity/signs/hanging/neon) join the sign sheet
        modEventBus.addListener(FMLClientSetupEvent.class, event -> event.enqueueWork(() -> Sheets.addWoodType(NeonSigns.NEON)));
    }
}
