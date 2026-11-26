package com.sablednah.cityworldcyberpunk.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.math.Axis;
import com.sablednah.cityworldcyberpunk.block.BillboardBlockEntity;

import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.blockentity.BlockEntityRenderer;
import net.minecraft.client.renderer.blockentity.state.BlockEntityRenderState;
import net.minecraft.client.renderer.feature.ModelFeatureRenderer;
import net.minecraft.client.renderer.rendertype.RenderTypes;
import net.minecraft.client.renderer.state.CameraRenderState;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.resources.Identifier;
import net.minecraft.world.level.block.HorizontalDirectionalBlock;
import net.minecraft.world.phys.Vec3;

/**
 * Draws a billboard panel's piece of its screen's picture: the screen is the rectangle of panels this one is in
 * (BillboardBlockEntity.group), the picture one of BillboardAds picked for the screen's shape and place, the frame
 * by the world's clock, so every panel of a screen and every player shows the same one. Full bright. One screen in
 * four has a fault: every few seconds it dips twice (slower than three flashes a second, PLAN.md's rule); with
 * "steady lights" chosen nothing dips and a screen holds its first frame.
 */
public class BillboardRenderer implements BlockEntityRenderer<BillboardBlockEntity, BillboardRenderer.State> {

    public static class State extends BlockEntityRenderState {
        Direction facing = Direction.NORTH;
        Identifier texture;
        float u0, v0, u1, v1, bright = 1;
    }

    @Override
    public State createRenderState() {
        return new State();
    }

    @Override
    public void extractRenderState(BillboardBlockEntity panel, State state, float partialTick, Vec3 camera,
            ModelFeatureRenderer.CrumblingOverlay crumbling) {
        BlockEntityRenderState.extractBase(panel, state, crumbling);
        state.texture = null;
        var level = panel.getLevel();
        if (level == null || !state.blockState.hasProperty(HorizontalDirectionalBlock.FACING))
            return;
        state.facing = state.blockState.getValue(HorizontalDirectionalBlock.FACING);
        int[] g = panel.group();
        int left = g[0], down = g[1], wide = g[2], high = g[3];
        BlockPos origin = panel.getBlockPos().relative(state.facing.getClockWise(), left).below(down);
        int step = level.getBlockEntity(origin) instanceof BillboardBlockEntity first ? first.step() : 0;
        long seed = origin.asLong() * 31 + state.facing.get2DDataValue();
        if (VideoScreens.extract(panel, origin, state, left, down, wide, high))
            return;
        BillboardAds.Ad ad = BillboardAds.pick(wide, high, seed, step);
        if (ad == null)
            return;
        boolean steady = ClientOptions.steady();
        long ms = (long) ((level.getGameTime() + partialTick) * 50.0);
        int frame = steady ? 0 : (int) ((ms / ad.frameMs()) % ad.frames());
        // the middle of the picture, as much as the screen's shape shows
        float shape = wide / (float) high, cu = Math.min(1, shape / ad.aspect()), cv = Math.min(1, ad.aspect() / shape);
        float fu0 = 0.5F - cu / 2 + cu * left / wide, fu1 = 0.5F - cu / 2 + cu * (left + 1) / wide;
        float fv0 = 0.5F - cv / 2 + cv * (high - 1 - down) / high, fv1 = 0.5F - cv / 2 + cv * (high - down) / high;
        int col = frame % ad.columns(), row = frame / ad.columns();
        state.texture = ad.texture();
        state.u0 = (col + fu0) / ad.columns();
        state.u1 = (col + fu1) / ad.columns();
        state.v0 = (row + fv0) / ad.rows();
        state.v1 = (row + fv1) / ad.rows();
        state.bright = steady ? 1 : fault(seed, ms);
    }

    /** A faulty screen's brightness: two dips of four ticks, four ticks apart, every few seconds. */
    static float fault(long seed, long ms) {
        long h = seed * 0xD6E8FEB86659FD93L;
        h ^= h >>> 32;
        if ((h & 3) != 0)
            return 1;
        long cycle = 4000 + ((h >>> 8) & 0xFFF), phase = Math.floorMod(ms + (h >>> 24), cycle);
        return phase < 200 || (phase >= 400 && phase < 600) ? 0.3F : 1;
    }

    @Override
    public void submit(State state, PoseStack pose, SubmitNodeCollector collector, CameraRenderState camera) {
        if (state.texture == null)
            return;
        pose.pushPose();
        // drawn for a panel facing south (its back against the north of its cell), turned to its facing
        pose.translate(0.5F, 0, 0.5F);
        pose.mulPose(Axis.YP.rotationDegrees(-state.facing.toYRot()));
        pose.translate(-0.5F, 0, -0.5F);
        float z = 3F / 16F + 0.004F;
        int c = (int) (state.bright * 255);
        collector.submitCustomGeometry(pose, RenderTypes.text(state.texture), (p, vc) -> {
            // someone in front of it (to the south) has west on their left: the picture's left edge
            float[][] v = { { 0, 1, state.u0, state.v0 }, { 0, 0, state.u0, state.v1 }, { 1, 0, state.u1, state.v1 },
                    { 1, 1, state.u1, state.v0 } };
            for (int pass = 0; pass < 2; pass++) // both ways round: whichever the pipeline keeps
                for (int k = 0; k < 4; k++) {
                    float[] q = v[pass == 0 ? k : 3 - k];
                    vertex(vc, p, q[0], q[1], z, q[2], q[3], c);
                }
        });
        pose.popPose();
    }

    private static void vertex(VertexConsumer vc, PoseStack.Pose p, float x, float y, float z, float u, float v, int c) {
        vc.addVertex(p, x, y, z).setColor(c, c, c, 255).setUv(u, v).setLight(LightTexture.FULL_BRIGHT);
    }

    @Override
    public int getViewDistance() {
        return 160;
    }
}
