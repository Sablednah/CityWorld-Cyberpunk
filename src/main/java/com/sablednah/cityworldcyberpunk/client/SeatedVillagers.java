package com.sablednah.cityworldcyberpunk.client;

import com.sablednah.cityworldcyberpunk.CyberpunkMod;
import com.sablednah.cityworldcyberpunk.entity.HoverCarEntity;

import net.fabricmc.fabric.api.client.rendering.v1.RenderStateDataKey;
import net.minecraft.client.renderer.entity.VillagerRenderer;
import net.minecraft.client.renderer.entity.state.VillagerRenderState;
import net.minecraft.world.entity.npc.villager.Villager;
import com.sablednah.cityworldcyberpunk.platform.client.RegisterRenderStateModifiersEvent;

/**
 * Which villagers are to be drawn sitting: the ones in a hover car. A mark on the villager's render state, which the
 * model reads as it poses itself (mixin/VillagerModelMixin).
 */
public final class SeatedVillagers {

    private SeatedVillagers() {
    }

    public static final RenderStateDataKey<Boolean> SEATED = RenderStateDataKey.create(() -> CyberpunkMod.MODID + ":seated");

    public static void register(RegisterRenderStateModifiersEvent event) {
        event.<Villager, VillagerRenderState>registerEntityModifier(VillagerRenderer.class,
                (villager, state) -> state.setData(SEATED,
                        villager.getVehicle() instanceof HoverCarEntity ? Boolean.TRUE : null));
    }
}
