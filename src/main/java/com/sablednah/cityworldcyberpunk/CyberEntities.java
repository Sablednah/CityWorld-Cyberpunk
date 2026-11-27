package com.sablednah.cityworldcyberpunk;

import com.sablednah.cityworldcyberpunk.entity.RatEntity;

import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.MobCategory;
import net.minecraft.world.item.SpawnEggItem;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.event.entity.EntityAttributeCreationEvent;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredItem;
import net.neoforged.neoforge.registries.DeferredRegister;

/** The mod's creatures: the rat. */
public final class CyberEntities {

    private CyberEntities() {
    }

    public static final DeferredRegister.Entities TYPES = DeferredRegister.createEntities(CyberpunkMod.MODID);

    public static final DeferredHolder<EntityType<?>, EntityType<RatEntity>> RAT = TYPES.registerEntityType("rat",
            RatEntity::new, MobCategory.AMBIENT, builder -> builder.sized(0.45F, 0.3F).eyeHeight(0.2F).clientTrackingRange(8));

    public static final DeferredItem<SpawnEggItem> RAT_EGG = CyberBlocks.ITEMS.registerItem("rat_spawn_egg",
            p -> new SpawnEggItem(p.spawnEgg(RAT.get())));

    public static void init(IEventBus modEventBus) {
        TYPES.register(modEventBus);
        modEventBus.addListener(EntityAttributeCreationEvent.class,
                event -> event.put(RAT.get(), RatEntity.createAttributes().build()));
    }
}
