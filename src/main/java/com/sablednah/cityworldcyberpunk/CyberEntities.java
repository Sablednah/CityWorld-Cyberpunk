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

/** The mod's creatures and vehicles: the rat, the hover car. */
public final class CyberEntities {

    private CyberEntities() {
    }

    public static final DeferredRegister.Entities TYPES = DeferredRegister.createEntities(CyberpunkMod.MODID);

    public static final DeferredHolder<EntityType<?>, EntityType<RatEntity>> RAT = TYPES.registerEntityType("rat",
            RatEntity::new, MobCategory.AMBIENT, builder -> builder.sized(0.45F, 0.3F).eyeHeight(0.2F).clientTrackingRange(8));

    public static final DeferredItem<SpawnEggItem> RAT_EGG = CyberBlocks.ITEMS.registerItem("rat_spawn_egg",
            p -> new SpawnEggItem(p.spawnEgg(RAT.get())));

    /** A hover car: two seats, no fuel (entity/HoverCarEntity). Its item stands one where it is used. */
    public static final DeferredHolder<EntityType<?>, EntityType<com.sablednah.cityworldcyberpunk.entity.HoverCarEntity>> HOVER_CAR =
            TYPES.registerEntityType("hover_car", com.sablednah.cityworldcyberpunk.entity.HoverCarEntity::new, MobCategory.MISC,
                    builder -> builder.sized(2.2F, 1.85F).eyeHeight(1.4F).clientTrackingRange(10));
    public static final DeferredItem<SpawnEggItem> HOVER_CAR_ITEM = CyberBlocks.ITEMS.registerItem("hover_car",
            p -> new SpawnEggItem(p.spawnEgg(HOVER_CAR.get()).stacksTo(1)));

    /** A player's figure in light (entity/HoloFigureEntity): what a statue plinth stands when its statue is a hologram. */
    public static final DeferredHolder<EntityType<?>, EntityType<com.sablednah.cityworldcyberpunk.entity.HoloFigureEntity>> HOLO_FIGURE =
            TYPES.registerEntityType("holo_figure", com.sablednah.cityworldcyberpunk.entity.HoloFigureEntity::new, MobCategory.MISC,
                    builder -> builder.sized(0.6F, 1.8F).eyeHeight(1.62F).clientTrackingRange(16).updateInterval(20));

    /** The rat's voice: sound events of the mod's own (assets sounds.json points them at the game's bat). */
    public static final DeferredRegister<net.minecraft.sounds.SoundEvent> SOUNDS = DeferredRegister
            .create(net.minecraft.core.registries.Registries.SOUND_EVENT, CyberpunkMod.MODID);
    public static final DeferredHolder<net.minecraft.sounds.SoundEvent, net.minecraft.sounds.SoundEvent> RAT_SQUEAK = sound("entity.rat.squeak"),
            RAT_HURT = sound("entity.rat.hurt"), RAT_DEATH = sound("entity.rat.death");

    private static DeferredHolder<net.minecraft.sounds.SoundEvent, net.minecraft.sounds.SoundEvent> sound(String name) {
        return SOUNDS.register(name, () -> net.minecraft.sounds.SoundEvent.createVariableRangeEvent(
                net.minecraft.resources.Identifier.fromNamespaceAndPath(CyberpunkMod.MODID, name)));
    }

    public static void init(IEventBus modEventBus) {
        TYPES.register(modEventBus);
        SOUNDS.register(modEventBus);
        modEventBus.addListener(EntityAttributeCreationEvent.class, event -> {
            event.put(RAT.get(), RatEntity.createAttributes().build());
            event.put(HOVER_CAR.get(), com.sablednah.cityworldcyberpunk.entity.HoverCarEntity.createAttributes().build());
            event.put(HOLO_FIGURE.get(), com.sablednah.cityworldcyberpunk.entity.HoloFigureEntity.createAttributes().build());
        });
    }
}
