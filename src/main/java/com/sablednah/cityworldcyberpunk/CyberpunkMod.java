package com.sablednah.cityworldcyberpunk;

import org.slf4j.Logger;

import com.mojang.logging.LogUtils;
import com.sablednah.cityworldcyberpunk.atm.Atm;
import com.sablednah.cityworldcyberpunk.block.CoffeeMachineBlock;
import com.sablednah.cityworldcyberpunk.fluid.Chemicals;
import com.sablednah.cityworldcyberpunk.platform.DeferredHolder;
import com.sablednah.cityworldcyberpunk.platform.DeferredRegister;
import com.sablednah.cityworldcyberpunk.platform.EntityAttributeCreationEvent;
import com.sablednah.cityworldcyberpunk.platform.FMLCommonSetupEvent;
import com.sablednah.cityworldcyberpunk.platform.IEventBus;
import com.sablednah.cityworldcyberpunk.platform.LivingIncomingDamageEvent;
import com.sablednah.cityworldcyberpunk.platform.NeoForge;
import com.sablednah.cityworldcyberpunk.platform.Punches;
import com.sablednah.cityworldcyberpunk.platform.RegisterEvent;
import com.sablednah.cityworldcyberpunk.platform.RegisterPayloadHandlersEvent;
import com.sablednah.cityworldcyberpunk.platform.ServerTickEvent;
import com.sablednah.cityworldcyberpunk.platform.SpawnEggDispensing;
import com.sablednah.cityworldcyberpunk.platform.VillagerTradesEvent;
import com.sablednah.cityworldcyberpunk.platform.Workplaces;
import com.sablednah.cityworldcyberpunk.sign.NeonSigns;

import net.fabricmc.api.ModInitializer;
import net.fabricmc.fabric.api.entity.event.v1.ServerLivingEntityEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import net.fabricmc.fabric.api.itemgroup.v1.FabricItemGroup;
import net.fabricmc.fabric.api.registry.LandPathNodeTypesRegistry;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.pathfinder.PathType;

/**
 * CityWorld: Cyberpunk (working title) — a gritty cyberpunk city for CityWorld.
 *
 * <p><b>The rule this mod is built by</b> (owner, 2026-11-23): the blocks are the mod's own flash, but how they
 * are used in the city, and how the city is shaped, goes through CityWorld's PUBLIC hooks only — the datapack in
 * this jar (a world preset, a settings entry, palette tags, schematics, spawns). Nothing here imports CityWorld's
 * code or reaches into it. Where the city needs something CityWorld cannot be told with data, that becomes a new
 * documented hook in CityWorld, for every modder, and then this mod uses it. The mod is the worked example.</p>
 *
 * <p>This is the Fabric line's own entry point. The classes of platform/ carry NeoForge's names and shapes, so the rest of
 * the mod is the NeoForge line's with other imports (scripts/fabric.py); what NeoForge would post to them is posted here.</p>
 */
public class CyberpunkMod implements ModInitializer {

    public static final String MODID = "cityworld_cyberpunk";
    public static final Logger LOGGER = LogUtils.getLogger();

    private static final DeferredRegister<CreativeModeTab> TABS = DeferredRegister.create(Registries.CREATIVE_MODE_TAB, MODID);

    public static final DeferredHolder<CreativeModeTab, CreativeModeTab> TAB = TABS.register("blocks",
            () -> FabricItemGroup.builder()
                    .title(Component.translatable("itemGroup." + MODID))
                    .icon(() -> new ItemStack(CyberBlocks.ALL.get(0).get()))
                    .displayItems((parameters, output) -> {
                        // In the order of scripts/catalogue.py's table (owner, 2026-12-04: "the item order in
                        // creative tab is a little haphazard"): materials first, then the street, what hangs on
                        // walls, what stands in rooms, and the living things last. JEI lists a mod's items in
                        // its tab's order. Anything registered and not in the table still shows, at the end.
                        java.util.Set<net.minecraft.world.item.Item> shown = new java.util.HashSet<>();
                        for (String id : CyberOrder.ITEMS)
                            net.minecraft.core.registries.BuiltInRegistries.ITEM
                                    .getOptional(net.minecraft.resources.Identifier.fromNamespaceAndPath(MODID, id))
                                    .ifPresent(item -> {
                                        if (shown.add(item))
                                            output.accept(item);
                                    });
                        CyberBlocks.ALL.forEach(block -> late(shown, output, block.get().asItem()));
                        StreetKitBlocks.EXTRA_ITEMS.forEach(item -> late(shown, output, item.get()));
                        NeonSigns.items().forEach(item -> late(shown, output, item.get()));
                    })
                    .build());

    private static void late(java.util.Set<net.minecraft.world.item.Item> shown, CreativeModeTab.Output output,
            net.minecraft.world.item.Item item) {
        if (item != net.minecraft.world.item.Items.AIR && shown.add(item)) {
            LOGGER.warn("{} is not in the creative tab's order (scripts/catalogue.py): shown last", item);
            output.accept(item);
        }
    }

    @Override
    public void onInitialize() {
        readOptions();
        // the settings file is read again as a world starts and at /reload (NeoForge does when the file changes)
        ServerLifecycleEvents.SERVER_STARTING.register(server -> readOptions());
        ServerLifecycleEvents.END_DATA_PACK_RELOAD.register((server, resources, done) -> readOptions());
        LOGGER.info("CityWorld: Cyberpunk {} initialising", BuildInfo.describe());
        IEventBus modEventBus = new IEventBus();
        NeonSigns.init(); // its blocks and items join the registers below
        FireEscapeBlocks.init();
        StreetKitBlocks.init();
        RailBlocks.init();
        StripLights.init();
        RoomBlocks.init();
        Chemicals.init(modEventBus); // (their blocks and buckets join the blocks and items below)
        HallBlocks.init();
        RoadsideBlocks.init();
        HoloBlocks.init();
        GardenBlocks.init();
        SkyBlocks.init();
        RatThings.init();
        CyberEntities.init(modEventBus);
        HoloBlocks.COMPONENTS.register(modEventBus);
        HoloBlocks.RECIPES.register(modEventBus);
        CyberBlocks.BLOCKS.register(modEventBus);
        CyberBlocks.ITEMS.register(modEventBus);
        CyberBlockEntities.TYPES.register(modEventBus);
        NeonSigns.TYPES.register(modEventBus);
        TABS.register(modEventBus);
        CyberVillagers.POIS.register(modEventBus);
        CyberVillagers.PROFESSIONS.register(modEventBus);
        RegisterEvent.all(modEventBus);

        // cabinets and lockers are bins by another shape: the bin's block entity takes them as its own
        CyberBlocks.STORAGE.forEach(block -> CyberBlockEntities.BIN.get().addSupportedBlock(block.get()));
        // a coffee machine's inside is the game's own brewing stand: hoppers, pipes and comparators find it as one
        // (left out, a chunk with a coffee machine in it cannot be saved)
        RoomBlocks.ALL.forEach(block -> {
            if (block.get() instanceof CoffeeMachineBlock machine)
                BlockEntityType.BREWING_STAND.addSupportedBlock(machine);
        });
        // a hanging sign's block entity is made as the game's own kind and then says it is ours: the game looks in between
        BlockEntityType.HANGING_SIGN.addSupportedBlock(NeonSigns.HANGING_SIGN.get());
        BlockEntityType.HANGING_SIGN.addSupportedBlock(NeonSigns.WALL_HANGING_SIGN.get());
        modEventBus.post(new EntityAttributeCreationEvent());
        modEventBus.post(new FMLCommonSetupEvent());
        // what NeoForge does by itself for a mod's spawn eggs, places of work, and a creature's way round a liquid
        SpawnEggDispensing.registerAll(MODID);
        CyberVillagers.POIS.entries().forEach(place -> Workplaces.open(place.get()));
        Chemicals.ALL.forEach(one -> LandPathNodeTypesRegistry.register(one.block().get(), PathType.WATER, PathType.WATER_BORDER));
        Atm.register(new RegisterPayloadHandlersEvent());

        CyberVillagers.PROFESSIONS.entries().forEach(trade -> {
            VillagerTradesEvent event = new VillagerTradesEvent(ResourceKey.create(Registries.VILLAGER_PROFESSION, trade.getId()));
            CyberVillagers.onTrades(event);
            event.register();
        });
        ServerTickEvents.END_SERVER_TICK.register(server -> Crowds.onTick(new ServerTickEvent.Post(server)));
        ServerLivingEntityEvents.ALLOW_DAMAGE.register((entity, source, amount) -> !NeoForge.EVENT_BUS.post(new LivingIncomingDamageEvent(entity)).isCanceled());
        Punches.register();
    }

    private static void readOptions() {
        ServerOptions.SPEC.load(MODID + "-common.toml");
    }
}
