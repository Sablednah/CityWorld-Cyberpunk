package com.sablednah.cityworldcyberpunk;

import org.slf4j.Logger;

import com.mojang.logging.LogUtils;

import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.world.item.ItemStack;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.common.Mod;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredRegister;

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
                                    .getOptional(net.minecraft.resources.Identifier.fromNamespaceAndPath(MODID, id))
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

    public CyberpunkMod(IEventBus modEventBus, net.neoforged.fml.ModContainer container) {
        // 26.x (26.3, FML 12): the config kinds were renamed; what was COMMON (this installation's, not sent to players) is LOCAL
        container.registerConfig(net.neoforged.fml.config.ModConfig.Type.LOCAL, ServerOptions.SPEC);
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
        // cabinets and lockers are bins by another shape: the bin's block entity takes them as its own
        modEventBus.addListener(net.neoforged.neoforge.event.BlockEntityTypeAddBlocksEvent.class, event -> CyberBlocks.STORAGE
                .forEach(block -> event.modify(CyberBlockEntities.BIN.get(), block.get())));
        // a coffee machine's inside is the game's own brewing stand: hoppers, pipes and comparators find it as one
        // (left out, a chunk with a coffee machine in it cannot be saved)
        modEventBus.addListener(net.neoforged.neoforge.event.BlockEntityTypeAddBlocksEvent.class, event -> RoomBlocks.ALL
                .forEach(block -> {
                    if (block.get() instanceof com.sablednah.cityworldcyberpunk.block.CoffeeMachineBlock machine)
                        event.modify(net.minecraft.world.level.block.entity.BlockEntityTypes.BREWING_STAND, machine);
                }));
        CyberEntities.init(modEventBus);
        modEventBus.addListener(net.neoforged.neoforge.network.event.RegisterPayloadHandlersEvent.class,
                com.sablednah.cityworldcyberpunk.atm.Atm::register);
        HoloBlocks.COMPONENTS.register(modEventBus);
        HoloBlocks.RECIPES.register(modEventBus);
        CyberBlocks.BLOCKS.register(modEventBus);
        CyberBlocks.ITEMS.register(modEventBus);
        CyberBlockEntities.TYPES.register(modEventBus);
        com.sablednah.cityworldcyberpunk.sign.NeonSigns.TYPES.register(modEventBus);
        TABS.register(modEventBus);
        CyberVillagers.POIS.register(modEventBus);
        CyberVillagers.PROFESSIONS.register(modEventBus);
        net.neoforged.neoforge.common.NeoForge.EVENT_BUS.addListener(Crowds::onTick);
    }
}
