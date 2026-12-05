package com.sablednah.cityworldcyberpunk.compat;

import net.minecraft.world.level.CollisionGetter;
import net.minecraft.world.phys.AABB;

/** 1.20.1: whether no block stands in a box (the later lines' {@code noBlockCollision}; entities are not asked). */
public final class Blocked {

    private Blocked() {
    }

    public static boolean none(CollisionGetter level, AABB box) {
        return !level.getBlockCollisions(null, box).iterator().hasNext();
    }
}
