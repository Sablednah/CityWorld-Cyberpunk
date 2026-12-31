package com.sablednah.cityworldcyberpunk;

import java.util.Optional;

import com.sablednah.cityworldcyberpunk.client.BillboardAds;
import com.sablednah.cityworldcyberpunk.client.BillboardRenderer;
import com.sablednah.cityworldcyberpunk.client.CableRenderer;
import com.sablednah.cityworldcyberpunk.client.ClientOptions;
import com.sablednah.cityworldcyberpunk.client.NeonSignRenderers;
import com.sablednah.cityworldcyberpunk.sign.NeonSigns;

import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.Sheets;
import net.minecraft.network.chat.Component;
import net.minecraft.server.packs.PackType;
import net.minecraft.server.packs.PathPackResources;
import net.minecraft.server.packs.repository.Pack;
import net.minecraft.server.packs.repository.PackSource;
import net.minecraft.world.flag.FeatureFlagSet;
import net.minecraftforge.client.event.EntityRenderersEvent;
import net.minecraftforge.client.event.RegisterClientReloadListenersEvent;
import net.minecraftforge.event.AddPackFindersEvent;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.IEventBus;
import net.minecraftforge.fml.ModList;
import net.minecraftforge.fml.ModLoadingContext;
import net.minecraftforge.fml.config.ModConfig;
import net.minecraftforge.fml.event.config.ModConfigEvent;
import net.minecraftforge.fml.event.lifecycle.FMLClientSetupEvent;

/** The client half: renderers, the signs' place on the sign sheet, billboard pictures and the steady-lights choice. */
// 1.20.1: not a @Mod of its own (Forge 47 has one @Mod class to a mod and no client-only kind); CyberpunkMod calls
// init on a client.
public final class CyberpunkClient {

    /** What the resource packs were last built with: steady lights or not. */
    private static volatile boolean steadyApplied;

    private CyberpunkClient() {
    }

    public static void init(IEventBus modEventBus) {
        modEventBus.addListener(net.minecraftforge.eventbus.api.EventPriority.NORMAL, false, EntityRenderersEvent.RegisterRenderers.class, event -> {
            event.registerBlockEntityRenderer(CyberBlockEntities.CABLE.get(), context -> new CableRenderer());
            event.registerBlockEntityRenderer(CyberBlockEntities.BILLBOARD.get(), context -> new BillboardRenderer());
            event.registerBlockEntityRenderer(SkyBlocks.SEARCHLIGHT_ENTITY.get(),
                    context -> new com.sablednah.cityworldcyberpunk.client.SearchlightRenderer());
            event.registerEntityRenderer(CyberEntities.RAT.get(), com.sablednah.cityworldcyberpunk.client.RatRenderer::new);
            event.registerEntityRenderer(CyberEntities.HOVER_CAR.get(), com.sablednah.cityworldcyberpunk.client.HoverCarRenderer::new);
            for (var train : CyberEntities.TRAINS.values())
                event.registerEntityRenderer(train.get(), com.sablednah.cityworldcyberpunk.client.RailTrainRenderer::new);
            event.registerEntityRenderer(CyberEntities.SEAT.get(), net.minecraft.client.renderer.entity.NoopRenderer::new);
            event.registerEntityRenderer(CyberEntities.HOLO_FIGURE.get(), com.sablednah.cityworldcyberpunk.client.HoloFigureRenderer::new);
            event.registerBlockEntityRenderer(HoloBlocks.ENTITY.get(),
                    context -> new com.sablednah.cityworldcyberpunk.client.HologramRenderer());
            event.registerBlockEntityRenderer(NeonSigns.SIGN_ENTITY.get(), NeonSignRenderers.Standing::new);
            event.registerBlockEntityRenderer(NeonSigns.HANGING_SIGN_ENTITY.get(), NeonSignRenderers.Hanging::new);
        });
        modEventBus.addListener(net.minecraftforge.eventbus.api.EventPriority.NORMAL, false, EntityRenderersEvent.RegisterLayerDefinitions.class, event -> event.registerLayerDefinition(
                com.sablednah.cityworldcyberpunk.client.RatModel.LAYER, com.sablednah.cityworldcyberpunk.client.RatModel::createBodyLayer));
        modEventBus.addListener(net.minecraftforge.eventbus.api.EventPriority.NORMAL, false, EntityRenderersEvent.RegisterLayerDefinitions.class, event -> {
            for (var design : java.util.stream.Stream.concat(com.sablednah.cityworldcyberpunk.client.HoverCarModel.DESIGNS.stream(),
                    com.sablednah.cityworldcyberpunk.client.HoverCarModel.MIRRORED.stream()).toList()) {
                event.registerLayerDefinition(design.body(), design.bodyMesh());
                event.registerLayerDefinition(design.glass(), design.glassMesh());
            }
        });
        modEventBus.addListener(net.minecraftforge.eventbus.api.EventPriority.NORMAL, false, EntityRenderersEvent.RegisterLayerDefinitions.class, event -> {
            for (var kind : com.sablednah.cityworldcyberpunk.entity.RailTrainEntity.Kind.values())
                event.registerLayerDefinition(com.sablednah.cityworldcyberpunk.client.RailTrainModel.layer(kind),
                        () -> com.sablednah.cityworldcyberpunk.client.RailTrainModel.mesh(kind));
        });
        // our raised track along a run Slash Rails has smoothed, which it would draw flat
        com.sablednah.cityworldcyberpunk.client.SmoothTrack.register(modEventBus);
        // 1.21.1: a car's and a train's glass is drawn once every entity has been; and nothing is registered for a seated
        // villager, whose model asks for itself (client/SeatedVillagers)
        com.sablednah.cityworldcyberpunk.client.LateGlass.listen();
        // 1.21.1: the car shells' boxes are turned as only the mod's own model loader can
        modEventBus.addListener(net.minecraftforge.eventbus.api.EventPriority.NORMAL, false, net.minecraftforge.client.event.ModelEvent.RegisterGeometryLoaders.class,
                com.sablednah.cityworldcyberpunk.client.TurnedModel::register);
        // the server's "show this cash machine" message puts up its screen
        com.sablednah.cityworldcyberpunk.atm.Atm.screen = com.sablednah.cityworldcyberpunk.client.AtmScreen::open;
        // the signs' textures (entity/signs/neon, entity/signs/hanging/neon) join the sign sheet
        modEventBus.addListener(net.minecraftforge.eventbus.api.EventPriority.NORMAL, false, FMLClientSetupEvent.class, event -> event.enqueueWork(() -> Sheets.addWoodType(NeonSigns.NEON)));
        // the pictures a billboard shows, read with the resources (and read again by F3+T)
        modEventBus.addListener(net.minecraftforge.eventbus.api.EventPriority.NORMAL, false, RegisterClientReloadListenersEvent.class, event -> event.registerReloadListener(new BillboardAds()));

        // video on a billboard, only with a media mod installed: its players are let go when nobody is looking
        net.minecraftforge.common.MinecraftForge.EVENT_BUS.addListener((TickEvent.ClientTickEvent event) -> {
            if (event.phase == TickEvent.Phase.END)
                com.sablednah.cityworldcyberpunk.client.VideoScreens.tick();
        });
        net.minecraftforge.common.MinecraftForge.EVENT_BUS.addListener(net.minecraftforge.eventbus.api.EventPriority.NORMAL, false, net.minecraftforge.client.event.ClientPlayerNetworkEvent.LoggingOut.class,
                event -> com.sablednah.cityworldcyberpunk.client.VideoScreens.releaseAll());

        // "Steady lights" (Mods > CityWorld: Cyberpunk > Config): the mod's flickering and blinking textures are
        // swapped for still ones by a resource pack inside this jar, laid over everything while the choice is on
        // and gone when it is off; the screens' renderer reads the same choice.
        // (1.20.1: Forge has no config screen of its own to offer, so the choice is made in
        // config/cityworld_cyberpunk-client.toml, read again when the file changes)
        ModLoadingContext.get().registerConfig(ModConfig.Type.CLIENT, ClientOptions.SPEC);
        com.sablednah.cityworldcyberpunk.client.ChemicalLooks.init(modEventBus);
        modEventBus.addListener(net.minecraftforge.eventbus.api.EventPriority.NORMAL, false, ModConfigEvent.Loading.class, event -> ClientOptions.changed());
        modEventBus.addListener(net.minecraftforge.eventbus.api.EventPriority.NORMAL, false, ModConfigEvent.Reloading.class, event -> {
            ClientOptions.changed();
            Minecraft minecraft = Minecraft.getInstance();
            minecraft.execute(() -> {
                if (ClientOptions.steady() != steadyApplied)
                    minecraft.reloadResourcePacks();
            });
        });
        modEventBus.addListener(net.minecraftforge.eventbus.api.EventPriority.NORMAL, false, AddPackFindersEvent.class, event -> {
            if (event.getPackType() != PackType.CLIENT_RESOURCES)
                return;
            String id = "mod/" + CyberpunkMod.MODID + ":steady_lights";
            // (1.20.1: a mod file hands out a path into itself, and a pack is read from the path; hidden from the
            // resource pack screen by its info, as Forge hides a mod's own pack)
            var folder = ModList.get().getModFileById(CyberpunkMod.MODID).getFile().findResource("resourcepacks/steady_lights");
            Pack hidden = Pack.create(id, Component.literal("CityWorld: Cyberpunk steady lights"), true,
                    name -> new PathPackResources(name, folder, true),
                    new Pack.Info(Component.literal("CityWorld: Cyberpunk - steady lights"), 15, 15, FeatureFlagSet.of(), true),
                    PackType.CLIENT_RESOURCES, Pack.Position.TOP, true, PackSource.BUILT_IN);
            // asked afresh at every reload of the packs: there while the choice is on
            event.addRepositorySource(consumer -> {
                steadyApplied = ClientOptions.steady();
                if (steadyApplied)
                    consumer.accept(hidden);
            });
        });
    }
}
