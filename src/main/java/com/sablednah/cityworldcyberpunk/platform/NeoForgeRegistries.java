package com.sablednah.cityworldcyberpunk.platform;

import com.sablednah.cityworldcyberpunk.CyberpunkMod;

import net.minecraft.core.Registry;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.network.syncher.EntityDataSerializer;
import net.minecraft.resources.ResourceKey;

/** The one registry the mod uses that is NeoForge's own. Here it is a name only: a {@link FluidType} is not registered. */
public final class NeoForgeRegistries {

    private NeoForgeRegistries() {
    }

    public static final class Keys {

        private Keys() {
        }

        public static final ResourceKey<Registry<FluidType>> FLUID_TYPES = ResourceKey
                .createRegistryKey(ResourceLocation.fromNamespaceAndPath(CyberpunkMod.MODID, "fluid_type"));
        /** (How a kind of value is sent as an entity's data: the game has a list of these and no registry.) */
        public static final ResourceKey<Registry<EntityDataSerializer<?>>> ENTITY_DATA_SERIALIZERS = ResourceKey
                .createRegistryKey(ResourceLocation.fromNamespaceAndPath(CyberpunkMod.MODID, "entity_data_serializer"));
    }
}
