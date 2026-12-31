package com.sablednah.cityworldcyberpunk;

import java.util.HashSet;
import java.util.Set;

import org.slf4j.Logger;

import com.mojang.logging.LogUtils;
import com.sablednah.cityworldcyberpunk.atm.Atm;
import com.sablednah.cityworldcyberpunk.block.CoffeeMachineBlock;
import com.sablednah.cityworldcyberpunk.compat.DeferredHolder;
import com.sablednah.cityworldcyberpunk.compat.DeferredRegister;
import com.sablednah.cityworldcyberpunk.fluid.Chemicals;
import com.sablednah.cityworldcyberpunk.platform.EntityAttributeCreationEvent;
import com.sablednah.cityworldcyberpunk.platform.FMLCommonSetupEvent;
import com.sablednah.cityworldcyberpunk.platform.IEventBus;
import com.sablednah.cityworldcyberpunk.platform.LivingAttackEvent;
import com.sablednah.cityworldcyberpunk.platform.MinecraftForge;
import com.sablednah.cityworldcyberpunk.platform.Punches;
import com.sablednah.cityworldcyberpunk.platform.RegisterEvent;
import com.sablednah.cityworldcyberpunk.platform.ServerLifecycleHooks;
import com.sablednah.cityworldcyberpunk.platform.SpawnEggDispensing;
import com.sablednah.cityworldcyberpunk.platform.TickEvent;
import com.sablednah.cityworldcyberpunk.platform.VillagerTradesEvent;
import com.sablednah.cityworldcyberpunk.platform.Workplaces;
import com.sablednah.cityworldcyberpunk.sign.NeonSigns;

import net.fabricmc.api.ModInitializer;
import net.fabricmc.fabric.api.entity.event.v1.ServerLivingEntityEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import net.fabricmc.fabric.api.itemgroup.v1.FabricItemGroup;
import net.fabricmc.fabric.api.registry.LandPathNodeTypesRegistry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.pathfinder.BlockPathTypes;

/**
 * CityWorld: Cyberpunk (working title) — a gritty cyberpunk city for CityWorld.
 *
 * <p><b>The rule this mod is built by</b> (owner, 2026-11-23): the blocks are the mod's own flash, but how they
 * are used in the city, and how the city is shaped, goes through CityWorld's PUBLIC hooks only — the datapack in
 * this jar (a world preset, a settings entry, palette tags, schematics, spawns). Nothing here imports CityWorld's
 * code or reaches into it. Where the city needs something CityWorld cannot be told with data, that becomes a new
 * documented hook in CityWorld, for every modder, and then this mod uses it. The mod is the worked example.</p>
 *
 * <p>This is the Fabric line's own entry point. The classes of platform/ carry Forge's names and shapes, so the rest of
 * the mod is the Forge line's with other imports (scripts/fabric.py); what Forge would post to them is posted here.</p>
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
                                    .getOptional(new net.minecraft.resources.ResourceLocation(MODID, id))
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
        // the settings file is read again as a world starts and at /reload (Forge does when the file changes)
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
        HoloBlocks.RECIPES.register(modEventBus);
        CyberPaintings.PAINTINGS.register(modEventBus);
        CyberBlocks.BLOCKS.register(modEventBus);
        CyberBlocks.ITEMS.register(modEventBus);
        CyberBlockEntities.TYPES.register(modEventBus);
        NeonSigns.TYPES.register(modEventBus);
        TABS.register(modEventBus);
        CyberVillagers.POIS.register(modEventBus);
        CyberVillagers.PROFESSIONS.register(modEventBus);
        RegisterEvent.all(modEventBus);

        // (cabinets and lockers are bins by another shape: on this line the bin's block entity type names them itself)
        // a coffee machine's inside is the game's own brewing stand: hoppers, pipes and comparators find it as one
        // (left out, a chunk with a coffee machine in it cannot be saved)
        Set<Block> stands = new HashSet<>(BlockEntityType.BREWING_STAND.validBlocks);
        RoomBlocks.ALL.forEach(block -> {
            if (block.get() instanceof CoffeeMachineBlock machine)
                stands.add(machine);
        });
        BlockEntityType.BREWING_STAND.validBlocks = stands;
        modEventBus.post(new EntityAttributeCreationEvent());
        modEventBus.post(new FMLCommonSetupEvent());
        // what Forge does by itself for a mod's spawn eggs, places of work, and a creature's way round a liquid
        SpawnEggDispensing.registerAll(MODID);
        BuiltInRegistries.POINT_OF_INTEREST_TYPE.entrySet().stream().filter(place -> place.getKey().location().getNamespace().equals(MODID))
                .forEach(place -> Workplaces.open(place.getValue()));
        Chemicals.ALL.forEach(one -> LandPathNodeTypesRegistry.register(one.block().get(), BlockPathTypes.WATER, BlockPathTypes.WATER_BORDER));
        Atm.register();

        BuiltInRegistries.VILLAGER_PROFESSION.entrySet().stream().filter(trade -> trade.getKey().location().getNamespace().equals(MODID)).forEach(trade -> {
            VillagerTradesEvent event = new VillagerTradesEvent(trade.getValue());
            CyberVillagers.onTrades(event);
            event.register();
        });
        ServerLifecycleEvents.SERVER_STARTING.register(ServerLifecycleHooks::running);
        ServerLifecycleEvents.SERVER_STOPPED.register(server -> ServerLifecycleHooks.running(null));
        ServerTickEvents.END_SERVER_TICK.register(server -> Crowds.onTick(new TickEvent.ServerTickEvent(server)));
        ServerLivingEntityEvents.ALLOW_DAMAGE.register((entity, source, amount) -> !MinecraftForge.EVENT_BUS.post(new LivingAttackEvent(entity)).isCanceled());
        Punches.register();
    }

    private static void readOptions() {
        ServerOptions.SPEC.load(MODID + "-common.toml");
    }
}
