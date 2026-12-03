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
                        CyberBlocks.ALL.forEach(block -> output.accept(block.get()));
                        StreetKitBlocks.EXTRA_ITEMS.forEach(item -> output.accept(item.get()));
                        output.accept(HoloBlocks.PLATE.get());
                        output.accept(HoloBlocks.CABLE_SPOOL.get());
                        output.accept(CyberEntities.RAT_EGG.get());
                        output.accept(CyberEntities.HOVER_CAR_ITEM.get());
                        output.accept(HoloBlocks.PLINTH_ITEM.get());
                        output.accept(HoloBlocks.WET_ROOTS_ITEM.get());
                        output.accept(HoloBlocks.GLASS_PANE_ITEM.get());
                        output.accept(HoloBlocks.BENCH_ITEM.get());
                        output.accept(HoloBlocks.HOLOGRAM_ITEM.get());
                        output.accept(GardenBlocks.GLASS_DOOR_ITEM.get());
                        output.accept(GardenBlocks.RAKED_SAND_ITEM.get());
                        output.accept(GardenBlocks.STEPPING_STONE_ITEM.get());
                        output.accept(SkyBlocks.SEARCHLIGHT_ITEM.get());
                        output.accept(RatThings.CAGE_ITEM.get());
                        output.accept(RatThings.BED.get());
                        output.accept(RatThings.TUBE.get());
                        com.sablednah.cityworldcyberpunk.sign.NeonSigns.items().forEach(item -> output.accept(item.get()));
                    })
                    .build());

    public CyberpunkMod(IEventBus modEventBus, net.neoforged.fml.ModContainer container) {
        container.registerConfig(net.neoforged.fml.config.ModConfig.Type.COMMON, ServerOptions.SPEC);
        LOGGER.info("CityWorld: Cyberpunk {} initialising", BuildInfo.describe());
        com.sablednah.cityworldcyberpunk.sign.NeonSigns.init(); // its blocks and items join the registers below
        FireEscapeBlocks.init();
        StreetKitBlocks.init();
        HoloBlocks.init();
        GardenBlocks.init();
        SkyBlocks.init();
        RatThings.init();
        // cabinets and lockers are bins by another shape: the bin's block entity takes them as its own
        modEventBus.addListener(net.neoforged.neoforge.event.BlockEntityTypeAddBlocksEvent.class, event -> CyberBlocks.STORAGE
                .forEach(block -> event.modify(CyberBlockEntities.BIN.get(), block.get())));
        CyberEntities.init(modEventBus);
        HoloBlocks.COMPONENTS.register(modEventBus);
        HoloBlocks.RECIPES.register(modEventBus);
        CyberBlocks.BLOCKS.register(modEventBus);
        CyberBlocks.ITEMS.register(modEventBus);
        CyberBlockEntities.TYPES.register(modEventBus);
        com.sablednah.cityworldcyberpunk.sign.NeonSigns.TYPES.register(modEventBus);
        TABS.register(modEventBus);
        CyberVillagers.POIS.register(modEventBus);
        CyberVillagers.PROFESSIONS.register(modEventBus);
        net.neoforged.neoforge.common.NeoForge.EVENT_BUS.addListener(CyberVillagers::onTrades);
        net.neoforged.neoforge.common.NeoForge.EVENT_BUS.addListener(Crowds::onTick);
    }
}
