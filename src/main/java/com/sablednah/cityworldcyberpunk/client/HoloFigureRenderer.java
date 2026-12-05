package com.sablednah.cityworldcyberpunk.client;

import java.util.Map;
import java.util.WeakHashMap;
import java.util.concurrent.CompletableFuture;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.sablednah.cityworldcyberpunk.entity.HoloFigureEntity;

import net.minecraft.client.Minecraft;
import net.minecraft.client.model.PlayerModel;
import net.minecraft.client.model.geom.ModelLayers;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.LivingEntityRenderer;
import net.minecraft.client.resources.DefaultPlayerSkin;
import net.minecraft.client.resources.PlayerSkin;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.FastColor;
import net.minecraft.util.Mth;
import net.minecraft.world.item.component.ResolvableProfile;

/**
 * Draws a figure of light: the player model in the skin its profile names, lit from within, blue, see-through. It
 * breathes as the hologram blocks do, and holds still with "Steady lights" on. The skin is looked up the way a
 * player's head's is (the client's skin cache, by the profile); until it arrives the figure wears the default one.
 *
 * <p><b>1.21.1:</b> no render states on this line, and nothing hands a renderer a tint for its model: the figure's
 * model is the player's, taught to stand still and to draw in the colour this renderer gives it ({@link Figure}).
 * A profile that is only an id or only a name is completed the way a player's head completes its own on this line
 * ({@code ResolvableProfile.resolve}: the game's own lookup, asked once a profile and remembered).</p>
 */
public class HoloFigureRenderer extends LivingEntityRenderer<HoloFigureEntity, HoloFigureRenderer.Figure> {

    /** The player model, standing still, drawn in the tint it was last given. */
    public static class Figure extends PlayerModel<HoloFigureEntity> {
        int tint = -1;

        Figure(ModelPart root, boolean slim) {
            super(root, slim);
        }

        @Override
        public void setupAnim(HoloFigureEntity figure, float limbSwing, float limbSwingAmount, float ageInTicks, float headYaw,
                float headPitch) {
            super.setupAnim(figure, 0, 0, 0, 0, 0); // a figure standing still
        }

        @Override
        public void renderToBuffer(PoseStack pose, VertexConsumer buffer, int light, int overlay, int colour) {
            super.renderToBuffer(pose, buffer, light, overlay, tint);
        }
    }

    private final Figure wide, slim;
    /** Each profile a figure has carried, completed (or being completed) by the game. */
    private final Map<ResolvableProfile, CompletableFuture<ResolvableProfile>> resolved = new WeakHashMap<>();

    public HoloFigureRenderer(EntityRendererProvider.Context context) {
        super(context, new Figure(context.bakeLayer(ModelLayers.PLAYER), false), 0.0F);
        wide = model;
        slim = new Figure(context.bakeLayer(ModelLayers.PLAYER_SLIM), true);
    }

    private PlayerSkin skin(HoloFigureEntity figure) {
        ResolvableProfile profile = figure.profile();
        if (profile.name().isEmpty() && profile.id().isEmpty())
            return DefaultPlayerSkin.get(figure.getUUID()); // nobody's profile: nothing to look up
        ResolvableProfile whole = resolved.computeIfAbsent(profile, ResolvableProfile::resolve).getNow(null);
        return whole == null ? DefaultPlayerSkin.get(figure.getUUID())
                : Minecraft.getInstance().getSkinManager().getInsecureSkin(whole.gameProfile());
    }

    @Override
    public void render(HoloFigureEntity figure, float yaw, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        model = skin(figure).model() == PlayerSkin.Model.SLIM ? slim : wide;
        long ticks = ClientOptions.steady() ? -1 : figure.level().getGameTime();
        float alpha = ticks < 0 ? 0.42F : 0.42F + 0.07F * Mth.sin((ticks + figure.getId() * 37) * (Mth.TWO_PI / 120F));
        model.tint = FastColor.ARGB32.color(Mth.clamp((int) (alpha * 255), 0, 255), 150, 222, 255);
        super.render(figure, yaw, partialTick, pose, buffers, light);
    }

    @Override
    public ResourceLocation getTextureLocation(HoloFigureEntity figure) {
        return skin(figure).texture();
    }

    @Override
    protected RenderType getRenderType(HoloFigureEntity figure, boolean visible, boolean translucent, boolean glowing) {
        return visible || translucent ? RenderType.entityTranslucentEmissive(getTextureLocation(figure)) : null;
    }

    @Override
    protected boolean shouldShowName(HoloFigureEntity figure) {
        return false;
    }
}
