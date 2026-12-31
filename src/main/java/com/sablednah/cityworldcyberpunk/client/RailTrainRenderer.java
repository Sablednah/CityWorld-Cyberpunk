package com.sablednah.cityworldcyberpunk.client;

import java.util.EnumMap;
import java.util.Map;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import com.sablednah.cityworldcyberpunk.CyberpunkMod;
import com.sablednah.cityworldcyberpunk.entity.RailTrainEntity;

import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.phys.Vec3;

/**
 * Draws a train where the track has it. Where on the rail it is each frame, and the points on the rail just before
 * and behind it (which give the turn at a corner and the tilt on a slope), are worked out as the game's minecart
 * renderer does (1.21.1: that renderer works them out and draws a minecart in one go, so its few lines are here). A
 * rail has no front: the train's nose goes to whichever way along the rail its heading is nearer (RailTrainEntity).
 */
public class RailTrainRenderer extends EntityRenderer<RailTrainEntity> {

    /** A kind's three parts, each a model of its own so each is drawn its own way. */
    private record Parts(RailTrainModel body, RailTrainModel lights, RailTrainModel glass, ResourceLocation skin) {
    }

    private final Map<RailTrainEntity.Kind, Parts> parts = new EnumMap<>(RailTrainEntity.Kind.class);

    public RailTrainRenderer(EntityRendererProvider.Context context) {
        super(context);
        shadowRadius = 0.9F;
        for (RailTrainEntity.Kind kind : RailTrainEntity.Kind.values()) {
            ModelPart mesh = context.bakeLayer(RailTrainModel.layer(kind));
            float slide = RailTrainMeshes.slide(kind.id);
            parts.put(kind, new Parts(new RailTrainModel(mesh.getChild("body"), slide), new RailTrainModel(mesh.getChild("lights"), slide),
                    new RailTrainModel(mesh.getChild("glass"), slide),
                    new ResourceLocation(CyberpunkMod.MODID, "textures/entity/train/" + kind.family + ".png")));
        }
    }

    /** How far along the rail either way the two points are that give its line (the game's own number). */
    private static final double EITHER_WAY = 0.3F;

    @Override
    public void render(RailTrainEntity train, float entityYaw, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        super.render(train, entityYaw, partialTick, pose, buffers, light); // (a leash, a name)

        pose.pushPose();
        // The way its nose points, as a direction in the world. Off the track that is its heading, tipped as the rail
        // under it is.
        Vec3 forward = train.forward();
        double x = forward.x, y = train.climb(), z = forward.z;
        double atX = Mth.lerp(partialTick, train.xOld, train.getX()), atY = Mth.lerp(partialTick, train.yOld, train.getY()),
                atZ = Mth.lerp(partialTick, train.zOld, train.getZ());
        Vec3 onRail = train.getPos(atX, atY, atZ);
        if (onRail != null) {
            // on the track: stood on the rail's line, and pointed along it (as the minecart's renderer does)
            Vec3 front = train.getPosOffs(atX, atY, atZ, EITHER_WAY), back = train.getPosOffs(atX, atY, atZ, -EITHER_WAY);
            if (front == null)
                front = onRail;
            if (back == null)
                back = onRail;
            pose.translate(onRail.x - atX, (front.y + back.y) / 2.0 - atY, onRail.z - atZ);
            Vec3 along = front.subtract(back);
            if (along.lengthSqr() > 1.0E-8) {
                boolean about = along.x * forward.x + along.z * forward.z < 0;
                x = about ? -along.x : along.x;
                y = about ? -along.y : along.y;
                z = about ? -along.z : along.z;
            }
        }
        float yaw = (float) (Mth.atan2(-x, z) * Mth.RAD_TO_DEG);
        float pitch = (float) (Mth.atan2(y, Math.sqrt(x * x + z * z)) * Mth.RAD_TO_DEG);
        // as any entity's model is stood up: turned to its yaw, then (nose toward -z, up +y) a turn about +x lifts
        // the nose
        pose.mulPose(Axis.YP.rotationDegrees(180.0F - yaw));
        pose.mulPose(Axis.XP.rotationDegrees(pitch));
        float hurtTime = train.getHurtTime() - partialTick, damage = Math.max(train.getDamage() - partialTick, 0.0F);
        if (hurtTime > 0.0F) {
            // hit, it rocks on the rail as a minecart does, a quarter as far: it is a good deal heavier
            pose.mulPose(Axis.ZP.rotationDegrees(Mth.sin(hurtTime) * hurtTime * damage / 40.0F * train.getHurtDir()));
        }
        pose.scale(-1.0F, -1.0F, 1.0F);
        pose.translate(0.0F, -1.501F, 0.0F);

        Parts kind = parts.get(train.kind());
        kind.body.pose(train, partialTick);
        kind.body.renderToBuffer(pose, buffers.getBuffer(kind.body.renderType(kind.skin)), light, OverlayTexture.NO_OVERLAY, 1.0F, 1.0F, 1.0F, 1.0F);
        // the strips and lamps are lit whatever the light they stand in
        kind.lights.pose(train, partialTick);
        kind.lights.renderToBuffer(pose, buffers.getBuffer(kind.lights.renderType(kind.skin)), LightTexture.FULL_BRIGHT,
                OverlayTexture.NO_OVERLAY, 1.0F, 1.0F, 1.0F, 1.0F);
        // the windows, see-through, after every solid thing: so whoever rides is seen through them and not cut
        // out by them (as the hover car's glass is drawn)
        LateGlass.add(kind.glass, () -> kind.glass.pose(train, partialTick), kind.skin, pose, buffers, light, OverlayTexture.NO_OVERLAY);
        pose.popPose();
    }

    @Override
    public ResourceLocation getTextureLocation(RailTrainEntity train) {
        return parts.get(train.kind()).skin;
    }
}
