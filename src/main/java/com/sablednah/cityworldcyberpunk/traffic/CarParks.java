package com.sablednah.cityworldcyberpunk.traffic;

import java.util.ArrayList;
import java.util.List;

import com.sablednah.cityworldcyberpunk.traffic.Trip.Stop;

import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

/**
 * Driving out of a car park and into one. (Owner, 2026-12-01, of the first traffic: cars should come and go from
 * the car parks too; 2026-12-02: "the car park driving now the concept works".)
 *
 * <p>CityWorld's surface car park is a chunk at street level: two rows of four bays, their cars pointing north and
 * south (bays three cells wide with a painted line between, the north row in cells z 1 to 5, the south in 10 to 14),
 * either side of an aisle that runs east and west through cells 6 to 9 and on into the next car park chunk. It is
 * open to the street on every side that has one. So a car has two ways out and in: straight across the pavement
 * from a bay whose row fronts a street, or along the aisle to a street at its end. A hover car turns on the spot,
 * which is what makes the aisle workable: it backs out to the aisle's middle, turns to face along it, and goes.
 * Coming in it stops by its bay, turns, and noses in.</p>
 *
 * <p>Every leg is tried against the blocks that are there before it is offered (a verge, a lamp post, a wall of the
 * next lot), and a bay against whatever stands in it, so a way is only planned where it is open now. In a car park
 * made before CityWorld moved its lamp posts off the aisle (they stood in it, in the way of anything wider than
 * two blocks), only the ways that do not use the aisle are found.</p>
 */
final class CarParks {

    private CarParks() {
    }

    /** The middle of the aisle, a bay's middle along its row, and the rows' middles: cells of the chunk. */
    static final double AISLE = 8.0;
    static final double[] BAY = { 2.5, 6.5, 10.5, 14.5 };
    static final double[] ROW = { 3.5, 12.5 };
    /** Half a car's width, and a little: what a leg must have clear either side of its line. */
    private static final double HALF = 1.13;
    /** How many car park chunks along an aisle a way may run. */
    private static final int CHAIN = 3;

    /** The way out of a row: north of the north row, south of the south. An index into Trip.WAYS. */
    private static int outward(int row) {
        return row == 0 ? 0 : 2;
    }

    /** The yaw of a car pointing a way. */
    static float yawOf(int way) {
        return way == 0 ? 180 : way == 1 ? -90 : way == 2 ? 0 : 90;
    }

    /** Whether a car could pass along a straight line between two places, for the blocks there. */
    private static boolean clear(ServerLevel level, double x0, double z0, double x1, double z1, int stand) {
        return CityRoads.clear(level, x0, z0, x1, z1, stand, HALF);
    }

    /** Whether a bay is empty: nothing built in it and nobody and no car standing in it. */
    private static boolean free(ServerLevel level, Entity car, int cx, int cz, int row, int bay, int stand) {
        double x = cx * 16 + BAY[bay], z = cz * 16 + ROW[row];
        AABB box = new AABB(x - 1.2, stand + 0.2, z - 2.2, x + 1.2, stand + 1.7, z + 2.2);
        return com.sablednah.cityworldcyberpunk.compat.Blocked.none(level, box)
                && level.getEntities(car, box, e -> e.isPickable() || e instanceof LivingEntity).isEmpty();
    }

    /** Whether a car coming into a street chunk a way could turn along it, left or right. */
    static boolean joinable(ServerLevel level, int rx, int rz, int came, int street) {
        if (!CityRoads.plainStreet(level, rx, rz, street))
            return false;
        int left = (came + 3) % 4, right = (came + 1) % 4;
        return CityRoads.drivable(level, rx + Trip.WAYS[left][0], rz + Trip.WAYS[left][1], street)
                || CityRoads.drivable(level, rx + Trip.WAYS[right][0], rz + Trip.WAYS[right][1], street);
    }

    /** A way out: by a bay's column (or not, by the aisle's end), into a street chunk, crossing its edge on a line. */
    record Exit(double viaX, int rx, int rz, int came, double line) {
    }

    /**
     * The first part of a drive for a car standing in a car park: out of its bay and on to a street. Adds the
     * stops to {@code trip} and answers the street chunk it joins and the way it goes along it (chunk x, chunk z,
     * way), or null where there is no way out.
     */
    static int[] leave(ServerLevel level, Entity car, int street, RandomSource random, Trip trip) {
        Vec3 from = car.position();
        int cx = Mth.floor(from.x) >> 4, cz = Mth.floor(from.z) >> 4, stand = street + 1;
        double ox = cx * 16, oz = cz * 16, lx = from.x - ox, lz = from.z - oz, y = stand;
        if (Math.abs(from.y - stand) > 0.6)
            return null;
        List<Exit> exits = new ArrayList<>();
        boolean back = false; // tail first to the aisle
        double startX; // where along the aisle it comes to it
        if (Math.abs(lz - AISLE) < 2.0) {
            // standing in the aisle (a drive given up there): from where it is
            startX = from.x;
        } else {
            int row = lz < AISLE ? 0 : 1, bay = Mth.clamp(Mth.floor(lx / 4), 0, 3);
            if (Math.abs(lx - BAY[bay]) > 1.2)
                return null; // across a line, not in a bay
            // nose to the kerb, as CityWorld parks them and as one that came in by the aisle stands; or nose to
            // the aisle, as one that came in across the pavement does
            boolean noseOut = Math.abs(Mth.wrapDegrees(car.getYRot() - yawOf(outward(row)))) < 90;
            startX = ox + BAY[bay];
            int nx = cx + Trip.WAYS[outward(row)][0], nz = cz + Trip.WAYS[outward(row)][1];
            // its own row fronts a street: straight out across the pavement, nose first, or tail first where its
            // nose is to the aisle, turning once it is on its lane
            if (joinable(level, nx, nz, outward(row), street) && clear(level, startX, from.z, startX, nz * 16 + 8, stand))
                return join(level, new Exit(Double.NaN, nx, nz, outward(row), startX), y, street, random, trip,
                        noseOut ? Trip.CREEP : Trip.BACK);
            if (!clear(level, startX, from.z, startX, oz + AISLE, stand))
                return null;
            back = noseOut; // its nose is to the kerb: tail first to the aisle
        }
        // along the aisle, each way: out through an empty bay of a row that fronts a street, or by the aisle's end
        double az = oz + AISLE;
        for (int dir = -1; dir <= 1; dir += 2) {
            for (int k = 0; k < CHAIN; k++) {
                int px = cx + dir * k;
                if (k > 0 && !CityRoads.parking(level, px, cz))
                    break;
                if (k > 0 || dir > 0) // its own chunk's bays once, not once each way
                    for (int row = 0; row < 2; row++) {
                        int nx = px, nz = cz + Trip.WAYS[outward(row)][1];
                        if (!joinable(level, nx, nz, outward(row), street))
                            continue;
                        for (int bay = 0; bay < 4; bay++) {
                            double bx = px * 16 + BAY[bay];
                            if (free(level, car, px, cz, row, bay, stand) && clear(level, startX, az, bx, az, stand)
                                    && clear(level, bx, az, bx, nz * 16 + 8, stand))
                                exits.add(new Exit(bx, nx, nz, outward(row), bx));
                        }
                    }
                int ex = px + dir, came = dir > 0 ? 1 : 3;
                if (joinable(level, ex, cz, came, street)) {
                    if (clear(level, startX, az, ex * 16 + 8, az, stand))
                        exits.add(new Exit(Double.NaN, ex, cz, came, az));
                    break;
                }
            }
        }
        if (exits.isEmpty())
            return null;
        Exit exit = exits.get(random.nextInt(exits.size()));
        if (Math.abs(from.z - az) > 0.25 || Math.abs(from.x - startX) > 0.25)
            trip.stops.add(new Stop(new Vec3(startX, y, az), back ? Trip.BACK : Trip.CREEP));
        if (!Double.isNaN(exit.viaX) && Math.abs(exit.viaX - startX) > 0.25)
            trip.stops.add(new Stop(new Vec3(exit.viaX, y, az), Trip.CREEP));
        return join(level, exit, y, street, random, trip, Trip.CREEP);
    }

    /**
     * On to the street: to the lane it is taking, where the line it comes out on meets it, and along that lane to
     * the chunk's edge, slowly. Mostly the near lane (a right turn), sometimes across to the far one.
     */
    static int[] join(ServerLevel level, Exit exit, double y, int street, RandomSource random, Trip trip, int how) {
        int left = (exit.came + 3) % 4, right = (exit.came + 1) % 4;
        boolean canLeft = CityRoads.drivable(level, exit.rx + Trip.WAYS[left][0], exit.rz + Trip.WAYS[left][1], street);
        boolean canRight = CityRoads.drivable(level, exit.rx + Trip.WAYS[right][0], exit.rz + Trip.WAYS[right][1], street);
        if (!canLeft && !canRight)
            return null;
        int out = canLeft && canRight ? (random.nextInt(3) == 0 ? left : right) : canLeft ? left : right;
        double mx = exit.rx * 16 + 8, mz = exit.rz * 16 + 8;
        boolean alongZ = exit.came == 0 || exit.came == 2; // it comes out heading north or south, on a line of x
        trip.stops.add(new Stop(alongZ ? new Vec3(exit.line, y, mz + Trip.sideZ(out) * Trip.LANE)
                : new Vec3(mx + Trip.sideX(out) * Trip.LANE, y, exit.line), how));
        trip.stops.add(new Stop(new Vec3(mx + Trip.sideX(out) * Trip.LANE + Trip.WAYS[out][0] * 8, y,
                mz + Trip.sideZ(out) * Trip.LANE + Trip.WAYS[out][1] * 8), Trip.CREEP));
        return new int[] { exit.rx, exit.rz, out };
    }

    /**
     * The last part of a drive: off the street and into a bay of the car park beside it. The car is coming along
     * street chunk {@code ex, ez} heading {@code way}, and the car park is the chunk on its {@code side} (a way).
     * Adds the stops and how it stands when parked, and answers true; false where no bay can be had.
     */
    static boolean enter(ServerLevel level, Entity car, int street, int ex, int ez, int way, int side, RandomSource random,
            Trip trip) {
        int px = ex + Trip.WAYS[side][0], pz = ez + Trip.WAYS[side][1], stand = street + 1;
        double y = stand, mx = ex * 16 + 8, mz = ez * 16 + 8;
        if (side == 0 || side == 2) {
            // the car park is north or south of an east-west street: straight across the pavement into a bay of
            // the row that fronts it
            int row = side == 0 ? 1 : 0;
            double lane = mz + Trip.sideZ(way) * Trip.LANE, rz = pz * 16 + ROW[row];
            List<Integer> bays = new ArrayList<>();
            for (int bay = 0; bay < 4; bay++)
                if (free(level, car, px, pz, row, bay, stand)
                        && clear(level, px * 16 + BAY[bay], lane, px * 16 + BAY[bay], rz, stand))
                    bays.add(bay);
            if (bays.isEmpty())
                return false;
            double bx = px * 16 + BAY[bays.get(random.nextInt(bays.size()))];
            trip.stops.add(new Stop(new Vec3(bx, y, lane), Trip.SLOW));
            trip.stops.add(new Stop(new Vec3(bx, y, rz), Trip.CREEP));
            park(trip, side, bx - px * 16);
            return true;
        }
        // east or west of a north-south street: in by the aisle, to a bay of either row, in the first chunk that has one
        int dir = Trip.WAYS[side][0];
        double lane = mx + Trip.sideX(way) * Trip.LANE, az = pz * 16 + AISLE;
        for (int k = 0; k < CHAIN; k++) {
            int cx = px + dir * k;
            if (!CityRoads.parking(level, cx, pz))
                break;
            List<int[]> bays = new ArrayList<>();
            for (int row = 0; row < 2; row++)
                for (int bay = 0; bay < 4; bay++) {
                    double bx = cx * 16 + BAY[bay];
                    if (free(level, car, cx, pz, row, bay, stand) && clear(level, lane, az, bx, az, stand)
                            && clear(level, bx, az, bx, pz * 16 + ROW[row], stand))
                        bays.add(new int[] { row, bay });
                }
            if (bays.isEmpty())
                continue;
            int[] pick = bays.get(random.nextInt(bays.size()));
            double bx = cx * 16 + BAY[pick[1]];
            trip.stops.add(new Stop(new Vec3(lane, y, az), Trip.SLOW));
            trip.stops.add(new Stop(new Vec3(bx, y, az), Trip.CREEP));
            trip.stops.add(new Stop(new Vec3(bx, y, pz * 16 + ROW[pick[0]]), Trip.CREEP));
            park(trip, outward(pick[0]), BAY[pick[1]]);
            return true;
        }
        return false;
    }

    /** Parked in a bay nose first: the way it points, and its driver out beside it, on the line toward the chunk's middle. */
    private static void park(Trip trip, int heading, double bayX) {
        trip.parkedYaw = yawOf(heading);
        trip.outX = bayX < 8 ? 2.0 : -2.0;
        trip.outZ = 0;
    }
}
