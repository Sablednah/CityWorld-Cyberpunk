package com.sablednah.cityworldcyberpunk;

import com.sablednah.cityworldcyberpunk.atm.Atm;
import com.sablednah.cityworldcyberpunk.client.AtmScreen;
import com.sablednah.cityworldcyberpunk.client.BillboardAds;
import com.sablednah.cityworldcyberpunk.client.BillboardRenderer;
import com.sablednah.cityworldcyberpunk.client.CableRenderer;
import com.sablednah.cityworldcyberpunk.client.ChemicalLooks;
import com.sablednah.cityworldcyberpunk.client.ClientOptions;
import com.sablednah.cityworldcyberpunk.client.HoloFigureRenderer;
import com.sablednah.cityworldcyberpunk.client.HologramRenderer;
import com.sablednah.cityworldcyberpunk.client.HoverCarModel;
import com.sablednah.cityworldcyberpunk.client.HoverCarRenderer;
import com.sablednah.cityworldcyberpunk.client.NeonSignRenderers;
import com.sablednah.cityworldcyberpunk.client.RailTrainModel;
import com.sablednah.cityworldcyberpunk.client.RailTrainRenderer;
import com.sablednah.cityworldcyberpunk.client.RatModel;
import com.sablednah.cityworldcyberpunk.client.RatRenderer;
import com.sablednah.cityworldcyberpunk.client.SearchlightRenderer;
import com.sablednah.cityworldcyberpunk.client.SmoothTrack;
import com.sablednah.cityworldcyberpunk.client.VideoScreens;
import com.sablednah.cityworldcyberpunk.entity.RailTrainEntity;
import com.sablednah.cityworldcyberpunk.client.LateGlass;
import com.sablednah.cityworldcyberpunk.platform.IEventBus;
import com.sablednah.cityworldcyberpunk.platform.NeoForge;
import com.sablednah.cityworldcyberpunk.platform.client.BlockLayers;
import com.sablednah.cityworldcyberpunk.platform.client.FMLClientSetupEvent;
import com.sablednah.cityworldcyberpunk.platform.client.RegisterClientExtensionsEvent;
import com.sablednah.cityworldcyberpunk.platform.client.RegisterClientPayloadHandlersEvent;
import com.sablednah.cityworldcyberpunk.platform.client.RegisterColorHandlersEvent;
import com.sablednah.cityworldcyberpunk.platform.client.Reloader;
import com.sablednah.cityworldcyberpunk.platform.client.RenderLevelStageEvent;
import com.sablednah.cityworldcyberpunk.sign.NeonSigns;

import net.fabricmc.api.ClientModInitializer;
import net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents;
import net.fabricmc.fabric.api.client.networking.v1.ClientPlayConnectionEvents;
import net.fabricmc.fabric.api.client.rendering.v1.EntityModelLayerRegistry;
import net.fabricmc.fabric.api.client.rendering.v1.EntityRendererRegistry;
import net.fabricmc.fabric.api.client.rendering.v1.WorldRenderEvents;
import net.fabricmc.fabric.api.resource.ResourceManagerHelper;
import net.minecraft.client.renderer.blockentity.BlockEntityRenderers;
import net.minecraft.client.renderer.entity.NoopRenderer;
import net.minecraft.server.packs.PackType;

/**
 * The client half, Fabric's own entry point: renderers and meshes, billboard pictures and videos, the cash machine's screen,
 * the layer each block is drawn in and the steady-lights choice (which platform/client/SteadyLights brings to the game).
 * There is no settings screen on Fabric: the two files in config/. The signs' textures join the sign sheet by themselves
 * (Fabric puts every kind of wood there is on it).
 */
public class CyberpunkClient implements ClientModInitializer {

    @Override
    public void onInitializeClient() {
        readOptions();
        BlockEntityRenderers.register(CyberBlockEntities.CABLE.get(), context -> new CableRenderer());
        BlockEntityRenderers.register(CyberBlockEntities.BILLBOARD.get(), context -> new BillboardRenderer());
        BlockEntityRenderers.register(SkyBlocks.SEARCHLIGHT_ENTITY.get(), context -> new SearchlightRenderer());
        BlockEntityRenderers.register(HoloBlocks.ENTITY.get(), context -> new HologramRenderer());
        BlockEntityRenderers.register(NeonSigns.SIGN_ENTITY.get(), NeonSignRenderers.Standing::new);
        BlockEntityRenderers.register(NeonSigns.HANGING_SIGN_ENTITY.get(), NeonSignRenderers.Hanging::new);
        EntityRendererRegistry.register(CyberEntities.RAT.get(), RatRenderer::new);
        EntityRendererRegistry.register(CyberEntities.HOVER_CAR.get(), HoverCarRenderer::new);
        for (var train : CyberEntities.TRAINS.values())
            EntityRendererRegistry.register(train.get(), RailTrainRenderer::new);
        EntityRendererRegistry.register(CyberEntities.SEAT.get(), NoopRenderer::new);
        EntityRendererRegistry.register(CyberEntities.HOLO_FIGURE.get(), HoloFigureRenderer::new);

        EntityModelLayerRegistry.registerModelLayer(RatModel.LAYER, RatModel::createBodyLayer);
        for (var designs : java.util.List.of(HoverCarModel.DESIGNS, HoverCarModel.MIRRORED))
            for (var design : designs) {
                EntityModelLayerRegistry.registerModelLayer(design.body(), design.bodyMesh()::get);
                EntityModelLayerRegistry.registerModelLayer(design.glass(), design.glassMesh()::get);
            }
        for (var kind : RailTrainEntity.Kind.values())
            EntityModelLayerRegistry.registerModelLayer(RailTrainModel.layer(kind), () -> RailTrainModel.mesh(kind));

        BlockLayers.init();
        IEventBus modEventBus = new IEventBus();
        // our raised track along a run Slash Rails has smoothed, which it would draw flat
        SmoothTrack.register(modEventBus);
        ChemicalLooks.init(modEventBus);
        modEventBus.post(new RegisterClientExtensionsEvent());
        modEventBus.post(new FMLClientSetupEvent());
        modEventBus.post(new RegisterColorHandlersEvent.Item());
        // 1.21.1: a car's and a train's glass is drawn once every entity has been
        LateGlass.listen();
        WorldRenderEvents.AFTER_ENTITIES.register(
                context -> NeoForge.EVENT_BUS.post(new RenderLevelStageEvent(RenderLevelStageEvent.Stage.AFTER_ENTITIES)));

        // the server's "show this cash machine" message puts up its screen
        Atm.screen = AtmScreen::open;
        new RegisterClientPayloadHandlersEvent().all();
        // the pictures a billboard shows, read with the resources (and read again by F3+T)
        ResourceManagerHelper.get(PackType.CLIENT_RESOURCES).registerReloadListener(new Reloader("billboards", new BillboardAds()));

        // video on a billboard, only with a media mod installed: its players are let go when nobody is looking
        ClientTickEvents.END_CLIENT_TICK.register(minecraft -> VideoScreens.tick());
        ClientPlayConnectionEvents.DISCONNECT.register((connection, minecraft) -> minecraft.execute(VideoScreens::releaseAll));
    }

    /** The client's own settings file: read as the game starts, and again whenever it loads its resources (F3+T). */
    public static void readOptions() {
        ClientOptions.SPEC.load(CyberpunkMod.MODID + "-client.toml");
        ClientOptions.changed();
    }
}
