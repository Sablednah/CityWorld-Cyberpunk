package com.sablednah.cityworldcyberpunk;

import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.npc.Villager;
import net.minecraft.world.level.entity.EntityTypeTest;
import com.sablednah.cityworldcyberpunk.platform.TickEvent;

/**
 * A crowd of villagers looks for its beds and its jobs more slowly.
 *
 * <p>Every villager with no bed, no job or no meeting place looks for one about every thirty ticks: all the points
 * of interest within 48 blocks, and a path to the nearest five. In a village of twenty that is nothing. A city
 * street has someone on most of its chunks, most of them with none of the three, and the search is most of what the
 * server does: the owner's world, 2026-12-03, about 1,100 villagers saved and 742 of them jobless, "getting a lot of
 * slowdowns generating - can't keep up"; in eleven of fourteen samples of the running game the server thread was in
 * that search (AcquirePoi), six reading the points and five finding paths.</p>
 *
 * <p>So the wait between one look and the next grows with the crowd: as the game has it up to a hundred villagers
 * loaded, and then longer by that wait again for each fifty more, to sixteen times. A villager in a crowd of five
 * hundred looks every ten seconds or so and not every second and a half, and takes that much longer to claim a bed
 * or a kiosk. The count is taken every five seconds; mixin/AcquirePoiMixin reads {@link #pace()}.</p>
 *
 * <p>Measured in the dev client with 408 villagers standing in one car park, the pace switched off, on and off
 * again in one run: 165 milliseconds a tick, 68, and 150 again (30 with the hundred the world had of its own).</p>
 */
public final class Crowds {

    private Crowds() {
    }

    /** How many villagers to each step of the pace, and the most it is slowed. */
    private static final int STEP = 50, MOST = 16;

    private static volatile int pace = 1;
    private static int tick;

    /** How many times the game's own wait a villager waits between looks for a point of interest. */
    public static int pace() {
        return pace;
    }


    static void onTick(TickEvent.ServerTickEvent event) {
        if (event.phase != TickEvent.Phase.END || ++tick % 100 != 0)
            return;
        int villagers = 0;
        for (ServerLevel level : com.sablednah.cityworldcyberpunk.platform.ServerLifecycleHooks.getCurrentServer().getAllLevels())
            villagers += level.getEntities(EntityTypeTest.forClass(Villager.class), v -> true).size();
        pace = Mth.clamp(villagers / STEP, 1, MOST);
    }
}
