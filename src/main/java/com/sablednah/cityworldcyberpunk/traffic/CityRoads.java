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
 * {@code streetLevel}). Called by name, so this mod still compiles against nothing but NeoForge, and where the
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
        ROAD, ROUNDABOUT, OTHER, UNKNOWN
    }

    private static boolean looked;
    private static Method lotIfPlanned, lotAsync, streetLevel, lotStyle;

    private static synchronized boolean api() {
        if (!looked) {
            looked = true;
            try {
                Class<?> api = Class.forName("me.daddychurchill.CityWorld.api.CityWorldAPI");
                lotIfPlanned = api.getMethod("lotAtIfPlanned", ServerLevel.class, BlockPos.class);
                lotAsync = api.getMethod("lotAtAsync", ServerLevel.class, BlockPos.class);
                streetLevel = api.getMethod("streetLevel", ServerLevel.class);
                lotStyle = Class.forName("me.daddychurchill.CityWorld.api.LotInfo").getMethod("lotStyle");
            } catch (ReflectiveOperationException | LinkageError e) {
                lotIfPlanned = null;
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
            kind = style.equals("ROAD") ? Kind.ROAD : style.equals("ROUNDABOUT") ? Kind.ROUNDABOUT : Kind.OTHER;
            known.put(key, kind);
            return kind;
        } catch (ReflectiveOperationException | RuntimeException e) {
            return Kind.UNKNOWN;
        }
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

    /** The middle of the roundabout a chunk is part of the ring of, or null. */
    public static ChunkPos ringCentre(ServerLevel level, int cx, int cz) {
        for (int dx = -1; dx <= 1; dx++)
            for (int dz = -1; dz <= 1; dz++)
                if ((dx != 0 || dz != 0) && kind(level, cx + dx, cz + dz) == Kind.ROUNDABOUT)
                    return new ChunkPos(cx + dx, cz + dz);
        return null;
    }
}
