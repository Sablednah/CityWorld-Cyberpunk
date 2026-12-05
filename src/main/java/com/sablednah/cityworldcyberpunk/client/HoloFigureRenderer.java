package com.sablednah.cityworldcyberpunk.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.sablednah.cityworldcyberpunk.entity.HoloFigureEntity;

import net.minecraft.client.Minecraft;
import net.minecraft.client.model.EntityModel;
import net.minecraft.client.model.geom.ModelLayers;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.model.player.PlayerModel;
import net.minecraft.client.renderer.PlayerSkinRenderCache;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.LivingEntityRenderer;
import net.minecraft.client.renderer.entity.state.AvatarRenderState;
import net.minecraft.client.renderer.entity.state.LivingEntityRenderState;
import net.minecraft.client.renderer.rendertype.RenderType;
import net.minecraft.client.renderer.rendertype.RenderTypes;
import net.minecraft.client.renderer.state.level.CameraRenderState;
import net.minecraft.client.resources.DefaultPlayerSkin;
import net.minecraft.resources.Identifier;
import net.minecraft.util.ARGB;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.player.PlayerModelType;
import net.minecraft.world.entity.player.PlayerSkin;

/**
 * Draws a figure of light: the player model in the skin its profile names, lit from within, blue, see-through. It
 * breathes as the hologram blocks do, and holds still with "Steady lights" on. The skin is looked up the way a
 * player's head's is (the client's skin cache, by the profile); until it arrives the figure wears the default one.
 *
 * <p>Its render state is NOT an {@link AvatarRenderState}: the game hands every state of that type to its own
 * player renderer, whatever renderer made it (the first cut of this drew an ordinary solid player). So the state
 * carries one inside it, for the player model to pose from, and {@link Figure} passes that on.</p>
 */
public class HoloFigureRenderer extends LivingEntityRenderer<HoloFigureEntity, HoloFigureRenderer.State, HoloFigureRenderer.Figure> {

    public static class State extends LivingEntityRenderState {
        /** What the player model poses from: a figure standing still. */
        final AvatarRenderState stance = new AvatarRenderState();
        PlayerSkin skin = DefaultPlayerSkin.getDefaultSkin();
        float alpha = 0.42F;
    }

    /** The player model, taking this renderer's state. */
    public static class Figure extends EntityModel<State> {
        private final PlayerModel player;

        Figure(ModelPart root, boolean slim) {
            super(root);
            player = new PlayerModel(root, slim);
        }

        @Override
        public void setupAnim(State state) {
            player.setupAnim(state.stance);
        }
    }

    private final Figure wide, slim;

    public HoloFigureRenderer(EntityRendererProvider.Context context) {
        super(context, new Figure(context.bakeLayer(ModelLayers.PLAYER), false), 0.0F);
        wide = model;
        slim = new Figure(context.bakeLayer(ModelLayers.PLAYER_SLIM), true);
    }

    @Override
    public State createRenderState() {
        return new State();
    }

    @Override
    public void extractRenderState(HoloFigureEntity figure, State state, float partialTick) {
        super.extractRenderState(figure, state, partialTick);
        state.skin = Minecraft.getInstance().playerSkinRenderCache().lookup(figure.profile())
                .getNow(java.util.Optional.empty()).map(PlayerSkinRenderCache.RenderInfo::playerSkin)
                .orElse(DefaultPlayerSkin.getDefaultSkin());
        state.stance.skin = state.skin;
        long ticks = ClientOptions.steady() ? -1 : figure.level().getGameTime();
        state.alpha = ticks < 0 ? 0.42F : 0.42F + 0.07F * Mth.sin((ticks + figure.getId() * 37) * (Mth.TWO_PI / 120F));
    }

    @Override
    public void submit(State state, PoseStack pose, SubmitNodeCollector collector, CameraRenderState camera) {
        model = state.skin.model() == PlayerModelType.SLIM ? slim : wide;
        super.submit(state, pose, collector, camera);
    }

    @Override
    public Identifier getTextureLocation(State state) {
        return state.skin.body().texturePath();
    }

    @Override
    protected RenderType getRenderType(State state, boolean visible, boolean translucent, boolean glowing) {
        return visible || translucent ? RenderTypes.entityTranslucentEmissive(getTextureLocation(state)) : null;
    }

    @Override
    protected int getModelTint(State state) {
        return ARGB.color(Mth.clamp((int) (state.alpha * 255), 0, 255), 150, 222, 255);
    }

    @Override
    protected boolean shouldShowName(HoloFigureEntity figure, double distance) {
        return false;
    }
}
