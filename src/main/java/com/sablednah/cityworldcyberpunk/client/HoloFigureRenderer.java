package com.sablednah.cityworldcyberpunk.client;

import java.util.Map;
import java.util.UUID;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.ConcurrentHashMap;

import com.mojang.authlib.GameProfile;
import com.mojang.authlib.minecraft.MinecraftProfileTexture;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.sablednah.cityworldcyberpunk.entity.HoloFigureEntity;

import net.minecraft.Util;
import net.minecraft.client.Minecraft;
import net.minecraft.client.model.PlayerModel;
import net.minecraft.client.model.geom.ModelLayers;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.LivingEntityRenderer;
import net.minecraft.client.resources.DefaultPlayerSkin;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;

/**
 * Draws a figure of light: the player model in the skin its profile names, lit from within, blue, see-through. It
 * breathes as the hologram blocks do, and holds still with "Steady lights" on. The skin is looked up the way a
 * player's head's is (the client's skin cache, by the profile); until it arrives the figure wears the default one.
 *
 * <p><b>1.21.1:</b> no render states on this line, and nothing hands a renderer a tint for its model: the figure's
 * model is the player's, taught to stand still and to draw in the colour this renderer gives it ({@link Figure}).
 * A profile that is only an id or only a name is completed the way a player's head completes its own on this line
 * ({@code ResolvableProfile.resolve}: the game's own lookup, asked once a profile and remembered).</p>
 *
 * <p><b>1.20.1:</b> a figure carries an id and a name (no profile kind of entity data on this line). The skin is
 * found as a player's head finds one here: the profile's textures from the game's session service (by id, once a
 * player, off the render thread, remembered), then the skin manager.</p>
 */
public class HoloFigureRenderer extends LivingEntityRenderer<HoloFigureEntity, HoloFigureRenderer.Figure> {

    /** The player model, standing still, drawn in the tint it was last given. */
    public static class Figure extends PlayerModel<HoloFigureEntity> {
        float red = 1, green = 1, blue = 1, alpha = 1;

        Figure(ModelPart root, boolean slim) {
            super(root, slim);
        }

        @Override
        public void setupAnim(HoloFigureEntity figure, float limbSwing, float limbSwingAmount, float ageInTicks, float headYaw,
                float headPitch) {
            super.setupAnim(figure, 0, 0, 0, 0, 0); // a figure standing still
        }

        @Override
        public void renderToBuffer(PoseStack pose, VertexConsumer buffer, int light, int overlay, float r, float g, float b,
                float a) {
            super.renderToBuffer(pose, buffer, light, overlay, red, green, blue, alpha);
        }
    }

    /** A skin found: its texture, and whether it is drawn on the slim arms. */
    private record Skin(ResourceLocation texture, boolean slim) {
    }

    private final Figure wide, slim;
    /** Each player a figure has been of, their profile filled in by the session service (or being). */
    private static final Map<UUID, CompletableFuture<GameProfile>> FILLED = new ConcurrentHashMap<>();

    public HoloFigureRenderer(EntityRendererProvider.Context context) {
        super(context, new Figure(context.bakeLayer(ModelLayers.PLAYER), false), 0.0F);
        wide = model;
        slim = new Figure(context.bakeLayer(ModelLayers.PLAYER_SLIM), true);
    }

    private static Skin fallback(HoloFigureEntity figure) {
        UUID id = figure.profileId().orElse(figure.getUUID());
        return new Skin(DefaultPlayerSkin.getDefaultSkin(id), "slim".equals(DefaultPlayerSkin.getSkinModelName(id)));
    }

    private Skin skin(HoloFigureEntity figure) {
        if (figure.profileId().isEmpty())
            return fallback(figure); // nobody's profile, or a name alone: nothing to look up by
        UUID id = figure.profileId().get();
        String name = figure.profileName().isEmpty() ? null : figure.profileName();
        GameProfile whole = FILLED.computeIfAbsent(id, key -> CompletableFuture.supplyAsync(
                () -> Minecraft.getInstance().getMinecraftSessionService().fillProfileProperties(new GameProfile(key, name), false),
                Util.backgroundExecutor())).getNow(null);
        if (whole == null)
            return fallback(figure);
        var skins = Minecraft.getInstance().getSkinManager().getInsecureSkinInformation(whole);
        MinecraftProfileTexture texture = skins.get(MinecraftProfileTexture.Type.SKIN);
        if (texture == null)
            return fallback(figure);
        return new Skin(Minecraft.getInstance().getSkinManager().registerTexture(texture, MinecraftProfileTexture.Type.SKIN),
                "slim".equals(texture.getMetadata("model")));
    }

    @Override
    public void render(HoloFigureEntity figure, float yaw, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        model = skin(figure).slim() ? slim : wide;
        long ticks = ClientOptions.steady() ? -1 : figure.level().getGameTime();
        float alpha = ticks < 0 ? 0.42F : 0.42F + 0.07F * Mth.sin((ticks + figure.getId() * 37) * (Mth.TWO_PI / 120F));
        model.red = 150 / 255F;
        model.green = 222 / 255F;
        model.blue = 1;
        model.alpha = Mth.clamp(alpha, 0, 1);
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
