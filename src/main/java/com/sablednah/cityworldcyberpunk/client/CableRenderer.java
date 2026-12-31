package com.sablednah.cityworldcyberpunk.client;

import com.mojang.blaze3d.vertex.DefaultVertexFormat;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.renderpearl.api.pipeline.ColorTargetState;
import com.mojang.renderpearl.api.pipeline.DepthStencilState;
import com.mojang.renderpearl.api.pipeline.PrimitiveTopology;
import com.mojang.renderpearl.api.pipeline.RenderPipeline;
import com.sablednah.cityworldcyberpunk.CyberpunkMod;
import com.sablednah.cityworldcyberpunk.StreetKitBlocks;
import com.sablednah.cityworldcyberpunk.block.CableBlockEntity;
import com.sablednah.cityworldcyberpunk.block.CableBracketBlock;
import com.sablednah.cityworldcyberpunk.block.CableBreak;

import net.minecraft.client.renderer.LevelRenderer;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.blockentity.BlockEntityRenderer;
import net.minecraft.client.renderer.blockentity.state.BlockEntityRenderState;
import net.minecraft.client.renderer.feature.ModelFeatureRenderer;
import net.minecraft.client.renderer.RenderPipelines;
import net.minecraft.client.renderer.BindGroupLayouts;
import net.minecraft.client.renderer.rendertype.RenderSetup;
import net.minecraft.client.renderer.rendertype.RenderType;
import net.minecraft.client.renderer.state.level.CameraRenderState;
import net.minecraft.core.Direction;
import net.minecraft.resources.Identifier;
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

    /**
     * 26.x (26.3): the plain coloured, lit quads these wires were drawn as (RenderTypes.textBackground) left the game
     * with their shader, so the mod has a layer of its own for them: the leash's shader (position, colour, light:
     * the one the game keeps for exactly this) on quads. Its colour is flat across each quad, which the wires' short
     * pieces do not show. Registered by CyberpunkClient (RegisterRenderPipelinesEvent).
     */
    public static final RenderPipeline WIRE_PIPELINE = RenderPipeline.builder(RenderPipelines.MATRICES_FOG_SNIPPET)
            .withLocation(Identifier.fromNamespaceAndPath(CyberpunkMod.MODID, "pipeline/wire"))
            .withVertexShader("core/rendertype_leash")
            .withFragmentShader("core/rendertype_leash")
            .withBindGroupLayout(BindGroupLayouts.SAMPLER2)
            .withVertexBinding(0, DefaultVertexFormat.POSITION_COLOR_LIGHTMAP)
            .withPrimitiveTopology(PrimitiveTopology.QUADS)
            .withColorTargetState(ColorTargetState.DEFAULT)
            .withDepthStencilState(DepthStencilState.DEFAULT)
            .build();
    private static final RenderType WIRE = RenderType.create(CyberpunkMod.MODID + "_wire",
            RenderSetup.builder(WIRE_PIPELINE).useLightmap().createRenderSetup());

    private static final int STEPS = 20;
    private static final float[] WIDTH = { 0.045F, 0.075F, 0.12F };

    public static class State extends BlockEntityRenderState {
        /** Each wire: dx, dy, dz, the far end's light, whether a bracket stands there (1/0), its facing (2D value). */
        int[] wires = new int[0];
        /** For each wire that has parted: where, in hundredths, and the clear air under its two brackets; null: all whole. */
        int[] broken;
        int size;
        Direction facing = Direction.NORTH;
        /** A string of lights: a thin wire with a bulb every block or so. */
        boolean festoon;
        /** A line of banners: a thin wire with cloth hung from it, a banner every three blocks or so. */
        boolean banner;
        /** The world's clock in ticks, and a number of this bracket's own: which strings stutter, which bulbs are dead. */
        long ticks, seed;
    }

    public CableRenderer() {
        CableBreak.steady = ClientOptions::steady;
    }

    @Override
    public State createRenderState() {
        return new State();
    }

    @Override
    public void extractRenderState(CableBlockEntity cable, State state, float partialTick, Vec3 camera,
            ModelFeatureRenderer.CrumblingOverlay crumbling) {
        BlockEntityRenderState.extractBase(cable, state, crumbling);
        int[] all = cable.spans();
        if (all == null) {
            state.wires = new int[0];
            return;
        }
        var blockState = cable.getBlockState(); // 26.x: the render state's own copy is private
        state.size = blockState.hasProperty(CableBracketBlock.SIZE) ? blockState.getValue(CableBracketBlock.SIZE) : 0;
        state.festoon = blockState.is(StreetKitBlocks.FESTOON.get());
        state.banner = blockState.is(StreetKitBlocks.BANNER.get());
        state.ticks = cable.getLevel() == null || ClientOptions.steady() ? -1 : cable.getLevel().getGameTime();
        state.seed = cable.getBlockPos().asLong();
        state.facing = blockState.hasProperty(HorizontalDirectionalBlock.FACING)
                ? blockState.getValue(HorizontalDirectionalBlock.FACING) : Direction.NORTH;
        int n = all.length / 3;
        state.wires = new int[n * 6];
        for (int i = 0; i < n; i++) {
            int dx = all[i * 3], dy = all[i * 3 + 1], dz = all[i * 3 + 2];
            var farPos = cable.getBlockPos().offset(dx, dy, dz);
            var level = cable.getLevel();
            var farState = level == null ? null : level.getBlockState(farPos);
            boolean bracket = farState != null && farState.is(cable.getBlockState().getBlock());
            // CityWorld writes no far bracket where the far end is past the chunk it drew from: then the cable is
            // fixed straight to the wall, and this draws the fixing. Which wall: across the way (the far end lies out
            // from this wall), or this same wall (a drape)
            Direction farFacing = bracket && farState.hasProperty(HorizontalDirectionalBlock.FACING)
                    ? farState.getValue(HorizontalDirectionalBlock.FACING)
                    : (dx * state.facing.getStepX() + dz * state.facing.getStepZ() >= 2 ? state.facing.getOpposite() : state.facing);
            state.wires[i * 6] = dx;
            state.wires[i * 6 + 1] = dy;
            state.wires[i * 6 + 2] = dz;
            state.wires[i * 6 + 3] = level == null ? state.lightCoords : net.minecraft.util.LightCoordsUtil.getLightCoords(level, farPos);
            state.wires[i * 6 + 4] = bracket ? 1 : 0;
            state.wires[i * 6 + 5] = farFacing.get2DDataValue();
        }
        state.broken = null;
        if (!state.banner && cable.anyBroken()) {
            state.broken = new int[n * 3];
            for (int i = 0; i < n; i++)
                if ((state.broken[i * 3] = cable.brokenAt(i)) != 0) {
                    state.broken[i * 3 + 1] = cable.room(-1);
                    state.broken[i * 3 + 2] = cable.room(i);
                }
        }
    }

    @Override
    public void submit(State state, PoseStack pose, SubmitNodeCollector collector, CameraRenderState camera) {
        int n = state.wires.length / 6;
        if (n == 0)
            return;
        // from the tip of this bracket to the tip of the far one: each stands out 5/16 from its wall
        float out = 0.5F - 5F / 16F;
        // the wires of a bundle leave the bracket a little apart, so they read as several
        Direction side = state.facing.getClockWise();
        collector.submitCustomGeometry(pose, WIRE, (p, vc) -> {
            for (int i = 0; i < n; i++) {
                int dx = state.wires[i * 6], dy = state.wires[i * 6 + 1], dz = state.wires[i * 6 + 2];
                boolean farBracket = state.wires[i * 6 + 4] == 1;
                Direction farFacing = Direction.from2DDataValue(state.wires[i * 6 + 5]);
                float offset = n == 1 ? 0 : (i - (n - 1) / 2F) * 0.09F;
                float sx = 0.5F - state.facing.getStepX() * out + side.getStepX() * offset,
                        sy = 8.5F / 16F + (i % 2) * 0.05F,
                        sz = 0.5F - state.facing.getStepZ() * out + side.getStepZ() * offset;
                float farOut = farBracket ? out : 0.5F - 1F / 16F; // a bracket's tip, or the wall's face
                float ex = dx + 0.5F - farFacing.getStepX() * farOut, ey = dy + 8.5F / 16F,
                        ez = dz + 0.5F - farFacing.getStepZ() * farOut;
                float run = Mth.sqrt((ex - sx) * (ex - sx) + (ez - sz) * (ez - sz));
                float length = Mth.sqrt(run * run + (ey - sy) * (ey - sy));
                // a wire sags with its length, less as it hangs steeper
                float sag = (0.15F + length * 0.055F) * (length == 0 ? 1 : run / length);
                // each wire its own thickness round the bracket's: a bundle of thick and thin
                int size = state.festoon || state.banner ? 0
                        : Mth.clamp(state.size + (Math.floorMod(dx * 31 + dy * 17 + dz * 7 + i, 3) - 1), 0, 2);
                float w = WIDTH[size] / 2;
                // across the cable: a horizontal normal to its run, or along the wall where it hangs straight down
                float nx, nz;
                if (run < 0.25F) {
                    nx = side.getStepX() * w;
                    nz = side.getStepZ() * w;
                } else {
                    nx = -(ez - sz) / run * w;
                    nz = (ex - sx) / run * w;
                }
                int near = state.lightCoords, far = state.wires[i * 6 + 3];
                if (state.broken != null && state.broken[i * 3] != 0) {
                    // it has parted: an end hangs from each bracket, and where none was written at the far side the
                    // stub is fixed to the wall itself
                    hang(vc, p, state, i, false, length, sx, sy, sz, state.facing, w, near);
                    hang(vc, p, state, i, true, length, dx + 0.5F - farFacing.getStepX() * out, ey, dz + 0.5F - farFacing.getStepZ() * out,
                            farFacing, w, far);
                    if (!farBracket)
                        cube(vc, p, ex, ey, ez, 0.09F, far);
                    continue;
                }
                float[] px = new float[STEPS + 1], py = new float[STEPS + 1], pz = new float[STEPS + 1];
                for (int k = 0; k <= STEPS; k++) {
                    float t = k / (float) STEPS;
                    px[k] = Mth.lerp(t, sx, ex);
                    py[k] = Mth.lerp(t, sy, ey) - sag * 4 * t * (1 - t);
                    pz[k] = Mth.lerp(t, sz, ez);
                }
                float fx = nx, fz = nz, up = run < 0.25F ? 0 : w;
                // where the wire is near vertical, its "top and bottom" faces turn to face out from the wall
                float ox = run < 0.25F ? state.facing.getStepX() * w : 0, oz = run < 0.25F ? state.facing.getStepZ() * w : 0;
                for (int k = 0; k < STEPS; k++) {
                    int light = k < STEPS / 2 ? near : far;
                    quad(vc, p, px, py, pz, k, -fx + ox, up, -fz + oz, fx + ox, up, fz + oz, 0.13F, light);
                    quad(vc, p, px, py, pz, k, -fx - ox, -up, -fz - oz, fx - ox, -up, fz - oz, 0.05F, light);
                    quad(vc, p, px, py, pz, k, fx + ox, up, fz + oz, fx - ox, -up, fz - oz, 0.09F, light);
                    quad(vc, p, px, py, pz, k, -fx + ox, up, -fz + oz, -fx - ox, -up, -fz - oz, 0.09F, light);
                }
                if (!farBracket)
                    cube(vc, p, ex, ey, ez, 0.09F, far);
                if (state.banner && run >= 3) {
                    // cloth hung from the wire: a banner every three blocks or so, each a colour of the line's few,
                    // a band of another across it and a tongue at its foot; they stir a little unless lights are steady
                    int banners = Math.max(1, Math.round(run / 3.2F));
                    long h = (state.seed + i * 7919L) * 0x9E3779B97F4A7C15L;
                    h ^= h >>> 29;
                    float ux = (ex - sx) / run, uz = (ez - sz) / run; // along the wire, level
                    float wx = -uz, wz = ux; // across it: the way the cloth swings
                    for (int b = 0; b < banners; b++) {
                        long hb = (h + b * 131L) * 0xD6E8FEB86659FD93L;
                        hb ^= hb >>> 32;
                        float t = (b + 0.5F) / banners;
                        float half = 0.42F + Math.floorMod(hb >>> 8, 3) * 0.06F, drop = 1.5F + Math.floorMod(hb >>> 12, 4) * 0.22F;
                        float cx = Mth.lerp(t, sx, ex), cz = Mth.lerp(t, sz, ez);
                        float top = Mth.lerp(t, sy, ey) - sag * 4 * t * (1 - t) - 0.03F;
                        float swing = state.ticks < 0 ? 0
                                : 0.07F * Mth.sin((state.ticks + Math.floorMod(hb, 97L)) * (Mth.TWO_PI / (70F + Math.floorMod(hb >>> 4, 40))));
                        float[] main = CLOTH[(int) Math.floorMod((h >>> 16) + b, CLOTH.length)];
                        float[] band = CLOTH[(int) Math.floorMod((h >>> 16) + b + 1 + Math.floorMod(hb >>> 20, CLOTH.length - 1), CLOTH.length)];
                        int light = t < 0.5F ? near : far;
                        // One banner in ten is a pride flag, its stripes from the top down (owner, 2026-11-29: "can
                        // we slip some lgbtq flags in there ... the ones that can be done with stripes. just like 1
                        // in 10"): the cloth in stripes, the tongue in the last of them, no band across it.
                        if (Math.floorMod(hb >>> 24, 10) == 0) {
                            float[][] stripes = FLAGS[(int) Math.floorMod(hb >>> 30, FLAGS.length)];
                            float body = drop * 0.74F;
                            for (int s = 0; s < stripes.length; s++) {
                                float f0 = (float) s / stripes.length, f1 = (float) (s + 1) / stripes.length;
                                cloth(vc, p, cx, cz, ux, uz, wx, wz, -half, half, top - body * f0, top - body * f1,
                                        swing * 0.74F * f0, swing * 0.74F * f1, 0, stripes[s], light);
                            }
                            cloth(vc, p, cx, cz, ux, uz, wx, wz, -half * 0.5F, half * 0.5F, top - body, top - drop,
                                    swing * 0.74F, swing, 0, stripes[stripes.length - 1], light);
                            continue;
                        }
                        // the cloth, then its tongue; the band a hair proud of it on both faces
                        cloth(vc, p, cx, cz, ux, uz, wx, wz, -half, half, top, top - drop * 0.74F, 0, swing * 0.74F, 0, main, light);
                        cloth(vc, p, cx, cz, ux, uz, wx, wz, -half * 0.5F, half * 0.5F, top - drop * 0.74F, top - drop,
                                swing * 0.74F, swing, 0, main, light);
                        for (float side2 : new float[] { -0.006F, 0.006F })
                            cloth(vc, p, cx, cz, ux, uz, wx, wz, -half, half, top - drop * 0.22F, top - drop * 0.40F,
                                    swing * 0.22F, swing * 0.40F, side2, band, light);
                    }
                }
                if (state.festoon) {
                    // bulbs hung under the wire, one a block or so: all warm on one string in three, mixed on the rest
                    int bulbs = Math.max(2, Math.round(length / 0.9F));
                    int kind = Math.floorMod(dx * 13 + dy * 7 + dz * 29, 3);
                    // a string in four has a loose connection: every eight seconds it stutters twice and holds (never
                    // faster than an on-off of eight ticks; not at all with steady lights). One bulb in nine is dead.
                    long h = (state.seed + i * 7919L) * 0x9E3779B97F4A7C15L;
                    h ^= h >>> 31;
                    float lit = 1;
                    if ((h & 3) == 0 && state.ticks >= 0) {
                        long phase = Math.floorMod(state.ticks + (h >>> 8), 160L);
                        if (phase < 4 || (phase >= 8 && phase < 12))
                            lit = 0.22F;
                    }
                    for (int b = 0; b < bulbs; b++) {
                        float t = (b + 0.5F) / bulbs;
                        float[] c = BULBS[kind == 0 ? 0 : (b + kind * 2) % BULBS.length];
                        long hb = (h + b * 31L) * 0xD6E8FEB86659FD93L;
                        float glow = Math.floorMod(hb >>> 20, 9) == 0 ? 0.12F : lit;
                        cube(vc, p, Mth.lerp(t, sx, ex), Mth.lerp(t, sy, ey) - sag * 4 * t * (1 - t) - 0.1F, Mth.lerp(t, sz, ez),
                                0.065F, 0xF000F0, c[0] * glow, c[1] * glow, c[2] * glow);
                    }
                }
            }
        });
    }

    /** One loose end of a cable that has parted, from its bracket's tip: out a little and down, swaying, its strands frayed. */
    private static void hang(VertexConsumer vc, PoseStack.Pose p, State state, int wire, boolean farEnd, float length, float x, float y,
            float z, Direction facing, float w, int light) {
        float drop = CableBreak.drop(state.seed, wire, farEnd, length, state.broken[wire * 3], state.broken[wire * 3 + (farEnd ? 2 : 1)]);
        int steps = Math.max(5, Math.round(drop * 3));
        Direction side = facing.getClockWise();
        // it stirs a little in the wind, its foot the most; still with steady lights
        double turn = (state.ticks < 0 ? 0 : state.ticks % 6000) / 23.0 + Math.floorMod(state.seed * 31 + wire * 17L + (farEnd ? 7 : 0), 628) / 100.0;
        float sway = state.ticks < 0 ? 0 : 0.035F * (float) Math.sin(turn), swing = state.ticks < 0 ? 0 : 0.02F * (float) Math.cos(turn * 0.7);
        float[] px = new float[steps + 1], py = new float[steps + 1], pz = new float[steps + 1];
        for (int k = 0; k <= steps; k++) {
            float down = drop * k / steps, away = CableBreak.out(down) + swing * down, over = sway * down;
            px[k] = x + facing.getStepX() * away + side.getStepX() * over;
            py[k] = y - down;
            pz[k] = z + facing.getStepZ() * away + side.getStepZ() * over;
        }
        float nx = side.getStepX() * w, nz = side.getStepZ() * w, ox = facing.getStepX() * w, oz = facing.getStepZ() * w;
        for (int k = 0; k < steps; k++) {
            quad(vc, p, px, py, pz, k, -nx + ox, 0, -nz + oz, nx + ox, 0, nz + oz, 0.13F, light);
            quad(vc, p, px, py, pz, k, -nx - ox, 0, -nz - oz, nx - ox, 0, nz - oz, 0.05F, light);
            quad(vc, p, px, py, pz, k, nx + ox, 0, nz + oz, nx - ox, 0, nz - oz, 0.09F, light);
            quad(vc, p, px, py, pz, k, -nx + ox, 0, -nz + oz, -nx - ox, 0, -nz - oz, 0.09F, light);
        }
        if (state.festoon) // its bulbs hang with it, and none is lit
            for (float down = 0.6F; down < drop - 0.2F; down += 0.9F)
                cube(vc, p, x + facing.getStepX() * (CableBreak.out(down) + swing * down) + side.getStepX() * (sway * down + 0.07F), y - down,
                        z + facing.getStepZ() * (CableBreak.out(down) + swing * down) + side.getStepZ() * (sway * down + 0.07F), 0.065F, light,
                        0.20F, 0.18F, 0.15F);
        // the copper showing at the end: four strands, each its own way
        for (int strand = 0; strand < 4; strand++) {
            float[] to = CableBreak.strand(state.seed, wire, farEnd, strand);
            float bx = px[steps], by = py[steps], bz = pz[steps];
            float cx = bx + side.getStepX() * to[0] + facing.getStepX() * to[2], cy = by - to[1],
                    cz = bz + side.getStepZ() * to[0] + facing.getStepZ() * to[2];
            float t = 0.011F;
            wisp(vc, p, bx, by, bz, cx, cy, cz, side.getStepX() * t, side.getStepZ() * t, light);
            wisp(vc, p, bx, by, bz, cx, cy, cz, facing.getStepX() * t, facing.getStepZ() * t, light);
        }
    }

    /** A strand of bare copper: a flat ribbon from a to b, so wide each way, seen from both sides. */
    private static void wisp(VertexConsumer vc, PoseStack.Pose p, float ax, float ay, float az, float bx, float by, float bz, float wx,
            float wz, int light) {
        float[][] c = { { ax - wx, ay, az - wz }, { ax + wx, ay, az + wz }, { bx + wx, by, bz + wz }, { bx - wx, by, bz - wz } };
        for (int pass = 0; pass < 2; pass++)
            for (int k = 0; k < 4; k++) {
                float[] v = c[pass == 0 ? k : 3 - k];
                vc.addVertex(p, v[0], v[1], v[2]).setColor(0.78F, 0.45F, 0.20F, 1.0F).setLight(light);
            }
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

    private static float[] rgb(int hex) {
        return new float[] { ((hex >> 16) & 255) / 255F, ((hex >> 8) & 255) / 255F, (hex & 255) / 255F };
    }

    private static float[][] flag(int... stripes) {
        float[][] out = new float[stripes.length][];
        for (int i = 0; i < stripes.length; i++)
            out[i] = rgb(stripes[i]);
        return out;
    }

    /**
     * Pride flags that are stripes alone, each from its top stripe down (a stripe twice as deep is given twice):
     * rainbow, bisexual, pansexual, transgender, lesbian, gay men's, non-binary, asexual, genderqueer, aromantic.
     */
    private static final float[][][] FLAGS = {
            flag(0xE40303, 0xFF8C00, 0xFFED00, 0x008026, 0x004DFF, 0x750787),
            flag(0xD60270, 0xD60270, 0x9B4F96, 0x0038A8, 0x0038A8),
            flag(0xFF218C, 0xFFD800, 0x21B1FF),
            flag(0x5BCEFA, 0xF5A9B8, 0xFFFFFF, 0xF5A9B8, 0x5BCEFA),
            flag(0xD52D00, 0xFF9A56, 0xFFFFFF, 0xD362A4, 0xA30262),
            flag(0x078D70, 0x98E8C1, 0xFFFFFF, 0x7BADE2, 0x3D1A78),
            flag(0xFCF434, 0xFFFFFF, 0x9C59D1, 0x2C2C2C),
            flag(0x000000, 0xA3A3A3, 0xFFFFFF, 0x800080),
            flag(0xB57EDC, 0xFFFFFF, 0x4A8123),
            flag(0x3DA542, 0xA7D379, 0xFFFFFF, 0xA9A9A9, 0x000000) };

    /** A banner's cloth: the colours a line of them is drawn from. */
    private static final float[][] CLOTH = { { 0.74F, 0.10F, 0.16F }, { 0.93F, 0.72F, 0.12F }, { 0.10F, 0.52F, 0.62F },
            { 0.78F, 0.20F, 0.58F }, { 0.90F, 0.88F, 0.82F }, { 0.16F, 0.20F, 0.42F }, { 0.92F, 0.42F, 0.12F } };

    /**
     * One piece of hung cloth: from a to b along the wire (about the point cx, cz), from one height down to another,
     * swung out across the wire by so much at its top and at its foot, and stood off its own plane by "proud". Both
     * ways round.
     */
    private static void cloth(VertexConsumer vc, PoseStack.Pose p, float cx, float cz, float ux, float uz, float wx, float wz,
            float a, float b, float y0, float y1, float swing0, float swing1, float proud, float[] colour, int light) {
        float[][] c = { { cx + ux * a + wx * (swing0 + proud), y0, cz + uz * a + wz * (swing0 + proud) },
                { cx + ux * b + wx * (swing0 + proud), y0, cz + uz * b + wz * (swing0 + proud) },
                { cx + ux * b + wx * (swing1 + proud), y1, cz + uz * b + wz * (swing1 + proud) },
                { cx + ux * a + wx * (swing1 + proud), y1, cz + uz * a + wz * (swing1 + proud) } };
        for (int k = 0; k < 4; k++)
            vc.addVertex(p, c[k][0], c[k][1], c[k][2]).setColor(colour[0], colour[1], colour[2], 1.0F).setLight(light);
        for (int k = 3; k >= 0; k--)
            vc.addVertex(p, c[k][0], c[k][1], c[k][2]).setColor(colour[0] * 0.82F, colour[1] * 0.82F, colour[2] * 0.82F, 1.0F)
                    .setLight(light);
    }

    /** A festoon's bulbs: warm white first, then the colours a mixed string runs through. */
    private static final float[][] BULBS = { { 1.0F, 0.84F, 0.55F }, { 1.0F, 0.35F, 0.35F }, { 0.35F, 0.86F, 1.0F },
            { 1.0F, 0.47F, 0.86F }, { 0.47F, 1.0F, 0.55F }, { 1.0F, 0.75F, 0.24F } };

    /** A small dark block, the cable's fixing on a wall with no bracket. */
    private static void cube(VertexConsumer vc, PoseStack.Pose p, float x, float y, float z, float r, int light) {
        cube(vc, p, x, y, z, r, light, 0.16F, 0.16F, 0.18F);
    }

    private static void cube(VertexConsumer vc, PoseStack.Pose p, float x, float y, float z, float r, int light, float red,
            float green, float blue) {
        float[] cx = { x - r, x + r }, cy = { y - r, y + r }, cz = { z - r, z + r };
        int[][][] faces = { { { 0, 0, 0 }, { 1, 0, 0 }, { 1, 0, 1 }, { 0, 0, 1 } }, { { 0, 1, 0 }, { 0, 1, 1 }, { 1, 1, 1 }, { 1, 1, 0 } },
                { { 0, 0, 0 }, { 0, 1, 0 }, { 1, 1, 0 }, { 1, 0, 0 } }, { { 0, 0, 1 }, { 1, 0, 1 }, { 1, 1, 1 }, { 0, 1, 1 } },
                { { 0, 0, 0 }, { 0, 0, 1 }, { 0, 1, 1 }, { 0, 1, 0 } }, { { 1, 0, 0 }, { 1, 1, 0 }, { 1, 1, 1 }, { 1, 0, 1 } } };
        for (int[][] f : faces)
            for (int pass = 0; pass < 2; pass++)
                for (int k = 0; k < 4; k++) {
                    int[] v = f[pass == 0 ? k : 3 - k];
                    vc.addVertex(p, cx[v[0]], cy[v[1]], cz[v[2]]).setColor(red, green, blue, 1.0F).setLight(light);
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
