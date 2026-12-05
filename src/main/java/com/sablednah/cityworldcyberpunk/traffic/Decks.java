package com.sablednah.cityworldcyberpunk.traffic;

import java.util.ArrayList;
import java.util.List;

import com.sablednah.cityworldcyberpunk.traffic.CarParks.Exit;
import com.sablednah.cityworldcyberpunk.traffic.Trip.Stop;

import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

/**
 * Driving a multi-storey car park: out of a bay on any deck, down its ramps and on to a street; and off a street,
 * up to a deck with a bay to be had. (Owner, 2026-12-03: "yes re-lay the multi-storey decks for real vehicles".)
 *
 * <p>The layout is CityWorld's, for a world made with 7.4 (its {@code MultiStoreyCarParkLot}): decks four blocks
 * apart; on each, north to south, two ramp lanes three cells wide (rows 0 to 2 and 3 to 5), an aisle five wide
 * (rows 6 to 10) and four bays five deep, nose south. The way up from an even deck is the outer lane, rising east
 * from a foot at cell 4; from an odd deck the inner lane, rising west from cell 11. Each ramp is seven cells of
 * half a block and an eighth level with the deck above, with four or five flat cells beyond each end. So a car
 * climbing goes up one lane, comes across at its end and goes back up the other. A lane has no room to turn in:
 * a car comes across from one line to the next sideways, and turns about on the flat between the two lanes'
 * ends, where there is a circle's room.</p>
 *
 * <p>An older world's multi-storey (decks five apart, bays four deep, an aisle two wide) is told from this one by
 * its ramp, which runs two cells further, and is left alone.</p>
 */
final class Decks {

    private Decks() {
    }

    /** Deck to deck. */
    static final int RISE = 4;
    /** The lines a car keeps to, in cells of the chunk: the two ramp lanes, the aisle, the bays' middles. */
    static final double LANE1 = 1.5, LANE2 = 4.5, AISLE = 8.5, BAY_ROW = 13.5;
    static final double[] BAY = { 2.5, 6.5, 10.5, 14.5 };
    /** Where it stands on the flat at a ramp's west end and its east; where it turns about between the lanes. */
    private static final double WEST = 2.1, EAST = 13.9, TURN_WEST = 2.4, TURN_EAST = 13.6, TURN_ROW = 3.0;
    /** Where along the aisle it turns to come to the west ends and the east. */
    private static final double AISLE_WEST = 2.5, AISLE_EAST = 13.5;
    private static final double HALF = 1.13;

    /** Whether a chunk is a multi-storey of the layout this drives, and loaded. */
    static boolean is(ServerLevel level, int cx, int cz, int street) {
        if (CityRoads.kind(level, cx, cz) != CityRoads.Kind.MULTI_STOREY || level.getChunkSource().getChunkNow(cx, cz) == null)
            return false;
        // the outer ramp on the ground: full height at its eighth cell, and flat beyond it (the older ramp goes on)
        int x = cx * 16, z = cz * 16 + 1, y = street + 1;
        return solid(level, x + 11, y + RISE - 1, z) && solid(level, x + 5, y, z) && !solid(level, x + 12, y, z)
                && !solid(level, x + 2, y, z);
    }

    private static boolean solid(ServerLevel level, int x, int y, int z) {
        BlockPos at = new BlockPos(x, y, z);
        return !level.getBlockState(at).getCollisionShape(level, at).isEmpty();
    }

    /** How many decks: a floor over the middle of the aisle, every fourth block up. */
    static int levels(ServerLevel level, int cx, int cz, int street) {
        int levels = 1;
        while (levels < 8 && solid(level, cx * 16 + 8, street + levels * RISE, cz * 16 + 8))
            levels++;
        return levels;
    }

    /** The lane the way up from a deck is in. */
    private static int laneUp(int deck) {
        return deck % 2 == 0 ? 1 : 2;
    }

    /** A place on a deck, by its cells in the chunk. */
    private record Park(int cx, int cz, int street) {
        Vec3 at(double x, int deck, double z) {
            return new Vec3(cx * 16 + x, street + 1 + deck * RISE, cz * 16 + z);
        }

        int stand(int deck) {
            return street + 1 + deck * RISE;
        }
    }

    /** Whether a bay is a bay (on the ground with a street to the south the first is the way in) and empty. */
    private static boolean free(ServerLevel level, Entity car, Park park, int deck, int bay) {
        if (deck == 0 && bay == 0 && CityRoads.kind(level, park.cx, park.cz + 1) == CityRoads.Kind.ROAD)
            return false;
        Vec3 at = park.at(BAY[bay], deck, BAY_ROW);
        AABB box = new AABB(at.x - 1.2, at.y + 0.2, at.z - 2.2, at.x + 1.2, at.y + 1.7, at.z + 2.2);
        return com.sablednah.cityworldcyberpunk.compat.Blocked.none(level, box)
                && level.getEntities(car, box, e -> e.isPickable() || e instanceof LivingEntity).isEmpty();
    }

    /**
     * Whether another car is being driven in this chunk of the car park, on any deck. Its ramps and its aisle are
     * one car wide and go both ways: two cars met nose to nose on a ramp and neither drive was finished (dev
     * client, 2026-12-03). So one drive at a time begins or ends here; the next car waits its turn where it is
     * parked, or parks somewhere else.
     */
    private static boolean busy(ServerLevel level, Entity car, Park park, int levels) {
        AABB all = new AABB(park.cx * 16, park.street, park.cz * 16, park.cx * 16 + 16, park.stand(levels) + 2, park.cz * 16 + 16);
        return !level.getEntities(car, all, e -> e.getType() == car.getType() && e.isVehicle()).isEmpty();
    }

    private static boolean clear(ServerLevel level, Vec3 a, Vec3 b) {
        return CityRoads.clear(level, a.x, a.z, b.x, b.z, (int) Math.round(a.y), HALF);
    }

    // ---- between decks -----------------------------------------------------------------------------------------

    /** Facing east or west, from where it stands: the place to turn to. */
    private static Stop face(Vec3 from, boolean east) {
        return new Stop(new Vec3(from.x + (east ? 24 : -24), from.y, from.z), Trip.TURN);
    }

    /**
     * From the aisle of one deck to the aisle of another, by the ramps. Up: to the foot of the way up, sideways on
     * to its line, up it, and at its top either across to the aisle or, to go on up, sideways to the flat between
     * the lanes, about, sideways on to the other lane's line and up that. Down is the same the other way.
     */
    private static void climb(List<Stop> stops, Park park, int from, int to) {
        int deck = from;
        boolean first = true, east = false; // which end of the lanes it stands at, once on them
        while (deck != to) {
            boolean up = to > deck;
            int lane = laneUp(up ? deck : deck - 1), next = up ? deck + 1 : deck - 1;
            // the outer lane's foot is west and its top east; the inner lane's foot is east and its top west
            boolean startsEast = (lane == 1) != up;
            double line = lane == 1 ? LANE1 : LANE2;
            if (first) {
                Vec3 turn = park.at(startsEast ? AISLE_EAST : AISLE_WEST, deck, AISLE);
                stops.add(new Stop(turn, Trip.CREEP));
                stops.add(face(turn, !startsEast));
            } else {
                Vec3 turn = park.at(east ? TURN_EAST : TURN_WEST, deck, TURN_ROW);
                stops.add(new Stop(turn, Trip.SLIDE));
                stops.add(face(turn, !startsEast));
            }
            stops.add(new Stop(park.at(startsEast ? EAST : WEST, deck, line), Trip.SLIDE));
            stops.add(new Stop(park.at(startsEast ? WEST : EAST, next, line), Trip.CREEP));
            east = !startsEast;
            deck = next;
            first = false;
        }
        if (!first)
            stops.add(new Stop(park.at(east ? AISLE_EAST : AISLE_WEST, deck, AISLE), Trip.SLIDE));
    }

    // ---- out ---------------------------------------------------------------------------------------------------

    /**
     * The first part of a drive for a car standing in a multi-storey: out of its bay, down to the ground, and on
     * to a street by one of the ways in. Answers the street chunk it joins and the way it goes along it, or null.
     */
    static int[] leave(ServerLevel level, Entity car, int street, RandomSource random, Trip trip) {
        Vec3 from = car.position();
        Park park = new Park(Mth.floor(from.x) >> 4, Mth.floor(from.z) >> 4, street);
        int deck = (int) Math.round((from.y - (street + 1)) / RISE), levels = levels(level, park.cx, park.cz, street);
        if (deck < 0 || deck >= levels || Math.abs(from.y - park.stand(deck)) > 0.6 || busy(level, car, park, levels))
            return null;
        double lx = from.x - park.cx * 16, lz = from.z - park.cz * 16;
        List<Stop> stops = new ArrayList<>();
        Vec3 inAisle;
        if (Math.abs(lz - AISLE) < 2.4) {
            inAisle = park.at(lx, deck, AISLE);
            if (Math.abs(lz - AISLE) > 0.25)
                stops.add(new Stop(inAisle, Trip.SLIDE));
        } else if (lz > AISLE) {
            int bay = Mth.clamp(Mth.floor(lx / 4), 0, 3);
            if (Math.abs(lx - BAY[bay]) > 1.2)
                return null;
            inAisle = park.at(BAY[bay], deck, AISLE);
            if (!clear(level, park.at(BAY[bay], deck, lz), inAisle))
                return null;
            boolean noseOut = Math.abs(Mth.wrapDegrees(car.getYRot())) < 90; // nose south, to the edge
            stops.add(new Stop(inAisle, noseOut ? Trip.BACK : Trip.CREEP));
        } else {
            // on the flat at the end of a ramp lane (a drive given up there): across to the aisle from where it is.
            // On a ramp itself it is at no deck's level, and was turned away above: that one waits for a player
            if (lx > 4.3 && lx < 11.7)
                return null;
            inAisle = park.at(lx < 8 ? AISLE_WEST : AISLE_EAST, deck, AISLE);
            stops.add(new Stop(inAisle, Trip.SLIDE));
        }
        if (deck > 0) {
            climb(stops, park, deck, 0);
            inAisle = stops.get(stops.size() - 1).at();
        }
        // on the ground: along the aisle (and the aisles of the chunks joined to it) to a street at its end, or
        // out by this chunk's own way in to a street north or south of it
        List<Exit> exits = new ArrayList<>();
        List<Vec3> via = new ArrayList<>();
        int stand = street + 1;
        double az = park.cz * 16 + AISLE;
        for (int dir = -1; dir <= 1; dir += 2)
            for (int k = 0; k < 3; k++) {
                int px = park.cx + dir * k;
                if (k > 0 && !is(level, px, park.cz, street))
                    break;
                // north by the foot of the outer ramp (cells 0 to 3), south by the first bay
                for (int side = 0; side <= 2; side += 2) {
                    int nz = park.cz + (side == 0 ? -1 : 1);
                    double column = px * 16 + (side == 0 ? TURN_WEST : BAY[0]);
                    if ((k > 0 || dir > 0) && CarParks.joinable(level, px, nz, side, street)
                            && CityRoads.clear(level, inAisle.x, az, column, az, stand, HALF)
                            && CityRoads.clear(level, column, az, column, nz * 16 + 8, stand, HALF)) {
                        exits.add(new Exit(column, px, nz, side, column));
                        via.add(new Vec3(column, stand, az));
                    }
                }
                int ex = px + dir, came = dir > 0 ? 1 : 3;
                if (CarParks.joinable(level, ex, park.cz, came, street)) {
                    if (CityRoads.clear(level, inAisle.x, az, ex * 16 + 8, az, stand, HALF)) {
                        exits.add(new Exit(Double.NaN, ex, park.cz, came, az));
                        via.add(null);
                    }
                    break;
                }
            }
        if (exits.isEmpty())
            return null;
        int pick = random.nextInt(exits.size());
        trip.stops.addAll(stops);
        if (via.get(pick) != null && via.get(pick).distanceTo(inAisle) > 0.3)
            trip.stops.add(new Stop(via.get(pick), Trip.CREEP));
        return CarParks.join(level, exits.get(pick), stand, street, random, trip, Trip.CREEP);
    }

    // ---- in ----------------------------------------------------------------------------------------------------

    /**
     * The last part of a drive: off the street and into a bay, on the ground or up the ramps. The car is coming
     * along street chunk {@code ex, ez} heading {@code way}; the car park is the chunk on its {@code side}.
     */
    static boolean enter(ServerLevel level, Entity car, int street, int ex, int ez, int way, int side, RandomSource random,
            Trip trip) {
        Park park = new Park(ex + Trip.WAYS[side][0], ez + Trip.WAYS[side][1], street);
        int stand = street + 1;
        double mx = ex * 16 + 8, mz = ez * 16 + 8, az = park.cz * 16 + AISLE;
        Vec3 lane, inAisle;
        if (side == 0 || side == 2) {
            // north or south of an east-west street: in by the first bay (the street is south of it) or by the foot
            // of the outer ramp (north of it)
            double column = park.cx * 16 + (side == 0 ? BAY[0] : TURN_WEST);
            lane = new Vec3(column, stand, mz + Trip.sideZ(way) * Trip.LANE);
            inAisle = new Vec3(column, stand, az);
        } else {
            lane = new Vec3(mx + Trip.sideX(way) * Trip.LANE, stand, az);
            inAisle = park.at(side == 1 ? 1.5 : 14.5, 0, AISLE); // just inside, at the aisle's end
        }
        if (!CityRoads.clear(level, lane.x, lane.z, inAisle.x, inAisle.z, stand, HALF))
            return false;
        // a bay: of the decks that have one, mostly a low one
        int levels = levels(level, park.cx, park.cz, street);
        if (busy(level, car, park, levels))
            return false;
        List<int[]> bays = new ArrayList<>();
        for (int deck = 0; deck < levels && bays.isEmpty(); deck++) {
            for (int bay = 0; bay < 4; bay++)
                if (free(level, car, park, deck, bay) && clear(level, park.at(BAY[bay], deck, AISLE), park.at(BAY[bay], deck, BAY_ROW)))
                    bays.add(new int[] { deck, bay });
            if (!bays.isEmpty() && deck + 1 < levels && random.nextInt(3) == 0)
                bays.clear(); // one time in three it goes on up past a deck with room
        }
        if (bays.isEmpty())
            return false;
        int[] pick = bays.get(random.nextInt(bays.size()));
        trip.stops.add(new Stop(lane, Trip.SLOW));
        trip.stops.add(new Stop(inAisle, Trip.CREEP));
        if (pick[0] > 0)
            climb(trip.stops, park, 0, pick[0]);
        trip.stops.add(new Stop(park.at(BAY[pick[1]], pick[0], AISLE), Trip.CREEP));
        trip.stops.add(new Stop(park.at(BAY[pick[1]], pick[0], BAY_ROW), Trip.CREEP));
        trip.parkedYaw = 0;
        trip.outX = BAY[pick[1]] < 8 ? 2.0 : -2.0;
        trip.outZ = 0;
        return true;
    }
}
