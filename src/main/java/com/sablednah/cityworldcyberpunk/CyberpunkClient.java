package com.sablednah.cityworldcyberpunk;

import java.util.Optional;

import com.sablednah.cityworldcyberpunk.client.BillboardAds;
import com.sablednah.cityworldcyberpunk.client.BillboardRenderer;
import com.sablednah.cityworldcyberpunk.client.CableRenderer;
import com.sablednah.cityworldcyberpunk.client.ClientOptions;
import com.sablednah.cityworldcyberpunk.client.NeonSignRenderers;
import com.sablednah.cityworldcyberpunk.sign.NeonSigns;

import net.minecraft.client.Minecraft;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.server.packs.PackLocationInfo;
import net.minecraft.server.packs.PackSelectionConfig;
import net.minecraft.server.packs.PackType;
import net.minecraft.server.packs.repository.KnownPack;
import net.minecraft.server.packs.repository.Pack;
import net.minecraft.server.packs.repository.PackSource;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.ModContainer;
import net.neoforged.fml.common.Mod;
import net.neoforged.fml.config.ModConfig;
import net.neoforged.fml.event.config.ModConfigEvent;
import net.neoforged.neoforge.client.event.AddClientReloadListenersEvent;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;
import net.neoforged.neoforge.client.gui.ConfigurationScreen;
import net.neoforged.neoforge.client.gui.IConfigScreenFactory;
import net.neoforged.neoforge.event.AddPackFindersEvent;
import net.neoforged.neoforge.resource.JarContentsPackResources;

/** The client half: renderers, the signs' place on the sign sheet, billboard pictures and the steady-lights choice. */
@Mod(value = CyberpunkMod.MODID, dist = Dist.CLIENT)
public class CyberpunkClient {

    /** What the resource packs were last built with: steady lights or not. */
    private static volatile boolean steadyApplied;

    public CyberpunkClient(IEventBus modEventBus, ModContainer container) {
        modEventBus.addListener(EntityRenderersEvent.RegisterRenderers.class, event -> {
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
        modEventBus.addListener(EntityRenderersEvent.RegisterLayerDefinitions.class, event -> event.registerLayerDefinition(
                com.sablednah.cityworldcyberpunk.client.RatModel.LAYER, com.sablednah.cityworldcyberpunk.client.RatModel::createBodyLayer));
        modEventBus.addListener(EntityRenderersEvent.RegisterLayerDefinitions.class, event -> {
            for (var design : java.util.stream.Stream.concat(com.sablednah.cityworldcyberpunk.client.HoverCarModel.DESIGNS.stream(),
                    com.sablednah.cityworldcyberpunk.client.HoverCarModel.MIRRORED.stream()).toList()) {
                event.registerLayerDefinition(design.body(), design.bodyMesh());
                event.registerLayerDefinition(design.glass(), design.glassMesh());
            }
        });
        modEventBus.addListener(EntityRenderersEvent.RegisterLayerDefinitions.class, event -> {
            for (var kind : com.sablednah.cityworldcyberpunk.entity.RailTrainEntity.Kind.values())
                event.registerLayerDefinition(com.sablednah.cityworldcyberpunk.client.RailTrainModel.layer(kind),
                        () -> com.sablednah.cityworldcyberpunk.client.RailTrainModel.mesh(kind));
        });
        // our raised track along a run Slash Rails has smoothed, which it would draw flat
        com.sablednah.cityworldcyberpunk.client.SmoothTrack.register(modEventBus);
        modEventBus.addListener(net.neoforged.neoforge.client.renderstate.RegisterRenderStateModifiersEvent.class,
                com.sablednah.cityworldcyberpunk.client.SeatedVillagers::register);
        // 26.x (26.2+): a sign's board is a block model now (blockstates and models written by scripts/text_signs.py), so
        // there is no sign sheet for the neon "wood" to join
        // 26.x (26.3): the wires' own render layer (client/CableRenderer.WIRE_PIPELINE)
        modEventBus.addListener(net.neoforged.neoforge.client.event.RegisterRenderPipelinesEvent.class,
                event -> event.registerPipeline(com.sablednah.cityworldcyberpunk.client.CableRenderer.WIRE_PIPELINE));
        // the server's "show this cash machine" message puts up its screen
        modEventBus.addListener(net.neoforged.neoforge.client.network.event.RegisterClientPayloadHandlersEvent.class,
                event -> event.register(com.sablednah.cityworldcyberpunk.atm.AtmPayloads.Open.TYPE,
                        com.sablednah.cityworldcyberpunk.client.AtmScreen::open));
        // the pictures a billboard shows, read with the resources (and read again by F3+T)
        modEventBus.addListener(AddClientReloadListenersEvent.class, event -> event.addListener(
                Identifier.fromNamespaceAndPath(CyberpunkMod.MODID, "billboards"), new BillboardAds()));

        // video on a billboard, only with a media mod installed: its players are let go when nobody is looking
        net.neoforged.neoforge.common.NeoForge.EVENT_BUS.addListener(net.neoforged.neoforge.client.event.ClientTickEvent.Post.class,
                event -> com.sablednah.cityworldcyberpunk.client.VideoScreens.tick());
        net.neoforged.neoforge.common.NeoForge.EVENT_BUS.addListener(
                net.neoforged.neoforge.client.event.ClientPlayerNetworkEvent.LoggingOut.class,
                event -> com.sablednah.cityworldcyberpunk.client.VideoScreens.releaseAll());

        // "Steady lights" (Mods > CityWorld: Cyberpunk > Config): the mod's flickering and blinking textures are
        // swapped for still ones by a resource pack inside this jar, laid over everything while the choice is on
        // and gone when it is off; the screens' renderer reads the same choice.
        container.registerConfig(ModConfig.Type.CLIENT, ClientOptions.SPEC);
        com.sablednah.cityworldcyberpunk.client.ChemicalLooks.init(modEventBus);
        container.registerExtensionPoint(IConfigScreenFactory.class, ConfigurationScreen::new);
        modEventBus.addListener(ModConfigEvent.Loading.class, event -> ClientOptions.changed());
        modEventBus.addListener(ModConfigEvent.Reloading.class, event -> {
            ClientOptions.changed();
            Minecraft minecraft = Minecraft.getInstance();
            minecraft.execute(() -> {
                if (ClientOptions.steady() != steadyApplied)
                    minecraft.reloadResourcePacks();
            });
        });
        modEventBus.addListener(AddPackFindersEvent.class, event -> {
            if (event.getPackType() != PackType.CLIENT_RESOURCES)
                return;
            var info = container.getModInfo();
            String id = "mod/" + CyberpunkMod.MODID + ":steady_lights";
            Pack pack = Pack.readMetaAndCreate(
                    new PackLocationInfo(id, Component.literal("CityWorld: Cyberpunk steady lights"), PackSource.BUILT_IN,
                            Optional.of(new KnownPack("neoforge", id, info.getVersion().toString()))),
                    new JarContentsPackResources.JarContentsResourcesSupplier(
                            info.getOwningFile().getFile().getContents(), "resourcepacks/steady_lights"),
                    PackType.CLIENT_RESOURCES, new PackSelectionConfig(true, Pack.Position.TOP, true));
            if (pack == null) {
                CyberpunkMod.LOGGER.warn("The steady-lights resource pack is missing from the jar");
                return;
            }
            Pack hidden = pack.hidden();
            // asked afresh at every reload of the packs: there while the choice is on
            event.addRepositorySource(consumer -> {
                steadyApplied = ClientOptions.steady();
                if (steadyApplied)
                    consumer.accept(hidden);
            });
        });
    }
}
