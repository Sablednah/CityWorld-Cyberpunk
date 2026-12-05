package com.sablednah.cityworldcyberpunk.traffic;

import java.lang.reflect.Method;
import java.util.Map;
import java.util.Optional;
import java.util.OptionalInt;
import java.util.Set;
import java.util.WeakHashMap;
import java.util.concurrent.ConcurrentHashMap;

import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.phys.shapes.CollisionContext;

/**
 * Where the city's streets are, read from CityWorld's public API ({@code CityWorldAPI.lotAtIfPlanned}: the lot a
 * chunk holds, never planning and never waiting; {@code lotAtAsync} to have one planned for later; and
 * {@code streetLevel}; a lot's {@code lotStyle} and {@code lotClass}). Called by name, so this mod still compiles against nothing but NeoForge, and where the
 * API is not to be found every chunk is simply unknown and nothing drives.
 *
 * <p>A street is a chunk CityWorld planned as a road whose roadway is in fact there to drive on: a block at the
 * street's level in the middle of the chunk and nothing standing on it. That leaves out a street paved over for a
 * market and a bridge's raised deck, which the plan alone does not tell apart.</p>
 */
public final class CityRoads {

    private CityRoads() {
    }

    public enum Kind {
        ROAD, ROUNDABOUT, PARKING, MULTI_STOREY, OTHER, UNKNOWN
    }

    private static boolean looked;
    private static Method lotIfPlanned, lotAsync, streetLevel, lotStyle, lotClass;
    /** CityWorld 7.4's; null on an older one, where traffic keeps right as it always did. */
    private static Method drivesOnLeft;
    private static final Map<ServerLevel, Boolean> LEFT = new WeakHashMap<>();

    private static synchronized boolean api() {
        if (!looked) {
            looked = true;
            try {
                Class<?> api = Class.forName("me.daddychurchill.CityWorld.api.CityWorldAPI");
                lotIfPlanned = api.getMethod("lotAtIfPlanned", ServerLevel.class, BlockPos.class);
                lotAsync = api.getMethod("lotAtAsync", ServerLevel.class, BlockPos.class);
                streetLevel = api.getMethod("streetLevel", ServerLevel.class);
                lotStyle = Class.forName("me.daddychurchill.CityWorld.api.LotInfo").getMethod("lotStyle");
                lotClass = Class.forName("me.daddychurchill.CityWorld.api.LotInfo").getMethod("lotClass");
            } catch (ReflectiveOperationException | LinkageError e) {
                lotIfPlanned = null;
            }
            try {
                if (lotIfPlanned != null)
                    drivesOnLeft = Class.forName("me.daddychurchill.CityWorld.api.CityWorldAPI").getMethod("drivesOnLeft", ServerLevel.class);
            } catch (ReflectiveOperationException | LinkageError e) {
                drivesOnLeft = null;
            }
        }
        return lotIfPlanned != null;
    }

    /** What each chunk of a level was planned as, once known: a plan does not change. */
    private static final Map<ServerLevel, Map<Long, Kind>> KNOWN = new WeakHashMap<>();
    private static final Set<Long> ASKED = ConcurrentHashMap.newKeySet();

    public static Kind kind(ServerLevel level, int cx, int cz) {
        if (!api())
            return Kind.UNKNOWN;
        Map<Long, Kind> known;
        synchronized (KNOWN) {
            known = KNOWN.computeIfAbsent(level, l -> new ConcurrentHashMap<>());
        }
        long key = ChunkPos.asLong(cx, cz);
        Kind kind = known.get(key);
        if (kind != null)
            return kind;
        BlockPos at = new BlockPos(cx * 16 + 8, 0, cz * 16 + 8);
        try {
            Optional<?> lot = (Optional<?>) lotIfPlanned.invoke(null, level, at);
            if (lot.isEmpty()) {
                // not planned in this session (a world just loaded): ask for it, and know it next time
                if (ASKED.size() < 4096 && ASKED.add(key ^ ((long) System.identityHashCode(level) << 40)))
                    lotAsync.invoke(null, level, at);
                return Kind.UNKNOWN;
            }
            String style = String.valueOf(lotStyle.invoke(lot.get()));
            kind = style.equals("ROAD") ? Kind.ROAD : style.equals("ROUNDABOUT") ? Kind.ROUNDABOUT
                    : "ParkingLot".equals(String.valueOf(lotClass.invoke(lot.get()))) ? Kind.PARKING
                    : "MultiStoreyCarParkLot".equals(String.valueOf(lotClass.invoke(lot.get()))) ? Kind.MULTI_STOREY : Kind.OTHER;
            known.put(key, kind);
            return kind;
        } catch (ReflectiveOperationException | RuntimeException e) {
            return Kind.UNKNOWN;
        }
    }

    /**
     * Whether this world's traffic keeps to the left (CityWorld's {@code roads.driveOnLeft}, Customize's "Drive
     * on"; owner, 2026-12-04: "have them drive according to the left/right toggle in settings"). A world's
     * settings do not change while it runs, so it is asked once a level. Server thread.
     */
    public static boolean drivesOnLeft(ServerLevel level) {
        Boolean known = LEFT.get(level);
        if (known == null) {
            known = false;
            if (api() && drivesOnLeft != null)
                try {
                    known = ((java.util.Optional<?>) drivesOnLeft.invoke(null, level)).map(Boolean.TRUE::equals).orElse(false);
                } catch (ReflectiveOperationException | RuntimeException e) {
                    known = false;
                }
            LEFT.put(level, known);
        }
        return known;
    }

    public static OptionalInt streetLevel(ServerLevel level) {
        if (!api())
            return OptionalInt.empty();
        try {
            return (OptionalInt) streetLevel.invoke(null, level);
        } catch (ReflectiveOperationException | RuntimeException e) {
            return OptionalInt.empty();
        }
    }

    /** Whether a chunk is a street a car can use now: planned as a road, loaded, and its roadway open. */
    public static boolean drivable(ServerLevel level, int cx, int cz, int street) {
        if (kind(level, cx, cz) != Kind.ROAD || level.getChunkSource().getChunkNow(cx, cz) == null)
            return false;
        BlockPos road = new BlockPos(cx * 16 + 8, street, cz * 16 + 8);
        return !level.getBlockState(road).getCollisionShape(level, road).isEmpty()
                && level.getBlockState(road.above()).getCollisionShape(level, road.above(), CollisionContext.empty()).isEmpty()
                && level.getBlockState(road.above(2)).getCollisionShape(level, road.above(2), CollisionContext.empty()).isEmpty();
    }

    /**
     * Whether a car could pass along a straight line between two places, for the blocks there: nothing standing in
     * a strip {@code half} wide either side of the line, from a step above the ground to a car's height. (A kerb's
     * lip and a painted line are under the step. What stands on a street is not always in the plan: rubble, a
     * thing a spawn file put there, something a player built.)
     */
    public static boolean clear(ServerLevel level, double x0, double z0, double x1, double z1, int stand, double half) {
        return com.sablednah.cityworldcyberpunk.compat.Blocked.none(level, new net.minecraft.world.phys.AABB(Math.min(x0, x1) - half, stand + 0.2,
                Math.min(z0, z1) - half, Math.max(x0, x1) + half, stand + 1.7, Math.max(z0, z1) + half));
    }

    /** Whether a chunk is a street and no part of a roundabout's ring: one a car may turn on to from a car park. */
    public static boolean plainStreet(ServerLevel level, int cx, int cz, int street) {
        return drivable(level, cx, cz, street) && ringCentre(level, cx, cz) == null;
    }

    /**
     * Whether a chunk is a surface car park (CityWorld's {@code ParkingLot}: a district's own, or a mall's) that is
     * loaded. Its layout is CarParks' to know. A multi-storey is another lot, and Decks' to know.
     */
    public static boolean parking(ServerLevel level, int cx, int cz) {
        return kind(level, cx, cz) == Kind.PARKING && level.getChunkSource().getChunkNow(cx, cz) != null;
    }

    /** The middle of the roundabout a chunk is part of the ring of, or null. */
    public static ChunkPos ringCentre(ServerLevel level, int cx, int cz) {
        for (int dx = -1; dx <= 1; dx++)
            for (int dz = -1; dz <= 1; dz++)
                if ((dx != 0 || dz != 0) && kind(level, cx + dx, cz + dz) == Kind.ROUNDABOUT)
                    return new ChunkPos(cx + dx, cz + dz);
        return null;
    }
}
