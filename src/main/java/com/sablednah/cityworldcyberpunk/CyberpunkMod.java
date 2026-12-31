package com.sablednah.cityworldcyberpunk;

import org.slf4j.Logger;

import com.mojang.logging.LogUtils;

import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.eventbus.api.IEventBus;
import net.minecraftforge.fml.common.Mod;
import com.sablednah.cityworldcyberpunk.compat.DeferredHolder;
import com.sablednah.cityworldcyberpunk.compat.DeferredRegister;

/**
 * CityWorld: Cyberpunk (working title) — a gritty cyberpunk city for CityWorld.
 *
 * <p><b>The rule this mod is built by</b> (owner, 2026-11-23): the blocks are the mod's own flash, but how they
 * are used in the city, and how the city is shaped, goes through CityWorld's PUBLIC hooks only — the datapack in
 * this jar (a world preset, a settings entry, palette tags, schematics, spawns). Nothing here imports CityWorld's
 * code or reaches into it. Where the city needs something CityWorld cannot be told with data, that becomes a new
 * documented hook in CityWorld, for every modder, and then this mod uses it. The mod is the worked example.</p>
 */
@Mod(CyberpunkMod.MODID)
public class CyberpunkMod {

    public static final String MODID = "cityworld_cyberpunk";
    public static final Logger LOGGER = LogUtils.getLogger();

    private static final DeferredRegister<CreativeModeTab> TABS = DeferredRegister.create(Registries.CREATIVE_MODE_TAB, MODID);

    public static final DeferredHolder<CreativeModeTab, CreativeModeTab> TAB = TABS.register("blocks",
            () -> CreativeModeTab.builder()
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
                        com.sablednah.cityworldcyberpunk.sign.NeonSigns.items().forEach(item -> late(shown, output, item.get()));
                    })
                    .build());

    private static void late(java.util.Set<net.minecraft.world.item.Item> shown, CreativeModeTab.Output output,
            net.minecraft.world.item.Item item) {
        if (item != net.minecraft.world.item.Items.AIR && shown.add(item)) {
            LOGGER.warn("{} is not in the creative tab's order (scripts/catalogue.py): shown last", item);
            output.accept(item);
        }
    }

    // 1.20.1 (Forge 47): FML hands a mod's constructor nothing; the bus and the loading context are asked for. And a mod
    // has one @Mod class, so the client half is started from here (CyberpunkClient.init) on a client only.
    public CyberpunkMod() {
        IEventBus modEventBus = net.minecraftforge.fml.javafmlmod.FMLJavaModLoadingContext.get().getModEventBus();
        net.minecraftforge.fml.ModLoadingContext.get().registerConfig(net.minecraftforge.fml.config.ModConfig.Type.COMMON,
                ServerOptions.SPEC);
        LOGGER.info("CityWorld: Cyberpunk {} initialising", BuildInfo.describe());
        com.sablednah.cityworldcyberpunk.sign.NeonSigns.init(); // its blocks and items join the registers below
        FireEscapeBlocks.init();
        StreetKitBlocks.init();
        RailBlocks.init();
        StripLights.init();
        RoomBlocks.init();
        com.sablednah.cityworldcyberpunk.fluid.Chemicals.init(modEventBus); // (their blocks and buckets join the blocks and items below)
        HallBlocks.init();
        RoadsideBlocks.init();
        HoloBlocks.init();
        GardenBlocks.init();
        SkyBlocks.init();
        RatThings.init();
        // (cabinets and lockers are bins by another shape: on 1.20.1 the bin's block entity type names them itself,
        // CyberBlockEntities.BIN, there being no event to add blocks to a type)
        // a coffee machine's inside is the game's own brewing stand: hoppers, pipes and comparators find it as one
        // (left out, a chunk with a coffee machine in it cannot be saved; 1.20.1: done as that event does it later)
        modEventBus.addListener(net.minecraftforge.eventbus.api.EventPriority.NORMAL, false,
                net.minecraftforge.fml.event.lifecycle.FMLCommonSetupEvent.class, event -> event.enqueueWork(() -> {
                    var stand = net.minecraft.world.level.block.entity.BlockEntityType.BREWING_STAND;
                    java.util.Set<net.minecraft.world.level.block.Block> stands = new java.util.HashSet<>(stand.validBlocks);
                    RoomBlocks.ALL.forEach(block -> {
                        if (block.get() instanceof com.sablednah.cityworldcyberpunk.block.CoffeeMachineBlock machine)
                            stands.add(machine);
                    });
                    stand.validBlocks = stands;
                }));
        CyberEntities.init(modEventBus);
        com.sablednah.cityworldcyberpunk.atm.Atm.register();
        HoloBlocks.RECIPES.register(modEventBus);
        CyberPaintings.PAINTINGS.register(modEventBus);
        CyberBlocks.BLOCKS.register(modEventBus);
        CyberBlocks.ITEMS.register(modEventBus);
        CyberBlockEntities.TYPES.register(modEventBus);
        com.sablednah.cityworldcyberpunk.sign.NeonSigns.TYPES.register(modEventBus);
        TABS.register(modEventBus);
        CyberVillagers.POIS.register(modEventBus);
        CyberVillagers.PROFESSIONS.register(modEventBus);
        net.minecraftforge.common.MinecraftForge.EVENT_BUS.addListener(CyberVillagers::onTrades);
        net.minecraftforge.common.MinecraftForge.EVENT_BUS.addListener(Crowds::onTick);
        if (net.minecraftforge.fml.loading.FMLEnvironment.dist == net.minecraftforge.api.distmarker.Dist.CLIENT)
            CyberpunkClient.init(modEventBus);
    }
}
