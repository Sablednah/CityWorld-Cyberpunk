package com.sablednah.cityworldcyberpunk.platform;

import com.sablednah.cityworldcyberpunk.CyberpunkMod;

import net.minecraft.core.registries.Registries;
import net.minecraft.resources.Identifier;
import net.minecraft.tags.TagKey;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityFluidInteraction;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.vehicle.boat.AbstractBoat;
import net.minecraft.world.level.material.Fluid;

/**
 * A body in one of the mod's liquids. The game asks everywhere for water and for lava by name, and NeoForge has it ask
 * for any liquid; here each mixin of mixin/ that has to do with it asks this. How deep a body is in them, and whether its
 * eyes are, the game itself keeps for every fluid (mixin/EntityMixin has it look where the stream goes too).
 */
public final class Swimming {

    /** Every liquid of the mod: data/cityworld_cyberpunk/tags/fluid/chemicals.json, written by scripts/fabric.py. */
    public static final TagKey<Fluid> CHEMICALS = TagKey.create(Registries.FLUID,
            Identifier.fromNamespaceAndPath(CyberpunkMod.MODID, "chemicals"));

    /** How hard their stream pushes: as water's. */
    private static final double PUSH = 0.014;

    private Swimming() {
    }

    /** Once a tick, when the game has looked what the body is in: lets the stream carry it, and does what being in one does. */
    public static boolean push(Entity entity, EntityFluidInteraction liquids) {
        if (!liquids.isInFluid(CHEMICALS))
            return false;
        if (entity.isPushedByFluid())
            liquids.applyCurrentTo(CHEMICALS, entity, PUSH);
        if (!(entity.getVehicle() instanceof AbstractBoat)) {
            entity.resetFallDistance();
            entity.clearFire();
        }
        return true;
    }

    public static double depth(Entity entity) {
        return entity.getFluidHeight(CHEMICALS);
    }

    public static boolean in(Entity entity) {
        return depth(entity) > 0;
    }

    /** With its eyes in one. */
    public static boolean under(Entity entity) {
        return in(entity) && entity.isEyeInFluid(CHEMICALS);
    }

    /** Deep enough that what can swim should. */
    public static boolean deep(Mob mob) {
        return depth(mob) > mob.getFluidJumpThreshold();
    }
}
