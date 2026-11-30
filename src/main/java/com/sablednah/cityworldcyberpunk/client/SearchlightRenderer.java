package com.sablednah.cityworldcyberpunk.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.sablednah.cityworldcyberpunk.block.SearchlightBlockEntity;

import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.blockentity.BlockEntityRenderer;
import net.minecraft.client.renderer.blockentity.state.BlockEntityRenderState;
import net.minecraft.client.renderer.feature.ModelFeatureRenderer;
import net.minecraft.client.renderer.rendertype.RenderTypes;
import net.minecraft.client.renderer.state.CameraRenderState;
import net.minecraft.util.Mth;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

/**
 * A searchlight's beam: a cone of pale light from the lamp, leaning out from straight down and carried slowly round,
 * brightest at the lamp and fading to nothing along its length. It stands still with steady lights on.
 */
public class SearchlightRenderer implements BlockEntityRenderer<SearchlightBlockEntity, SearchlightRenderer.State> {

    private static final int SIDES = 12;
    private static final float LENGTH = 40F, SPREAD = 3.4F;

    public static class State extends BlockEntityRenderState {
        /** How far round the beam has swung, in radians, and how far it leans from straight down. */
        float turn, lean;
    }

    @Override
    public State createRenderState() {
        return new State();
    }

    @Override
    public void extractRenderState(SearchlightBlockEntity light, State state, float partialTick, Vec3 camera,
            ModelFeatureRenderer.CrumblingOverlay crumbling) {
        BlockEntityRenderState.extractBase(light, state, crumbling);
        long own = Math.floorMod(light.getBlockPos().asLong() * 0x9E3779B97F4A7C15L >>> 40, 1000L);
        if (light.getLevel() == null || ClientOptions.steady()) {
            state.turn = own * 0.0063F;
            state.lean = 0.42F;
            return;
        }
        float t = light.getLevel().getGameTime() + partialTick + own * 7;
        state.turn = t * (Mth.TWO_PI / 280F); // once round in fourteen seconds
        state.lean = 0.42F + 0.12F * Mth.sin(t * (Mth.TWO_PI / 190F));
    }

    @Override
    public void submit(State state, PoseStack pose, SubmitNodeCollector collector, CameraRenderState camera) {
        float sin = Mth.sin(state.lean), cos = Mth.cos(state.lean);
        // the beam's line, and two directions square to it
        float dx = sin * Mth.cos(state.turn), dy = -cos, dz = sin * Mth.sin(state.turn);
        float ax = -Mth.sin(state.turn), az = Mth.cos(state.turn); // level, square to the lean
        float bx = dy * az, by = dz * ax - dx * az, bz = -dy * ax; // d x a
        float x0 = 0.5F, y0 = 0.55F, z0 = 0.5F;
        float ex = x0 + dx * LENGTH, ey = y0 + dy * LENGTH, ez = z0 + dz * LENGTH;
        collector.submitCustomGeometry(pose, RenderTypes.textBackground(), (p, vc) -> {
            for (int k = 0; k < SIDES; k++) {
                float a0 = k * Mth.TWO_PI / SIDES, a1 = (k + 1) * Mth.TWO_PI / SIDES;
                float[][] rim = new float[2][];
                int i = 0;
                for (float a : new float[] { a0, a1 }) {
                    float c = Mth.cos(a) * SPREAD, s = Mth.sin(a) * SPREAD;
                    rim[i++] = new float[] { ex + ax * c + bx * s, ey + by * s, ez + az * c + bz * s };
                }
                // a narrow start at the lamp, so the cone has a mouth and not a point
                float m = 0.16F;
                float[][] near = new float[2][];
                i = 0;
                for (float a : new float[] { a0, a1 }) {
                    float c = Mth.cos(a) * m, s = Mth.sin(a) * m;
                    near[i++] = new float[] { x0 + ax * c + bx * s, y0 + by * s, z0 + az * c + bz * s };
                }
                float[][] quad = { near[0], near[1], rim[1], rim[0] };
                float[] alpha = { 0.30F, 0.30F, 0.0F, 0.0F };
                for (int v = 0; v < 4; v++)
                    vc.addVertex(p, quad[v][0], quad[v][1], quad[v][2]).setColor(0.82F, 0.92F, 1.0F, alpha[v]).setLight(0xF000F0);
                for (int v = 3; v >= 0; v--)
                    vc.addVertex(p, quad[v][0], quad[v][1], quad[v][2]).setColor(0.82F, 0.92F, 1.0F, alpha[v]).setLight(0xF000F0);
            }
        });
    }

    @Override
    public AABB getRenderBoundingBox(SearchlightBlockEntity light) {
        return new AABB(light.getBlockPos()).inflate(LENGTH);
    }

    @Override
    public int getViewDistance() {
        return 192;
    }
}
