package com.sablednah.cityworldcyberpunk;

import com.sablednah.cityworldcyberpunk.entity.RatEntity;

import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.MobCategory;
import net.minecraft.world.item.SpawnEggItem;
import com.sablednah.cityworldcyberpunk.platform.DeferredSpawnEggItem;
import com.sablednah.cityworldcyberpunk.platform.IEventBus;
import com.sablednah.cityworldcyberpunk.platform.EntityAttributeCreationEvent;
import com.sablednah.cityworldcyberpunk.platform.DeferredHolder;
import com.sablednah.cityworldcyberpunk.platform.DeferredItem;
import com.sablednah.cityworldcyberpunk.platform.DeferredRegister;

/** The mod's creatures and vehicles: the rat, the hover car, the trains. */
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

    /**
     * The trains (entity/RailTrainEntity): the maglev and the metro, a driving car and a carriage of each, and the
     * item that stands each on a rail. The box the game collides (entity/RailTrainSizes, generated with the model
     * by scripts/trains.py) is a minecart's width, so a train never stands in the platform beside its rail, and two
     * blocks and a half high. It was one block high, "and no more: on a sloping rail the game moves a minecart a
     * block up, and a taller box would catch on the roof of a tunnel a minecart clears". That holds, and is the
     * price of a floor level with the platform (owner, 2026-12-28: "the doors etc need to be level with platform"):
     * a box one block high is all under that floor, and a click on the doors finds nothing. So over a sloping rail
     * a train needs three blocks and a half clear, four and a half where the next rail down slopes too. CityWorld's
     * lowest roof over a track is four (a railway's bore under another line; its ramps are a block in three or
     * four) and its subway's, where a ramp slopes rail after rail, is five: measured in its source, PLAN.md 6q.
     * A line a player builds under a lower roof stops a train where it would not a minecart. Its name stands over
     * the model's roof, not the box's top. Sent every tick it moves, as the hover car is: it is ridden, and
     * watched going by.
     */
    public static final java.util.Map<com.sablednah.cityworldcyberpunk.entity.RailTrainEntity.Kind,
            DeferredHolder<EntityType<?>, EntityType<com.sablednah.cityworldcyberpunk.entity.RailTrainEntity>>> TRAINS =
            new java.util.EnumMap<>(com.sablednah.cityworldcyberpunk.entity.RailTrainEntity.Kind.class);
    public static final java.util.Map<com.sablednah.cityworldcyberpunk.entity.RailTrainEntity.Kind,
            DeferredItem<com.sablednah.cityworldcyberpunk.entity.RailTrainItem>> TRAIN_ITEMS =
            new java.util.EnumMap<>(com.sablednah.cityworldcyberpunk.entity.RailTrainEntity.Kind.class);
    static {
        for (var kind : com.sablednah.cityworldcyberpunk.entity.RailTrainEntity.Kind.values()) {
            TRAINS.put(kind, TYPES.registerEntityType(kind.id,
                    (type, level) -> new com.sablednah.cityworldcyberpunk.entity.RailTrainEntity(type, level, kind), MobCategory.MISC,
                    builder -> builder.sized(com.sablednah.cityworldcyberpunk.entity.RailTrainSizes.BOX_WIDE,
                                    com.sablednah.cityworldcyberpunk.entity.RailTrainSizes.BOX_HIGH)
                            .nameTagOffset(com.sablednah.cityworldcyberpunk.entity.RailTrainSizes.top(kind.id))
                            .clientTrackingRange(10).updateInterval(1)));
            TRAIN_ITEMS.put(kind, CyberBlocks.ITEMS.registerItem(kind.id,
                    p -> new com.sablednah.cityworldcyberpunk.entity.RailTrainItem(kind, p.stacksTo(1))));
        }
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
            .create(com.sablednah.cityworldcyberpunk.platform.NeoForgeRegistries.Keys.ENTITY_DATA_SERIALIZERS, CyberpunkMod.MODID);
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
        com.sablednah.cityworldcyberpunk.platform.NeoForge.EVENT_BUS.addListener(
                com.sablednah.cityworldcyberpunk.platform.LivingIncomingDamageEvent.class, event -> {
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
