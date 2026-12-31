package com.sablednah.cityworldcyberpunk.client;

import java.util.EnumMap;
import java.util.Map;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import com.sablednah.cityworldcyberpunk.CyberpunkMod;
import com.sablednah.cityworldcyberpunk.entity.RailTrainEntity;

import net.minecraft.client.model.geom.ModelLayers;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.entity.AbstractMinecartRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.state.EntityRenderState;
import net.minecraft.client.renderer.entity.state.MinecartRenderState;
import net.minecraft.client.renderer.rendertype.RenderTypes;
import net.minecraft.client.renderer.state.level.CameraRenderState;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.Identifier;
import net.minecraft.util.Mth;
import net.minecraft.util.LightCoordsUtil;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

/**
 * Draws a train where the track has it. It is the minecart's renderer underneath for one thing: that renderer
 * works out, each frame, where on the rail the cart is and the points on the rail just before and behind it
 * (which give the turn at a corner and the tilt on a slope), and that working is used here as it stands. The
 * minecart's own model is never drawn; a train's is, and since a rail has no front, the train's nose goes to
 * whichever way along the rail its heading is nearer (RailTrainEntity).
 */
public class RailTrainRenderer extends AbstractMinecartRenderer<RailTrainEntity, RailTrainRenderer.State> {

    public static class State extends MinecartRenderState {
        RailTrainEntity.Kind kind = RailTrainEntity.Kind.MAGLEV_TRAIN;
        /** Its heading along the ground, and whether the track under it climbs that way (1), is level or falls (-1). */
        double forwardX, forwardZ = 1.0;
        int climb;
        /** How far open the doors of its right and of its left are, 0 to 1. */
        float openRight, openLeft;
    }

    /** A kind's three parts, each a model of its own so each is drawn its own way. */
    private record Parts(RailTrainModel body, RailTrainModel lights, RailTrainModel glass, Identifier skin) {
    }

    private final Map<RailTrainEntity.Kind, Parts> parts = new EnumMap<>(RailTrainEntity.Kind.class);

    public RailTrainRenderer(EntityRendererProvider.Context context) {
        super(context, ModelLayers.MINECART); // (the minecart's model, which the renderer under this one insists on)
        shadowRadius = 0.9F;
        for (RailTrainEntity.Kind kind : RailTrainEntity.Kind.values()) {
            ModelPart mesh = context.bakeLayer(RailTrainModel.layer(kind));
            float slide = RailTrainMeshes.slide(kind.id);
            parts.put(kind, new Parts(new RailTrainModel(mesh.getChild("body"), slide), new RailTrainModel(mesh.getChild("lights"), slide),
                    new RailTrainModel(mesh.getChild("glass"), slide),
                    Identifier.fromNamespaceAndPath(CyberpunkMod.MODID, "textures/entity/train/" + kind.family + ".png")));
        }
    }

    @Override
    public State createRenderState() {
        return new State();
    }

    @Override
    public void extractRenderState(RailTrainEntity train, State state, float partialTick) {
        super.extractRenderState(train, state, partialTick);
        state.kind = train.kind();
        Vec3 forward = train.forward();
        state.forwardX = forward.x;
        state.forwardZ = forward.z;
        state.climb = train.climb();
        state.openRight = train.doorsOpen(true, partialTick);
        state.openLeft = train.doorsOpen(false, partialTick);
    }

    @Override
    public void submit(State state, PoseStack pose, SubmitNodeCollector collector, CameraRenderState camera) {
        // what every entity's renderer does before its own drawing (the minecart's goes on to draw a minecart, so
        // it is not called): a leash, a name
        if (state.leashStates != null) {
            for (EntityRenderState.LeashState leash : state.leashStates)
                collector.submitLeash(pose, leash);
        }
        submitNameDisplay(state, pose, collector, camera);

        pose.pushPose();
        // The way its nose points, as a direction in the world. Off the track (or under the game's experimental
        // minecart rules, which give no points on the rail) that is its heading, tipped as the rail under it is.
        double x = state.forwardX, y = state.climb, z = state.forwardZ;
        if (!state.isNewRender && state.posOnRail != null && state.frontPos != null && state.backPos != null) {
            // on the track: stood on the rail's line, and pointed along it (as the minecart's renderer does)
            pose.translate(state.posOnRail.x - state.x, (state.frontPos.y + state.backPos.y) / 2.0 - state.y,
                    state.posOnRail.z - state.z);
            Vec3 along = state.frontPos.subtract(state.backPos);
            if (along.lengthSqr() > 1.0E-8) {
                boolean about = along.x * state.forwardX + along.z * state.forwardZ < 0;
                x = about ? -along.x : along.x;
                y = about ? -along.y : along.y;
                z = about ? -along.z : along.z;
            }
        }
        float yaw = (float) (Mth.atan2(-x, z) * Mth.RAD_TO_DEG);
        float pitch = (float) (Mth.atan2(y, Math.sqrt(x * x + z * z)) * Mth.RAD_TO_DEG);
        // as any entity's model is stood up: turned to its yaw, then (nose toward -z, up +y) a turn about +x lifts
        // the nose
        pose.rotate(Axis.YP.rotationDegrees(180.0F - yaw));
        pose.rotate(Axis.XP.rotationDegrees(pitch));
        if (state.hurtTime > 0.0F) {
            // hit, it rocks on the rail as a minecart does, a quarter as far: it is a good deal heavier
            pose.rotate(Axis.ZP.rotationDegrees(Mth.sin(state.hurtTime) * state.hurtTime * state.damageTime / 40.0F * state.hurtDir));
        }
        pose.scale(-1.0F, -1.0F, 1.0F);
        pose.translate(0.0F, -1.501F, 0.0F);

        Parts kind = parts.get(state.kind);
        collector.submitModel(kind.body, state, pose, kind.body.renderType(kind.skin), state.lightCoords, OverlayTexture.NO_OVERLAY,
                state.outlineColor);
        // the strips and lamps are lit whatever the light they stand in
        collector.submitModel(kind.lights, state, pose, kind.lights.renderType(kind.skin), LightCoordsUtil.FULL_BRIGHT,
                OverlayTexture.NO_OVERLAY, state.outlineColor);
        // the windows, see-through, after every solid thing: so whoever rides is seen through them and not cut
        // out by them (as the hover car's glass is drawn)
        // (this pass of the game's because it writes no depth: water, ice and stained glass are drawn after it, and with
        // entityTranslucent none of them was to be seen through a window)
        collector.order(1).submitModel(kind.glass, state, pose, RenderTypes.bannerPattern(kind.skin), state.lightCoords,
                OverlayTexture.NO_OVERLAY, -1, null, state.outlineColor);
        pose.popPose();
    }

    /**
     * It is a good deal longer and wider than the box the game collides, and the maglev's roof is higher: not
     * dropped from view while its ends still show (a maglev car on a bend reaches 2.1 blocks from its middle).
     */
    @Override
    protected AABB getBoundingBoxForCulling(RailTrainEntity train, float partialTicks) {
        return super.getBoundingBoxForCulling(train, partialTicks).inflate(1.8, 1.0, 1.8);
    }
}
