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
    /** How far the beam goes with nothing in its way, and how wide it is for each block of its length. */
    private static final float LENGTH = 56F, WIDEN = 3.4F / 40F;
    /** The beam in rings from the lamp to its end: how far along each is, and how bright. */
    private static final float[] ALONG = { 0F, 0.2F, 0.5F, 0.8F, 1F }, BRIGHT = { 0.30F, 0.22F, 0.11F, 0.035F, 0F };

    public static class State extends BlockEntityRenderState {
        /** How far round the beam has swung, in radians, how far it leans from straight down, and how long it is. */
        float turn, lean, reach = LENGTH;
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
        state.reach = LENGTH;
        if (light.getLevel() == null || ClientOptions.steady()) {
            state.turn = own * 0.0063F;
            state.lean = 0.42F;
        } else {
            float t = light.getLevel().getGameTime() + partialTick + own * 7;
            state.turn = t * (Mth.TWO_PI / 280F); // once round in fourteen seconds
            state.lean = 0.42F + 0.12F * Mth.sin(t * (Mth.TWO_PI / 190F));
        }
        // The beam ends where its middle meets something: it fades to nothing there, so it does not show as a cone
        // cut off by a roof or the street (owner, 2026-11-30: "the cone of the searchlight just stops. is it
        // possible to have it sort of fade/feather away").
        if (light.getLevel() != null) {
            float sin = Mth.sin(state.lean);
            Vec3 way = new Vec3(sin * Mth.cos(state.turn), -Mth.cos(state.lean), sin * Mth.sin(state.turn));
            Vec3 from = Vec3.atLowerCornerOf(light.getBlockPos()).add(0.5, -0.05, 0.5);
            var hit = light.getLevel().clip(new net.minecraft.world.level.ClipContext(from, from.add(way.scale(LENGTH)),
                    net.minecraft.world.level.ClipContext.Block.COLLIDER, net.minecraft.world.level.ClipContext.Fluid.NONE,
                    net.minecraft.world.phys.shapes.CollisionContext.empty()));
            if (hit.getType() != net.minecraft.world.phys.HitResult.Type.MISS)
                state.reach = Mth.clamp((float) hit.getLocation().distanceTo(from) + 0.6F, 4F, LENGTH);
        }
    }

    @Override
    public void submit(State state, PoseStack pose, SubmitNodeCollector collector, CameraRenderState camera) {
        float sin = Mth.sin(state.lean), cos = Mth.cos(state.lean);
        // the beam's line, and two directions square to it
        float dx = sin * Mth.cos(state.turn), dy = -cos, dz = sin * Mth.sin(state.turn);
        float ax = -Mth.sin(state.turn), az = Mth.cos(state.turn); // level, square to the lean
        float bx = dy * az, by = dz * ax - dx * az, bz = -dy * ax; // d x a
        float x0 = 0.5F, y0 = 0.55F, z0 = 0.5F, reach = state.reach;
        collector.submitCustomGeometry(pose, RenderTypes.textBackground(), (p, vc) -> {
            for (int ring = 0; ring + 1 < ALONG.length; ring++) {
                float d0 = ALONG[ring] * reach, d1 = ALONG[ring + 1] * reach;
                // a narrow start at the lamp, so the cone has a mouth and not a point
                float r0 = 0.16F + d0 * WIDEN, r1 = 0.16F + d1 * WIDEN;
                for (int k = 0; k < SIDES; k++) {
                    float[][] quad = new float[4][];
                    int i = 0;
                    for (float[] at : new float[][] { { k, d0, r0 }, { k + 1, d0, r0 }, { k + 1, d1, r1 }, { k, d1, r1 } }) {
                        float a = at[0] * Mth.TWO_PI / SIDES, c = Mth.cos(a) * at[2], s = Mth.sin(a) * at[2];
                        quad[i++] = new float[] { x0 + dx * at[1] + ax * c + bx * s, y0 + dy * at[1] + by * s,
                                z0 + dz * at[1] + az * c + bz * s };
                    }
                    float[] alpha = { BRIGHT[ring], BRIGHT[ring], BRIGHT[ring + 1], BRIGHT[ring + 1] };
                    for (int v = 0; v < 4; v++)
                        vc.addVertex(p, quad[v][0], quad[v][1], quad[v][2]).setColor(0.82F, 0.92F, 1.0F, alpha[v]).setLight(0xF000F0);
                    for (int v = 3; v >= 0; v--)
                        vc.addVertex(p, quad[v][0], quad[v][1], quad[v][2]).setColor(0.82F, 0.92F, 1.0F, alpha[v]).setLight(0xF000F0);
                }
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
