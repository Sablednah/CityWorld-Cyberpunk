package com.sablednah.cityworldcyberpunk.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.sablednah.cityworldcyberpunk.block.CableBlockEntity;
import com.sablednah.cityworldcyberpunk.block.CableBracketBlock;

import net.minecraft.client.renderer.LevelRenderer;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.blockentity.BlockEntityRenderer;
import net.minecraft.client.renderer.blockentity.state.BlockEntityRenderState;
import net.minecraft.client.renderer.feature.ModelFeatureRenderer;
import net.minecraft.client.renderer.rendertype.RenderTypes;
import net.minecraft.client.renderer.state.CameraRenderState;
import net.minecraft.core.Direction;
import net.minecraft.util.Mth;
import net.minecraft.world.level.block.HorizontalDirectionalBlock;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

/**
 * Draws a power cable from a bracket to the bracket its span names: a square tube along a hanging curve (a
 * parabola, which a short cable cannot be told from a catenary by), dropping more the longer it is, lit by the light
 * at each end. Thickness by the bracket's {@code size}.
 */
public class CableRenderer implements BlockEntityRenderer<CableBlockEntity, CableRenderer.State> {

    private static final int STEPS = 20;
    private static final float[] WIDTH = { 0.045F, 0.075F, 0.12F };

    public static class State extends BlockEntityRenderState {
        boolean has;
        int dx, dy, dz, size, farLight;
        boolean farBracket;
        Direction facing = Direction.NORTH;
    }

    public CableRenderer() {
    }

    @Override
    public State createRenderState() {
        return new State();
    }

    @Override
    public void extractRenderState(CableBlockEntity cable, State state, float partialTick, Vec3 camera,
            ModelFeatureRenderer.CrumblingOverlay crumbling) {
        BlockEntityRenderState.extractBase(cable, state, crumbling);
        int[] span = cable.span();
        state.has = span != null;
        if (!state.has)
            return;
        state.dx = span[0];
        state.dy = span[1];
        state.dz = span[2];
        state.size = state.blockState.hasProperty(CableBracketBlock.SIZE) ? state.blockState.getValue(CableBracketBlock.SIZE) : 0;
        state.facing = state.blockState.hasProperty(HorizontalDirectionalBlock.FACING)
                ? state.blockState.getValue(HorizontalDirectionalBlock.FACING) : Direction.NORTH;
        var farPos = cable.getBlockPos().offset(span[0], span[1], span[2]);
        state.farLight = cable.getLevel() == null ? state.lightCoords : LevelRenderer.getLightColor(cable.getLevel(), farPos);
        // CityWorld writes no far bracket where the far end is past the chunk it drew from: then the cable is fixed
        // straight to the wall, and this draws the fixing
        state.farBracket = cable.getLevel() != null && cable.getLevel().getBlockState(farPos).is(cable.getBlockState().getBlock());
    }

    @Override
    public void submit(State state, PoseStack pose, SubmitNodeCollector collector, CameraRenderState camera) {
        if (!state.has)
            return;
        // from the tip of this bracket to the tip of the far one: each stands out 5/16 from its wall
        float out = 0.5F - 5F / 16F;
        float sx = 0.5F - state.facing.getStepX() * out, sy = 8.5F / 16F, sz = 0.5F - state.facing.getStepZ() * out;
        float farOut = state.farBracket ? out : 0.5F - 1F / 16F; // a bracket's tip, or the wall's face
        float ex = state.dx + 0.5F + state.facing.getStepX() * farOut, ey = state.dy + sy,
                ez = state.dz + 0.5F + state.facing.getStepZ() * farOut;
        float run = Mth.sqrt((ex - sx) * (ex - sx) + (ez - sz) * (ez - sz));
        float sag = 0.15F + run * 0.055F;
        float w = WIDTH[Mth.clamp(state.size, 0, 2)] / 2;
        // across the cable, level: a horizontal normal to its run
        float nx = run == 0 ? w : -(ez - sz) / run * w, nz = run == 0 ? 0 : (ex - sx) / run * w;
        int near = state.lightCoords, far = state.farLight;
        boolean fixing = !state.farBracket;
        collector.submitCustomGeometry(pose, RenderTypes.textBackground(), (p, vc) -> {
            float[] px = new float[STEPS + 1], py = new float[STEPS + 1], pz = new float[STEPS + 1];
            for (int i = 0; i <= STEPS; i++) {
                float t = i / (float) STEPS;
                px[i] = Mth.lerp(t, sx, ex);
                py[i] = Mth.lerp(t, sy, ey) - sag * 4 * t * (1 - t);
                pz[i] = Mth.lerp(t, sz, ez);
            }
            for (int i = 0; i < STEPS; i++) {
                int light = i < STEPS / 2 ? near : far;
                // four faces of the tube between two points: top, bottom, and the two sides
                quad(vc, p, px, py, pz, i, -nx, w, -nz, nx, w, nz, 0.13F, light);
                quad(vc, p, px, py, pz, i, -nx, -w, -nz, nx, -w, nz, 0.05F, light);
                quad(vc, p, px, py, pz, i, nx, w, nz, nx, -w, nz, 0.09F, light);
                quad(vc, p, px, py, pz, i, -nx, w, -nz, -nx, -w, -nz, 0.09F, light);
            }
            if (fixing)
                cube(vc, p, ex, ey, ez, 0.09F, far);
        });
    }

    /** One face of a tube segment, between offsets a and b round the centre line, both ways round (no culling). */
    private static void quad(VertexConsumer vc, PoseStack.Pose p, float[] px, float[] py, float[] pz, int i,
            float ax, float ay, float az, float bx, float by, float bz, float shade, int light) {
        int j = i + 1;
        float[][] c = { { px[i] + ax, py[i] + ay, pz[i] + az }, { px[i] + bx, py[i] + by, pz[i] + bz },
                { px[j] + bx, py[j] + by, pz[j] + bz }, { px[j] + ax, py[j] + ay, pz[j] + az } };
        for (int k = 0; k < 4; k++)
            vc.addVertex(p, c[k][0], c[k][1], c[k][2]).setColor(shade, shade, shade * 1.1F, 1.0F).setLight(light);
        for (int k = 3; k >= 0; k--)
            vc.addVertex(p, c[k][0], c[k][1], c[k][2]).setColor(shade, shade, shade * 1.1F, 1.0F).setLight(light);
    }

    /** A small dark block, the cable's fixing on a wall with no bracket. */
    private static void cube(VertexConsumer vc, PoseStack.Pose p, float x, float y, float z, float r, int light) {
        float[] cx = { x - r, x + r }, cy = { y - r, y + r }, cz = { z - r, z + r };
        int[][][] faces = { { { 0, 0, 0 }, { 1, 0, 0 }, { 1, 0, 1 }, { 0, 0, 1 } }, { { 0, 1, 0 }, { 0, 1, 1 }, { 1, 1, 1 }, { 1, 1, 0 } },
                { { 0, 0, 0 }, { 0, 1, 0 }, { 1, 1, 0 }, { 1, 0, 0 } }, { { 0, 0, 1 }, { 1, 0, 1 }, { 1, 1, 1 }, { 0, 1, 1 } },
                { { 0, 0, 0 }, { 0, 0, 1 }, { 0, 1, 1 }, { 0, 1, 0 } }, { { 1, 0, 0 }, { 1, 1, 0 }, { 1, 1, 1 }, { 1, 0, 1 } } };
        for (int[][] f : faces)
            for (int pass = 0; pass < 2; pass++)
                for (int k = 0; k < 4; k++) {
                    int[] v = f[pass == 0 ? k : 3 - k];
                    vc.addVertex(p, cx[v[0]], cy[v[1]], cz[v[2]]).setColor(0.16F, 0.16F, 0.18F, 1.0F).setLight(light);
                }
    }

    @Override
    public AABB getRenderBoundingBox(CableBlockEntity cable) {
        return cable.renderBox();
    }

    @Override
    public int getViewDistance() {
        return 128;
    }
}
