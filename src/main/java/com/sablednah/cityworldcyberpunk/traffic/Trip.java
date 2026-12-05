package com.sablednah.cityworldcyberpunk.traffic;

import java.util.ArrayList;
import java.util.List;
import java.util.OptionalInt;

import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.phys.Vec3;

/**
 * One drive through the city: the streets it takes, as points to steer for, and where it ends at the kerb. (Owner,
 * 2026-12-01: "can we have villagers decide to get in the hovercars and go for a drive. Just follow the road for a
 * few blocks - maybe go round one or two corners/roundabouts - and then get out, so there's traffic in the city.")
 *
 * <p>CityWorld's streets are a chunk wide each: a pavement three cells deep down each side, ten cells of roadway,
 * its centre line between cells 7 and 8. Traffic keeps to the side the world's settings say (CityWorld's
 * {@code roads.driveOnLeft}): on the right a car heading north uses the east half, on the left the west. It
 * drives a little over a cell from the centre line and parks three and a half from it, hard by the kerb, so one
 * passes a parked one with a hand's width to spare. At a crossroads it turns through the corner where its lane
 * meets the lane it is taking. Round a roundabout it goes the one way (keeping right, anticlockwise with the
 * island on its left; keeping left, clockwise), and leaves by any arm. A drive may begin in a car park's bay and
 * may end in one (CarParks).</p>
 */
public final class Trip {

    /** How far from a street's centre line a car drives, and parks. */
    public static final double LANE = 1.15, KERB = 3.5;

    /**
     * How a stop is driven to: along a street at speed, steering as it goes; slowing to stop on it; at a walk and
     * turning on the spot first where it is not pointing at it (a car park); or tail first.
     */
    public static final int DRIVE = 0, SLOW = 1, CREEP = 2, BACK = 3;
    /**
     * Two more, for a multi-storey's ramps, which are three cells wide with no room to turn on: sideways (or any
     * way) to a stop without turning, as a thing that hovers can; and turning on the spot to face a place, the
     * stop being that place and never gone to.
     */
    public static final int SLIDE = 4, TURN = 5;

    /** A place to steer for, and how. */
    public record Stop(Vec3 at, int how) {
    }

    /** The places to steer for, in order; the last is the parking place. */
    public final List<Stop> stops = new ArrayList<>();
    /** The way the car faces when parked, as a yaw. */
    public float parkedYaw;
    /** Where its driver is put down, from the parked car: on the pavement, or beside it in a car park. */
    public double outX, outZ;
    public int next;

    private Trip() {
    }

    /**
     * The side this plan keeps to: 1 the right, -1 the left. Set from the level at the start of each plan (a plan
     * is made whole, on the server thread, before another begins), and read by {@link #sideX}/{@link #sideZ},
     * which is every place the side of the road enters: here, CarParks and Decks.
     */
    private static int keep = 1;

    private static void keepTo(ServerLevel level) {
        keep = CityRoads.drivesOnLeft(level) ? -1 : 1;
    }

    static final int[][] WAYS = { { 0, -1 }, { 1, 0 }, { 0, 1 }, { -1, 0 } }; // north, east, south, west
    /**
     * Round a roundabout's ring anticlockwise, as seen from above with north up: the places about its middle.
     * Traffic keeping right goes round it this way, keeping left the other.
     */
    private static final int[][] RING = { { 0, -1 }, { -1, -1 }, { -1, 0 }, { -1, 1 }, { 0, 1 }, { 1, 1 }, { 1, 0 }, { 1, -1 } };

    private static int ringIndex(int dx, int dz) {
        for (int i = 0; i < RING.length; i++)
            if (RING[i][0] == dx && RING[i][1] == dz)
                return i;
        return -1;
    }

    /** Of the drives that pass a car park with a bay to be had, the share that end in it: so many in three. */
    private static final int PARK_IN = 2;
    /** How many streets it drives before it will turn in to one. */
    private static final int PARK_AFTER = 2;

    /**
     * A drive for a car where it stands: four to nine streets with a turn or two, ending on a straight street with
     * a free kerb, or in a car park beside one. Null where there is none to be had (not on a street or in a car
     * park's bay, nowhere to go).
     */
    public static Trip plan(ServerLevel level, Entity car, RandomSource random) {
        OptionalInt streetLevel = CityRoads.streetLevel(level);
        if (streetLevel.isEmpty())
            return null;
        int street = streetLevel.getAsInt();
        keepTo(level);
        Vec3 from = car.position();
        int cx = Mth.floor(from.x) >> 4, cz = Mth.floor(from.z) >> 4;
        Trip trip = new Trip();
        List<int[]> chunks = new ArrayList<>(); // each: chunk x, chunk z, the way out of it
        int way = -1, built = 0;
        boolean decks = Decks.is(level, cx, cz, street);
        if (decks || CityRoads.parking(level, cx, cz)) {
            // out of the car park first: its stops are laid as far as the edge of the street chunk it joins
            int[] joined = decks ? Decks.leave(level, car, street, random, trip) : CarParks.leave(level, car, street, random, trip);
            if (joined == null)
                return null;
            chunks.add(joined);
            built = 1;
            way = joined[2];
            cx = joined[0] + WAYS[way][0];
            cz = joined[1] + WAYS[way][1];
        } else {
            if (!CityRoads.plainStreet(level, cx, cz, street))
                return null;
            // the way it faces, to the nearest street direction; failing that way, any way there is
            int facing = Math.floorMod(Math.round(car.getYRot() / 90F) + 2, 4); // yaw 0 is south
            for (int turn : new int[] { 0, 2, 1, 3 }) {
                int w = (facing + turn) % 4;
                if (CityRoads.drivable(level, cx + WAYS[w][0], cz + WAYS[w][1], street)) {
                    way = w;
                    break;
                }
            }
            if (way < 0)
                return null;
        }
        int want = 4 + random.nextInt(6), turns = 1 + random.nextInt(2);
        boolean parked = false; // its last stops are a car park's, laid by CarParks
        for (int step = 0; step < 40; step++) {
            ChunkPos ring = CityRoads.ringCentre(level, cx, cz);
            int out;
            if (ring != null) {
                // on a roundabout: on round it, or off by this arm (not straight back out the way it came in)
                int at = ringIndex(cx - ring.x(), cz - ring.z());
                boolean arm = at % 2 == 0;
                int outward = arm ? wayOf(RING[at][0], RING[at][1]) : -1;
                boolean cameIn = !chunks.isEmpty() && outward >= 0 && chunks.get(chunks.size() - 1)[2] == (outward + 2) % 4;
                if (arm && !cameIn && CityRoads.drivable(level, cx + WAYS[outward][0], cz + WAYS[outward][1], street)
                        && random.nextInt(2) == 0) {
                    out = outward;
                } else {
                    int[] to = RING[Math.floorMod(at + keep, RING.length)];
                    out = wayOf(ring.x() + to[0] - cx, ring.z() + to[1] - cz);
                    if (!CityRoads.drivable(level, cx + WAYS[out][0], cz + WAYS[out][1], street))
                        return null; // a ring with a piece missing
                }
            } else {
                if (!CityRoads.drivable(level, cx, cz, street))
                    return null; // the street it turned on to is not there to drive
                boolean ahead = CityRoads.drivable(level, cx + WAYS[way][0], cz + WAYS[way][1], street);
                int left = (way + 3) % 4, right = (way + 1) % 4;
                boolean canLeft = CityRoads.drivable(level, cx + WAYS[left][0], cz + WAYS[left][1], street);
                boolean canRight = CityRoads.drivable(level, cx + WAYS[right][0], cz + WAYS[right][1], street);
                boolean straightStreet = ahead && !canLeft && !canRight;
                // a car park beside this street (or off this crossroads), a few streets on: mostly it turns in,
                // where there is a bay
                if (chunks.size() >= PARK_AFTER) {
                    boolean leftFirst = random.nextBoolean();
                    for (int i = 0; i < 2 && !parked; i++) {
                        int side = (i == 0) == leftFirst ? left : right;
                        int px = cx + WAYS[side][0], pz = cz + WAYS[side][1];
                        boolean multi = Decks.is(level, px, pz, street);
                        if ((multi || CityRoads.parking(level, px, pz)) && random.nextInt(3) < PARK_IN) {
                            Trip tail = new Trip();
                            if (multi ? Decks.enter(level, car, street, cx, cz, way, side, random, tail)
                                    : CarParks.enter(level, car, street, cx, cz, way, side, random, tail)) {
                                lay(trip, chunks, built, street + 1);
                                trip.stops.addAll(tail.stops);
                                trip.parkedYaw = tail.parkedYaw;
                                trip.outX = tail.outX;
                                trip.outZ = tail.outZ;
                                parked = true;
                            }
                        }
                    }
                    if (parked)
                        break;
                }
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
        if (parked)
            return trip.open(level, new Vec3(from.x, Math.round(from.y), from.z), street + 1) ? trip : null;
        if (chunks.size() < 3 || CityRoads.ringCentre(level, cx, cz) != null)
            return null;
        // the last street must be a plain one, to park on
        int left = (way + 3) % 4, right = (way + 1) % 4;
        if (!CityRoads.drivable(level, cx, cz, street)
                || CityRoads.drivable(level, cx + WAYS[left][0], cz + WAYS[left][1], street)
                || CityRoads.drivable(level, cx + WAYS[right][0], cz + WAYS[right][1], street))
            return null;
        lay(trip, chunks, built, street + 1);
        trip.stops.add(new Stop(new Vec3(cx * 16 + 8 + sideX(way) * KERB, street + 1, cz * 16 + 8 + sideZ(way) * KERB), DRIVE));
        trip.parkedYaw = CarParks.yawOf(way);
        trip.outX = sideX(way) * 2.2;
        trip.outZ = sideZ(way) * 2.2;
        return trip.open(level, new Vec3(from.x, Math.round(from.y), from.z), street + 1) ? trip : null;
    }

    /** A little under half a car's width: what a street leg must have clear either side of its line. */
    private static final double SWEPT = 1.0;

    /**
     * Whether the way is open now, stop to stop: no block standing in any leg of it. The plan says where the
     * streets are, not what has since been stood on one (in the dev client a car sat against a few stray blocks a
     * step above the roadway until its drive was given up, 2026-12-02). A leg along a lane or an aisle is swept
     * whole; a slanting one (out from a kerb, in to one) only where it ends.
     */
    private boolean open(ServerLevel level, Vec3 from, int stand) {
        Vec3 was = from;
        for (Stop stop : stops) {
            if (stop.how() == TURN)
                continue; // a place to face, not to go to
            Vec3 at = stop.at();
            // all of it where things are moving: a car at the edge of what is loaded was called, set off and
            // stopped at once, over and over, each time the street ahead was not ticking
            if (!level.isPositionEntityTicking(net.minecraft.core.BlockPos.containing(at)))
                return false;
            // each leg at its own level (a multi-storey's decks); a ramp between two is taken on trust
            if (Math.abs(at.y - was.y) < 0.3) {
                boolean straight = Math.abs(at.x - was.x) < 0.3 || Math.abs(at.z - was.z) < 0.3;
                if (!CityRoads.clear(level, straight ? was.x : at.x, straight ? was.z : at.z, at.x, at.z,
                        (int) Math.round(at.y), SWEPT))
                    return false;
            }
            was = at;
        }
        return true;
    }

    /**
     * Where a drive is given up on a plain street: to the kerb beside it, so the car is not left standing in its
     * lane for every car behind to queue at. Null where it is not on a straight street, is at the kerb already,
     * or the kerb there is taken.
     */
    public static Trip pullOver(ServerLevel level, Entity car) {
        OptionalInt streetLevel = CityRoads.streetLevel(level);
        if (streetLevel.isEmpty())
            return null;
        int street = streetLevel.getAsInt();
        keepTo(level);
        Vec3 from = car.position();
        int cx = Mth.floor(from.x) >> 4, cz = Mth.floor(from.z) >> 4;
        if (!CityRoads.plainStreet(level, cx, cz, street))
            return null;
        int way = Math.floorMod(Math.round(car.getYRot() / 90F) + 2, 4), left = (way + 3) % 4, right = (way + 1) % 4;
        if (CityRoads.drivable(level, cx + WAYS[left][0], cz + WAYS[left][1], street)
                || CityRoads.drivable(level, cx + WAYS[right][0], cz + WAYS[right][1], street))
            return null; // a crossroads: nowhere to stand out of the way
        boolean alongZ = way == 0 || way == 2;
        Vec3 kerb = alongZ ? new Vec3(cx * 16 + 8 + sideX(way) * KERB, street + 1, from.z)
                : new Vec3(from.x, street + 1, cz * 16 + 8 + sideZ(way) * KERB);
        if (kerb.distanceTo(from) < 0.5 || !CityRoads.clear(level, kerb.x, kerb.z, kerb.x, kerb.z, street + 1, 1.2)
                || !level.getEntities(car, new net.minecraft.world.phys.AABB(kerb.x - 1.6, street + 1, kerb.z - 1.6,
                        kerb.x + 1.6, street + 2.6, kerb.z + 1.6),
                        // another car there; not whoever is walking by (on a crowded street someone always is, and
                        // the car was left in its lane for them: dev client, 2026-12-03)
                        e -> e.isPickable() && !(e instanceof net.minecraft.world.entity.LivingEntity living
                                && living.getType() != car.getType())).isEmpty())
            return null;
        Trip trip = new Trip();
        trip.stops.add(new Stop(kerb, CREEP));
        trip.parkedYaw = CarParks.yawOf(way);
        trip.outX = sideX(way) * 2.2;
        trip.outZ = sideZ(way) * 2.2;
        return trip;
    }

    /**
     * The streets as stops: for each chunk the corner, where it turns in it, and the place it leaves by. The first
     * {@code built} chunks have theirs already (the street a car park's way out joins).
     */
    private static void lay(Trip trip, List<int[]> chunks, int built, double y) {
        int came = built > 0 ? chunks.get(built - 1)[2] : -1;
        for (int[] c : chunks.subList(built, chunks.size())) {
            double mx = c[0] * 16 + 8, mz = c[1] * 16 + 8;
            int out = c[2];
            if (came >= 0 && came != out) // the corner: where the lane it is in meets the lane it is taking
                trip.stops.add(new Stop(new Vec3(mx + sideX(came) * LANE + sideX(out) * LANE, y, mz + sideZ(came) * LANE + sideZ(out) * LANE), DRIVE));
            trip.stops.add(new Stop(new Vec3(mx + sideX(out) * LANE + WAYS[out][0] * 8, y, mz + sideZ(out) * LANE + WAYS[out][1] * 8), DRIVE));
            came = out;
        }
    }

    private static int wayOf(int dx, int dz) {
        for (int w = 0; w < 4; w++)
            if (WAYS[w][0] == dx && WAYS[w][1] == dz)
                return w;
        return -1;
    }

    /**
     * The side of a way of travel that this plan's traffic keeps to: its lane and its kerb. Keeping right, east
     * of north and south of east; keeping left, the other.
     */
    static int sideX(int way) {
        return -WAYS[way][1] * keep;
    }

    static int sideZ(int way) {
        return WAYS[way][0] * keep;
    }

    /**
     * For a car that goes on from where it had pulled in to park and found the place taken: first sideways to its
     * lane, turning on the spot. Left to steer for the lane from behind the parked car it never got past it: it
     * waits for whatever is in front of its nose, and that was the parked car's corner (seen in the dev client,
     * 2026-12-02: five minutes behind it, and the drive given up).
     */
    public void fromKerb(Vec3 from, float yaw) {
        if (stops.isEmpty() || stops.get(0).how() != DRIVE)
            return;
        Vec3 first = stops.get(0).at();
        boolean alongZ = Math.floorMod(Math.round(yaw / 90F), 2) == 0; // the street it is on runs north and south
        Vec3 abreast = alongZ ? new Vec3(first.x, first.y, from.z) : new Vec3(from.x, first.y, first.z);
        if (abreast.distanceTo(from) > 0.4)
            stops.add(0, new Stop(abreast, CREEP));
    }

    public boolean last() {
        return next >= stops.size() - 1;
    }

    public Stop target() {
        return stops.get(Math.min(next, stops.size() - 1));
    }
}
