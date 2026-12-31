package com.sablednah.cityworldcyberpunk.block;

// The same file in CityWorld: City Kit and CityWorld: Cyberpunk (same owner, GPL-3.0-only): only the package differs.

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.util.Mth;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.block.state.BlockState;

/**
 * A cable that has parted (an Apocalypse's: CityWorld writes {@code cityworld_broken} beside the span): each end hangs
 * from its own bracket, out from the wall a little and then straight down, as long as the piece it is and never to the
 * ground; the strands at the end are frayed, and one in three is still live and spits now and then. All of it from
 * the bracket's place, so the renderer and the sparks agree without a word sent.
 */
public final class CableBreak {

    /** How far a hanging end swings out from its bracket's tip, and over how much of its drop it does so. */
    private static final float OUT = 0.42F, BEND = 0.7F;
    /** The longest end that hangs, and the clear air left under one that would have reached the ground. */
    private static final float LONGEST = 9F, CLEAR = 0.45F;

    /** Whether this client asked for steady lights: then nothing sparks. The renderer says how to know. */
    public static volatile java.util.function.BooleanSupplier steady = () -> false;

    private CableBreak() {
    }

    /** A line of banners never parts: its cloth would hang in a heap. */
    public static boolean parts(BlockState bracket) {
        return !net.minecraft.core.registries.BuiltInRegistries.BLOCK.getKey(bracket.getBlock()).getPath().startsWith("banner");
    }

    private static long mix(long seed, int wire, boolean far) {
        long h = (seed + wire * 7919L + (far ? 104729L : 0)) * 0x9E3779B97F4A7C15L;
        h ^= h >>> 29;
        h *= 0xBF58476D1CE4E5B9L;
        return h ^ h >>> 32;
    }

    /** Clear air under a bracket, in blocks (to 12): what its cable's end may hang into. */
    public static int room(BlockGetter level, BlockPos bracket) {
        BlockPos.MutableBlockPos at = bracket.mutable();
        for (int down = 1; down <= 12; down++) {
            BlockState under = level.getBlockState(at.setY(bracket.getY() - down));
            if (!under.getCollisionShape(level, at).isEmpty())
                return down - 1;
        }
        return 12;
    }

    /**
     * How far down the end hangs.
     *
     * @param length  the whole cable's
     * @param percent where it parted, in hundredths from the near bracket
     * @param room    {@link #room} under this end's bracket
     */
    public static float drop(long seed, int wire, boolean far, float length, int percent, int room) {
        float own = length * (far ? 100 - percent : percent) / 100F;
        float under = room + 0.5F - CLEAR - Math.floorMod(mix(seed, wire, far) >>> 8, 100) / 100F * 1.4F;
        return Mth.clamp(own, 0.5F, Math.max(0.5F, Math.min(LONGEST, under)));
    }

    /** How far out from the bracket's tip the end is at so much of its drop. */
    public static float out(float down) {
        return OUT * (1 - (float) Math.exp(-down / BEND));
    }

    /** Whether the end is live: one in three, and only where its other side still goes somewhere. */
    public static boolean live(long seed, int wire, boolean far) {
        return Math.floorMod(mix(seed, wire, far) >>> 20, 3) == 0;
    }

    /** A strand of the frayed end: {sideways, down, outward} to its tip, in blocks. */
    public static float[] strand(long seed, int wire, boolean far, int strand) {
        long h = mix(seed + strand * 31L, wire, far);
        double turn = (strand + Math.floorMod(h >>> 4, 100) / 100.0) * Math.PI / 2;
        float wide = 0.05F + Math.floorMod(h >>> 12, 100) / 100F * 0.09F, deep = 0.10F + Math.floorMod(h >>> 19, 100) / 100F * 0.14F;
        return new float[] { (float) Math.cos(turn) * wide, deep, (float) Math.sin(turn) * wide };
    }

    /** Where the end is, from the corner of its bracket's own block: x, y, z (the bracket's tip, out and down). */
    public static float[] end(Direction facing, float drop) {
        float tip = 0.5F - 5F / 16F, reach = -tip + out(drop);
        return new float[] { 0.5F + facing.getStepX() * reach, 8.5F / 16F - drop, 0.5F + facing.getStepZ() * reach };
    }
}
