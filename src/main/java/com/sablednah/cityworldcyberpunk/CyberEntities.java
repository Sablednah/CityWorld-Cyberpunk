package com.sablednah.cityworldcyberpunk;

import com.sablednah.cityworldcyberpunk.entity.RatEntity;

import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.MobCategory;
import net.minecraft.world.item.SpawnEggItem;
import net.neoforged.neoforge.common.DeferredSpawnEggItem;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.event.entity.EntityAttributeCreationEvent;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredItem;
import net.neoforged.neoforge.registries.DeferredRegister;

/** The mod's creatures and vehicles: the rat, the hover car. */
public final class CyberEntities {

    private CyberEntities() {
    }

    // 1.21.1: the mod's own register of entity types (compat/Registers), which takes a builder as the later lines' does
    public static final com.sablednah.cityworldcyberpunk.compat.Registers.Entities TYPES =
            new com.sablednah.cityworldcyberpunk.compat.Registers.Entities(CyberpunkMod.MODID);

    public static final DeferredHolder<EntityType<?>, EntityType<RatEntity>> RAT = TYPES.registerEntityType("rat",
            RatEntity::new, MobCategory.AMBIENT, builder -> builder.sized(0.45F, 0.3F).eyeHeight(0.2F).clientTrackingRange(8));

    public static final DeferredItem<SpawnEggItem> RAT_EGG = CyberBlocks.ITEMS.registerItem("rat_spawn_egg",
            // 1.21.1: an egg is tinted in two colours on this line; this one wears a picture of its own, so both are white
            p -> new DeferredSpawnEggItem(RAT, 0xFFFFFF, 0xFFFFFF, p));

    /** A hover car: two seats, no fuel (entity/HoverCarEntity). Its item stands one where it is used. */
    // Its place is sent to clients every tick it moves, not every third as a mob's is: a car driven by the server
    // is watched, not ridden, and at a mob's rate a late packet shows as a hitch in its glide (owner, 2026-12-02:
    // "car movement is a bit juddery"). A parked car sends nothing either way.
    public static final DeferredHolder<EntityType<?>, EntityType<com.sablednah.cityworldcyberpunk.entity.HoverCarEntity>> HOVER_CAR =
            TYPES.registerEntityType("hover_car", com.sablednah.cityworldcyberpunk.entity.HoverCarEntity::new, MobCategory.MISC,
                    builder -> builder.sized(2.2F, 1.85F).eyeHeight(1.4F).clientTrackingRange(10).updateInterval(1));
    /** The car's items, one to a design, in the order of HoverCarEntity.DESIGNS (the first keeps the old id). */
    public static final java.util.List<DeferredItem<com.sablednah.cityworldcyberpunk.entity.HoverCarItem>> HOVER_CAR_ITEMS = java.util.List.of(
            carItem("hover_car", 0), carItem("hover_car_executive", 1), carItem("hover_car_outrider", 2));

    private static DeferredItem<com.sablednah.cityworldcyberpunk.entity.HoverCarItem> carItem(String id, int design) {
        return CyberBlocks.ITEMS.registerItem(id, p -> new com.sablednah.cityworldcyberpunk.entity.HoverCarItem(HOVER_CAR,
                com.sablednah.cityworldcyberpunk.entity.HoverCarItem.of(p, design)));
    }

    /** A player's figure in light (entity/HoloFigureEntity): what a statue plinth stands when its statue is a hologram. */
    public static final DeferredHolder<EntityType<?>, EntityType<com.sablednah.cityworldcyberpunk.entity.HoloFigureEntity>> HOLO_FIGURE =
            TYPES.registerEntityType("holo_figure", com.sablednah.cityworldcyberpunk.entity.HoloFigureEntity::new, MobCategory.MISC,
                    builder -> builder.sized(0.6F, 1.8F).eyeHeight(1.62F).clientTrackingRange(16).updateInterval(20));

    /**
     * 1.21.1: how a profile is sent as an entity's data (the hologram figure's). The game has one of its own on later
     * lines; here it is the mod's, in NeoForge's register of them.
     */
    public static final DeferredRegister<net.minecraft.network.syncher.EntityDataSerializer<?>> DATA = DeferredRegister
            .create(net.neoforged.neoforge.registries.NeoForgeRegistries.Keys.ENTITY_DATA_SERIALIZERS, CyberpunkMod.MODID);
    public static final DeferredHolder<net.minecraft.network.syncher.EntityDataSerializer<?>, net.minecraft.network.syncher.EntityDataSerializer<net.minecraft.world.item.component.ResolvableProfile>> PROFILE_DATA =
            DATA.register("profile", () -> net.minecraft.network.syncher.EntityDataSerializer
                    .forValueType(net.minecraft.world.item.component.ResolvableProfile.STREAM_CODEC));

    /** The rat's voice: sound events of the mod's own (assets sounds.json points them at the game's bat). */
    public static final DeferredRegister<net.minecraft.sounds.SoundEvent> SOUNDS = DeferredRegister
            .create(net.minecraft.core.registries.Registries.SOUND_EVENT, CyberpunkMod.MODID);
    public static final DeferredHolder<net.minecraft.sounds.SoundEvent, net.minecraft.sounds.SoundEvent> RAT_SQUEAK = sound("entity.rat.squeak"),
            RAT_HURT = sound("entity.rat.hurt"), RAT_DEATH = sound("entity.rat.death");

    private static DeferredHolder<net.minecraft.sounds.SoundEvent, net.minecraft.sounds.SoundEvent> sound(String name) {
        return SOUNDS.register(name, () -> net.minecraft.sounds.SoundEvent.createVariableRangeEvent(
                net.minecraft.resources.ResourceLocation.fromNamespaceAndPath(CyberpunkMod.MODID, name)));
    }

    /**
     * What a sitter sits on (entity/SeatEntity): never summoned, nothing to see. It has to be a type that saves: the
     * game refuses to mount one that does not ({@code Entity.startRiding}); an empty one removes itself.
     */
    public static final DeferredHolder<EntityType<?>, EntityType<com.sablednah.cityworldcyberpunk.entity.SeatEntity>> SEAT =
            TYPES.registerEntityType("seat", com.sablednah.cityworldcyberpunk.entity.SeatEntity::new, MobCategory.MISC,
                    builder -> builder.sized(0.01F, 0.01F).noSummon().clientTrackingRange(8).updateInterval(20));

    /** The tag a statue's figure carries: nothing hurts or kills it (the plinth takes it down with itself). */
    public static final String STATUE_TAG = "cityworld_cyberpunk.statue";

    /**
     * Whether a statue's figure still stands on its plinth. One whose plinth went without taking it (a
     * {@code /setblock} over the plinth skips a block's leave-taking) is an ordinary thing again, and can be killed.
     */
    public static boolean onPlinth(net.minecraft.world.entity.Entity figure) {
        // (half a block up from its feet: a client's copy of the figure stands a hair under the block's top, in the
        // plinth's own cell, and read from there the block "below" was the ground under the plinth)
        var feet = net.minecraft.core.BlockPos.containing(figure.getX(), figure.getY() + 0.5, figure.getZ());
        return figure.level().getBlockState(feet.below())
                .getBlock() instanceof com.sablednah.cityworldcyberpunk.block.StatuePlinthBlock;
    }

    public static void init(IEventBus modEventBus) {
        // a statue is not a creature: no blow, no fire and no /kill touches it (owner, 2026-11-27: "I can kill the
        // statues lol. Holograms are unhurtable but still die to kill commands")
        net.neoforged.neoforge.common.NeoForge.EVENT_BUS.addListener(
                (net.neoforged.neoforge.event.entity.living.LivingIncomingDamageEvent event) -> {
                    if (event.getEntity().getTags().contains(STATUE_TAG) && onPlinth(event.getEntity()))
                        event.setCanceled(true);
                });
        TYPES.register(modEventBus);
        DATA.register(modEventBus);
        SOUNDS.register(modEventBus);
        modEventBus.addListener(EntityAttributeCreationEvent.class, event -> {
            event.put(RAT.get(), RatEntity.createAttributes().build());
            event.put(HOVER_CAR.get(), com.sablednah.cityworldcyberpunk.entity.HoverCarEntity.createAttributes().build());
            event.put(HOLO_FIGURE.get(), com.sablednah.cityworldcyberpunk.entity.HoloFigureEntity.createAttributes().build());
        });
    }
}
