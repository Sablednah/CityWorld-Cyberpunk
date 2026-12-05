package com.sablednah.cityworldcyberpunk.client;

import com.sablednah.cityworldcyberpunk.CyberEntities;
import com.sablednah.cityworldcyberpunk.CyberpunkMod;
import com.sablednah.cityworldcyberpunk.entity.HoloFigureEntity;

import net.minecraft.resources.ResourceLocation;
import snownee.jade.api.EntityAccessor;
import snownee.jade.api.IEntityComponentProvider;
import snownee.jade.api.ITooltip;
import snownee.jade.api.IWailaClientRegistration;
import snownee.jade.api.IWailaPlugin;
import snownee.jade.api.JadeIds;
import snownee.jade.api.WailaPlugin;
import snownee.jade.api.config.IPluginConfig;

/**
 * With Jade installed: a statue's figure shows no hearts and no armour in Jade's tooltip (owner, 2026-11-27: the
 * holograms "show health in jade"). Jade hides health only for an armour stand and the Creaking, so this is a
 * provider of its own for the two kinds of figure, run after Jade's health provider (which runs early, at -8000),
 * that takes those lines back out for a figure standing on its plinth. (Taking them out in the "tooltip collected"
 * callback does nothing: the box has been laid out by then.)
 *
 * <p>The one class that names Jade. Jade finds it by its annotation and nothing else loads it, so the mod runs
 * the same without Jade: optional, compile-only, never bundled.
 */
@WailaPlugin
public class JadeStatues implements IWailaPlugin, IEntityComponentProvider {

    private static final ResourceLocation UID = ResourceLocation.fromNamespaceAndPath(CyberpunkMod.MODID, "statue");

    @Override
    public void registerClient(IWailaClientRegistration registration) {
        registration.registerEntityComponent(this, HoloFigureEntity.class);
        // 1.21.1: no mannequin in this Minecraft; the figure of light is the one kind of statue there is
    }

    @Override
    public void appendTooltip(ITooltip tooltip, EntityAccessor accessor, IPluginConfig config) {
        // a figure whose plinth has gone from under it is an ordinary thing again, hearts and all
        if (CyberEntities.onPlinth(accessor.getEntity())) {
            tooltip.remove(JadeIds.MC_ENTITY_HEALTH);
            tooltip.remove(JadeIds.MC_ENTITY_ARMOR);
        }
    }

    @Override
    public ResourceLocation getUid() {
        return UID;
    }

    /** Not a line of its own to switch off in Jade's settings. */
    @Override
    public boolean isRequired() {
        return true;
    }
}
