package com.sablednah.cityworldcyberpunk.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import com.sablednah.cityworldcyberpunk.block.BillboardBlockEntity;

import net.minecraft.util.LightCoordsUtil;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.blockentity.BlockEntityRenderer;
import net.minecraft.client.renderer.blockentity.state.BlockEntityRenderState;
import net.minecraft.client.renderer.feature.ModelFeatureRenderer;
import net.minecraft.client.renderer.rendertype.RenderTypes;
import net.minecraft.client.renderer.state.level.CameraRenderState;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.resources.Identifier;
import net.minecraft.world.level.block.HorizontalDirectionalBlock;
import net.minecraft.world.phys.Vec3;

/**
 * Draws a billboard panel's piece of its screen's picture: the screen is the rectangle of panels this one is in
 * (BillboardBlockEntity.group), the picture one of BillboardAds picked for the screen's shape and place, the frame
 * by the world's clock, so every panel of a screen and every player shows the same one. Full bright. One screen in
 * three has a fault and glitches out every few seconds, each in its own way: it dips twice, its picture tears
 * sideways in bands, it takes a colour cast, or it goes dark for a moment (owner, 2026-11-26: "billboards can
 * sometimes glitch out"). Nothing changes faster than every four ticks (PLAN.md's rule); with "steady lights"
 * chosen nothing glitches and a screen holds its first frame.
 */
public class BillboardRenderer implements BlockEntityRenderer<BillboardBlockEntity, BillboardRenderer.State> {

    public static class State extends BlockEntityRenderState {
        Direction facing = Direction.NORTH;
        Identifier texture;
        float u0, v0, u1, v1;
        /** The part of the panel's face the picture covers: left and right, top and bottom, each 0 to 1. */
        float x0, x1 = 1, top = 1, bottom;
        /** The glitch, if one is on: red, green and blue (1 is whole), and how far each of four bands is torn sideways. */
        float red = 1, green = 1, blue = 1;
        final float[] tear = new float[4];
        boolean torn;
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
        state.x0 = state.bottom = 0;
        state.x1 = state.top = 1;
        var level = panel.getLevel();
        var blockState = panel.getBlockState(); // 26.x: the render state's own copy is private
        if (level == null || !blockState.hasProperty(HorizontalDirectionalBlock.FACING))
            return;
        state.facing = blockState.getValue(HorizontalDirectionalBlock.FACING);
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
        // The WHOLE picture, always (owner, 2026-11-30: "the billboard on the side shows part adverts. This happens
        // a lot"; it showed the middle of the picture, as much as the screen's shape had room for). A long screen
        // shows it several times over; what is left of the misfit is taken up by stretching it by up to a fifth,
        // and past that by leaving the screen dark at two edges.
        int[] copies = BillboardAds.copies(ad, wide, high);
        int tileWide = wide / copies[0], tileHigh = high / copies[1];
        float[] part = fit(state, left % tileWide, (high - 1 - down) % tileHigh, tileWide, tileHigh, ad.aspect());
        if (part == null)
            return; // a panel wholly in the dark edge
        float fu0 = part[0], fu1 = part[1], fv0 = part[2], fv1 = part[3];
        int col = frame % ad.columns(), row = frame / ad.columns();
        state.texture = ad.texture();
        state.u0 = (col + fu0) / ad.columns();
        state.u1 = (col + fu1) / ad.columns();
        state.v0 = (row + fv0) / ad.rows();
        state.v1 = (row + fv1) / ad.rows();
        state.red = state.green = state.blue = 1;
        state.torn = false;
        if (!steady)
            glitch(state, seed, ms, high - 1 - down, (col + 0F) / ad.columns() - state.u0, (col + 1F) / ad.columns() - state.u1);
    }

    /** How far a picture may be pulled out of shape to fill its screen: a fifth, either way. */
    private static final float STRETCH = 1.2F;

    /**
     * One panel's piece of a whole picture laid on a screen (or on one copy's share of it) {@code tileWide} by
     * {@code tileHigh}: the picture is stretched by up to a fifth to fill it and the rest of the misfit is left
     * dark at two edges. Sets the part of the panel's face that is lit in the state, and answers the piece of the
     * picture that goes there (left, right, top, bottom, each 0 to 1), or null for a panel wholly in the dark.
     * {@code cellX}, {@code cellY}: the panel's place in the tile, from its top left.
     */
    static float[] fit(State state, int cellX, int cellY, int tileWide, int tileHigh, float aspect) {
        float misfit = tileWide / (float) tileHigh / aspect; // over 1: the screen is wider than the picture
        float litWide = tileWide * Math.min(1, STRETCH / misfit), litHigh = tileHigh * Math.min(1, STRETCH * misfit);
        float litX = (tileWide - litWide) / 2, litY = (tileHigh - litHigh) / 2;
        float xa = Math.max(cellX, litX), xb = Math.min(cellX + 1, litX + litWide);
        float ya = Math.max(cellY, litY), yb = Math.min(cellY + 1, litY + litHigh);
        if (xa >= xb || ya >= yb)
            return null;
        state.x0 = xa - cellX;
        state.x1 = xb - cellX;
        state.top = 1 - (ya - cellY);
        state.bottom = 1 - (yb - cellY);
        return new float[] { (xa - litX) / litWide, (xb - litX) / litWide, (ya - litY) / litHigh, (yb - litY) / litHigh };
    }

    /**
     * A faulty screen's glitch at this moment, written into the state: for 800 ms in every five to nine seconds,
     * in steps of 200 ms (four ticks). {@code row} is the panel's row from the top, so a tear's bands line up
     * across the screen; a tear never reaches past the frame ({@code roomLeft} is negative, {@code roomRight} positive).
     */
    static void glitch(State state, long seed, long ms, int row, float roomLeft, float roomRight) {
        long h = seed * 0xD6E8FEB86659FD93L;
        h ^= h >>> 32;
        if (Math.floorMod(h, 3) != 0)
            return;
        long cycle = 5000 + ((h >>> 8) & 0xFFF), phase = Math.floorMod(ms + (h >>> 24), cycle);
        if (phase >= 800)
            return;
        int step = (int) (phase / 200), kind = (int) Math.floorMod(h >>> 40, 4);
        switch (kind) {
        case 0 -> { // two dips
            if (step == 0 || step == 2)
                state.red = state.green = state.blue = 0.3F;
        }
        case 1 -> { // the picture tears sideways, each band its own way, anew each step
            state.torn = true;
            for (int band = 0; band < 4; band++) {
                long t = (h + (row * 4L + band) * 0x9E3779B97F4A7C15L + step * 0xC2B2AE3D27D4EB4FL);
                t ^= t >>> 29;
                float shift = (Math.floorMod(t, 7) - 3) * 0.06F * (state.u1 - state.u0) * 4;
                state.tear[band] = Math.max(roomLeft, Math.min(roomRight, shift));
            }
        }
        case 2 -> { // a colour cast, one way and then the other
            if (step % 2 == 0) {
                state.green = 0.35F;
            } else {
                state.red = 0.35F;
            }
        }
        default -> { // dark, but for the last step
            if (step < 3)
                state.red = state.green = state.blue = 0.08F;
        }
        }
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
        int r = (int) (state.red * 255), g = (int) (state.green * 255), b = (int) (state.blue * 255);
        collector.submitCustomGeometry(pose, RenderTypes.text(state.texture), (p, vc) -> {
            // someone in front of it (to the south) has west on their left: the picture's left edge. Whole, or
            // in four bands from the top when the picture is torn
            int bands = state.torn ? 4 : 1;
            for (int band = 0; band < bands; band++) {
                float tall = state.top - state.bottom;
                float top = state.top - tall * band / bands, bottom = state.top - tall * (band + 1) / bands;
                float vt = state.v0 + (state.v1 - state.v0) * band / bands, vb = state.v0 + (state.v1 - state.v0) * (band + 1) / bands;
                float du = state.torn ? state.tear[band] : 0;
                float[][] v = { { state.x0, top, state.u0 + du, vt }, { state.x0, bottom, state.u0 + du, vb },
                        { state.x1, bottom, state.u1 + du, vb }, { state.x1, top, state.u1 + du, vt } };
                for (int pass = 0; pass < 2; pass++) // both ways round: whichever the pipeline keeps
                    for (int k = 0; k < 4; k++) {
                        float[] q = v[pass == 0 ? k : 3 - k];
                        vc.addVertex(p, q[0], q[1], z).setColor(r, g, b, 255).setUv(q[2], q[3]).setLight(LightCoordsUtil.FULL_BRIGHT);
                    }
            }
        });
        pose.popPose();
    }

    @Override
    public int getViewDistance() {
        return 160;
    }
}
