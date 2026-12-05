package com.sablednah.cityworldcyberpunk.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.sablednah.cityworldcyberpunk.block.SearchlightBlockEntity;

import com.mojang.blaze3d.vertex.VertexConsumer;

import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.blockentity.BlockEntityRenderer;
import net.minecraft.util.Mth;
import net.minecraft.world.phys.AABB;

/**
 * A searchlight's beam: a cone of pale light from the lamp, leaning out from straight down and carried slowly round,
 * brightest at the lamp and fading to nothing along its whole length. It stands still with steady lights on.
 *
 * <p>Drawn as light is: added to what is behind it (the game's own render type for the dragon's death rays), so
 * where it is faint it is simply not there. It was first drawn with the type the game uses behind a name tag, which
 * throws away every pixel fainter than a tenth: the fade it was given never showed, and the cone ended in a hard rim
 * two thirds of the way down (owner, 2026-11-30: "the cone of the searchlight just stops"). Ending it where it met
 * a roof or the street made that worse, the rim now always short of what it pointed at (2026-12-01: "it is short
 * of the target all the time ... can it stay full length, but at the bottom fade to transparent"). So: always its
 * full length, through whatever is in its way, and a fade that is really drawn.</p>
 */
public class SearchlightRenderer implements BlockEntityRenderer<SearchlightBlockEntity> {

    private static final int SIDES = 12;
    /** How long the beam is, and how wide it is for each block of its length. */
    private static final float LENGTH = 56F, WIDEN = 3.4F / 40F;
    /** The beam in rings from the lamp to its end: how far along each is, and how bright. */
    private static final float[] ALONG = { 0F, 0.12F, 0.3F, 0.5F, 0.7F, 0.87F, 1F },
            BRIGHT = { 0.26F, 0.21F, 0.15F, 0.10F, 0.055F, 0.02F, 0F };

    // 1.21.1: no render states on this line; the renderer keeps one of its own, filled and drawn from at once
    // (see BillboardRenderer)
    public static class State {
        /** How far round the beam has swung, in radians, and how far it leans from straight down. */
        float turn, lean;
        /** How much of its brightness shows: all of it by night, under half in full daylight. */
        float show = 1F;
    }

    private final State state = new State();

    @Override
    public void render(SearchlightBlockEntity light, float partialTick, PoseStack pose, MultiBufferSource buffers, int packedLight,
            int overlay) {
        extractRenderState(light, state, partialTick);
        submit(state, pose, buffers);
    }

    private void extractRenderState(SearchlightBlockEntity light, State state, float partialTick) {
        long own = Math.floorMod(light.getBlockPos().asLong() * 0x9E3779B97F4A7C15L >>> 40, 1000L);
        // Light added to a bright sky is a white wedge: by day the beam is let down to a pale one
        state.show = 1F;
        if (light.getLevel() != null) {
            float sun = Mth.cos((light.getLevel().getDayTime() % 24000L / 24000F - 0.25F) * Mth.TWO_PI); // 1 at noon
            state.show = 1F - 0.6F * Mth.clamp(sun * 2F + 0.5F, 0F, 1F);
        }
        if (light.getLevel() == null || ClientOptions.steady()) {
            state.turn = own * 0.0063F;
            state.lean = 0.42F;
        } else {
            float t = light.getLevel().getGameTime() + partialTick + own * 7;
            state.turn = t * (Mth.TWO_PI / 280F); // once round in fourteen seconds
            state.lean = 0.42F + 0.12F * Mth.sin(t * (Mth.TWO_PI / 190F));
        }
    }

    private void submit(State state, PoseStack pose, MultiBufferSource buffers) {
        float sin = Mth.sin(state.lean), cos = Mth.cos(state.lean);
        // the beam's line, and two directions square to it
        float dx = sin * Mth.cos(state.turn), dy = -cos, dz = sin * Mth.sin(state.turn);
        float ax = -Mth.sin(state.turn), az = Mth.cos(state.turn); // level, square to the lean
        float bx = dy * az, by = dz * ax - dx * az, bz = -dy * ax; // d x a
        float x0 = 0.5F, y0 = 0.55F, z0 = 0.5F, show = state.show;
        {
            PoseStack.Pose p = pose.last();
            VertexConsumer vc = buffers.getBuffer(BeamRenderType.BEAM); // 1.20.1: the dragon rays' render type, built here
            for (int ring = 0; ring + 1 < ALONG.length; ring++) {
                float d0 = ALONG[ring] * LENGTH, d1 = ALONG[ring + 1] * LENGTH;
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
                    float near = BRIGHT[ring] * show, far = BRIGHT[ring + 1] * show;
                    float[] alpha = { near, near, far, far };
                    // each panel as a quad, and again wound the other way: seen from outside and from within (1.20.1:
                    // quads, where the later lines' rays are triangles)
                    for (int v : new int[] { 0, 1, 2, 3, 3, 2, 1, 0 })
                        vc.vertex(p.pose(), quad[v][0], quad[v][1], quad[v][2]).color(0.82F, 0.92F, 1.0F, alpha[v]).endVertex();
                }
            }
        }
    }

    // (1.20.1: a block entity's render box is the block entity's to say: see its getRenderBoundingBox)

    @Override
    public int getViewDistance() {
        return 192;
    }
}
