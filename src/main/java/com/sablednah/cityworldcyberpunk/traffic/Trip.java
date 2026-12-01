package com.sablednah.cityworldcyberpunk.traffic;

import java.util.ArrayList;
import java.util.List;
import java.util.OptionalInt;

import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.phys.Vec3;

/**
 * One drive through the city: the streets it takes, as points to steer for, and where it ends at the kerb. (Owner,
 * 2026-12-01: "can we have villagers decide to get in the hovercars and go for a drive. Just follow the road for a
 * few blocks - maybe go round one or two corners/roundabouts - and then get out, so there's traffic in the city.")
 *
 * <p>CityWorld's streets are a chunk wide each: a pavement three cells deep down each side, ten cells of roadway,
 * its centre line between cells 7 and 8. Traffic keeps to the right: a car heading north uses the east half. It
 * drives a little over a cell from the centre line and parks three and a half from it, hard by the kerb, so one
 * passes a parked one with a hand's width to spare. At a crossroads it turns through the corner where its lane
 * meets the lane it is taking. Round a roundabout it goes the one way (anticlockwise, the island on its left),
 * and leaves by any arm.</p>
 */
public final class Trip {

    /** How far from a street's centre line a car drives, and parks. */
    public static final double LANE = 1.15, KERB = 3.5;

    /** The points to steer for, in order; the last is the parking place. */
    public final List<Vec3> points = new ArrayList<>();
    /** The way the car faces when parked, as a yaw. */
    public float parkedYaw;
    /** The side of the parked car the pavement is on: a unit step. */
    public int kerbX, kerbZ;
    public int next;

    private Trip() {
    }

    private static final int[][] WAYS = { { 0, -1 }, { 1, 0 }, { 0, 1 }, { -1, 0 } }; // north, east, south, west
    /** Round a roundabout's ring anticlockwise, as seen from above with north up: the places about its middle. */
    private static final int[][] RING = { { 0, -1 }, { -1, -1 }, { -1, 0 }, { -1, 1 }, { 0, 1 }, { 1, 1 }, { 1, 0 }, { 1, -1 } };

    private static int ringIndex(int dx, int dz) {
        for (int i = 0; i < RING.length; i++)
            if (RING[i][0] == dx && RING[i][1] == dz)
                return i;
        return -1;
    }

    /**
     * A drive for a car standing at {@code from} facing {@code yaw}: four to nine streets with a turn or two, ending
     * on a straight street with a free kerb. Null where there is none to be had (not on a street, nowhere to go).
     */
    public static Trip plan(ServerLevel level, Vec3 from, float yaw, RandomSource random) {
        OptionalInt streetLevel = CityRoads.streetLevel(level);
        if (streetLevel.isEmpty())
            return null;
        int street = streetLevel.getAsInt();
        int cx = Mth.floor(from.x) >> 4, cz = Mth.floor(from.z) >> 4;
        if (!CityRoads.drivable(level, cx, cz, street) || CityRoads.ringCentre(level, cx, cz) != null)
            return null;
        // the way it faces, to the nearest street direction; failing that way, any way there is
        int facing = Math.floorMod(Math.round(yaw / 90F) + 2, 4); // yaw 0 is south
        int way = -1;
        for (int turn : new int[] { 0, 2, 1, 3 }) {
            int w = (facing + turn) % 4;
            if (CityRoads.drivable(level, cx + WAYS[w][0], cz + WAYS[w][1], street)) {
                way = w;
                break;
            }
        }
        if (way < 0)
            return null;
        List<int[]> chunks = new ArrayList<>(); // each: chunk x, chunk z, the way out of it
        int want = 4 + random.nextInt(6), turns = 1 + random.nextInt(2);
        for (int step = 0; step < 40; step++) {
            ChunkPos ring = CityRoads.ringCentre(level, cx, cz);
            int out;
            if (ring != null) {
                // on a roundabout: on round it, or off by this arm (not straight back out the way it came in)
                int at = ringIndex(cx - ring.x, cz - ring.z);
                boolean arm = at % 2 == 0;
                int outward = arm ? wayOf(RING[at][0], RING[at][1]) : -1;
                boolean cameIn = !chunks.isEmpty() && outward >= 0 && chunks.get(chunks.size() - 1)[2] == (outward + 2) % 4;
                if (arm && !cameIn && CityRoads.drivable(level, cx + WAYS[outward][0], cz + WAYS[outward][1], street)
                        && random.nextInt(2) == 0) {
                    out = outward;
                } else {
                    int[] to = RING[(at + 1) % RING.length];
                    out = wayOf(ring.x + to[0] - cx, ring.z + to[1] - cz);
                    if (!CityRoads.drivable(level, cx + WAYS[out][0], cz + WAYS[out][1], street))
            return null; // a ring with a piece missing
                }
            } else {
                boolean ahead = CityRoads.drivable(level, cx + WAYS[way][0], cz + WAYS[way][1], street);
                int left = (way + 3) % 4, right = (way + 1) % 4;
                boolean canLeft = CityRoads.drivable(level, cx + WAYS[left][0], cz + WAYS[left][1], street);
                boolean canRight = CityRoads.drivable(level, cx + WAYS[right][0], cz + WAYS[right][1], street);
                boolean straightStreet = ahead && !canLeft && !canRight;
                // enough streets, and here is one to stop on
                if (chunks.size() >= want && straightStreet)
                    break;
                if (ahead && (turns == 0 || (!canLeft && !canRight) || random.nextInt(5) < 3)) {
                    out = way;
                } else if (canLeft || canRight) {
                    out = canLeft && canRight ? (random.nextBoolean() ? left : right) : canLeft ? left : right;
                    if (!chunks.isEmpty())
                        turns = Math.max(0, turns - 1);
                } else if (ahead) {
                    out = way;
                } else {
                    break; // a dead end: this is where it stops
                }
            }
            chunks.add(new int[] { cx, cz, out });
            way = out;
            cx += WAYS[out][0];
            cz += WAYS[out][1];
        }
        if (chunks.size() < 3 || CityRoads.ringCentre(level, cx, cz) != null)
            return null;
        // the last street must be a plain one, to park on
        int left = (way + 3) % 4, right = (way + 1) % 4;
        if (!CityRoads.drivable(level, cx, cz, street)
                || CityRoads.drivable(level, cx + WAYS[left][0], cz + WAYS[left][1], street)
                || CityRoads.drivable(level, cx + WAYS[right][0], cz + WAYS[right][1], street))
            return null;
        Trip trip = new Trip();
        double y = street + 1;
        int came = -1;
        for (int[] c : chunks) {
            double mx = c[0] * 16 + 8, mz = c[1] * 16 + 8;
            int out = c[2];
            if (came >= 0 && came != out) // the corner: where the lane it is in meets the lane it is taking
                trip.points.add(new Vec3(mx + rightX(came) * LANE + rightX(out) * LANE, y, mz + rightZ(came) * LANE + rightZ(out) * LANE));
            trip.points.add(new Vec3(mx + rightX(out) * LANE + WAYS[out][0] * 8, y, mz + rightZ(out) * LANE + WAYS[out][1] * 8));
            came = out;
        }
        trip.points.add(new Vec3(cx * 16 + 8 + rightX(way) * KERB, y, cz * 16 + 8 + rightZ(way) * KERB));
        trip.parkedYaw = way == 0 ? 180 : way == 1 ? -90 : way == 2 ? 0 : 90;
        trip.kerbX = rightX(way);
        trip.kerbZ = rightZ(way);
        return trip;
    }

    private static int wayOf(int dx, int dz) {
        for (int w = 0; w < 4; w++)
            if (WAYS[w][0] == dx && WAYS[w][1] == dz)
                return w;
        return -1;
    }

    /** The right-hand side of a way of travel: east of north, south of east. */
    private static int rightX(int way) {
        return -WAYS[way][1];
    }

    private static int rightZ(int way) {
        return WAYS[way][0];
    }

    public boolean last() {
        return next >= points.size() - 1;
    }

    public Vec3 target() {
        return points.get(Math.min(next, points.size() - 1));
    }
}
