package com.sablednah.cityworldcyberpunk.entity;

import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.PathfinderMob;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.AvoidEntityGoal;
import net.minecraft.world.entity.ai.goal.FloatGoal;
import net.minecraft.world.entity.ai.goal.PanicGoal;
import net.minecraft.world.entity.ai.goal.RandomLookAroundGoal;
import net.minecraft.world.entity.ai.goal.WaterAvoidingRandomStrollGoal;
import net.minecraft.world.entity.animal.feline.Cat;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;

/**
 * A rat (owner's brief: "alleys with dumpsters and garbage piles (rat mobs?)"). It harms nobody: it noses about the
 * rubbish, and bolts from a player who comes within a few blocks and from any cat. CityWorld stands them in the
 * alleys through spawn files (data/cityworld_cyberpunk/cityworld/spawn/rat_*.json); they do not spawn by themselves.
 */
public class RatEntity extends PathfinderMob {

    public RatEntity(EntityType<? extends RatEntity> type, Level level) {
        super(type, level);
    }

    public static AttributeSupplier.Builder createAttributes() {
        return Mob.createMobAttributes().add(Attributes.MAX_HEALTH, 4.0).add(Attributes.MOVEMENT_SPEED, 0.3);
    }

    @Override
    protected void registerGoals() {
        goalSelector.addGoal(0, new FloatGoal(this));
        goalSelector.addGoal(1, new PanicGoal(this, 1.8));
        goalSelector.addGoal(2, new AvoidEntityGoal<>(this, Cat.class, 10.0F, 1.4, 1.9));
        goalSelector.addGoal(3, new AvoidEntityGoal<>(this, Player.class, 5.0F, 1.2, 1.7));
        // ...and from the people of the city, who do not care for them (owner, 2026-11-27)
        goalSelector.addGoal(3, new AvoidEntityGoal<>(this, net.minecraft.world.entity.npc.villager.AbstractVillager.class,
                4.0F, 1.2, 1.6));
        goalSelector.addGoal(4, new NoseInRubbish(this));
        goalSelector.addGoal(5, new WaterAvoidingRandomStrollGoal(this, 1.0));
        goalSelector.addGoal(6, new RandomLookAroundGoal(this));
    }

    /** What a rat goes looking in: the mod's bags, bins, dumpsters and cardboard, and a composter. */
    static boolean rubbish(net.minecraft.world.level.block.state.BlockState state) {
        if (state.is(net.minecraft.world.level.block.Blocks.COMPOSTER))
            return true;
        var id = net.minecraft.core.registries.BuiltInRegistries.BLOCK.getKey(state.getBlock());
        String path = id.getPath();
        return id.getNamespace().equals(com.sablednah.cityworldcyberpunk.CyberpunkMod.MODID) && (path.contains("rubbish")
                || path.contains("dumpster") || path.contains("garbage") || path.contains("cardboard"));
    }

    /**
     * Now and then a rat makes for the nearest rubbish and noses about beside it for a while (the owner saw them at
     * the bins, where CityWorld stands them, and asked whether that was by design: now it is).
     */
    private static class NoseInRubbish extends net.minecraft.world.entity.ai.goal.MoveToBlockGoal {
        NoseInRubbish(RatEntity rat) {
            super(rat, 1.0, 10, 2);
        }

        @Override
        protected boolean isValidTarget(net.minecraft.world.level.LevelReader level, net.minecraft.core.BlockPos pos) {
            return rubbish(level.getBlockState(pos));
        }

        @Override
        public double acceptedDistance() {
            return 1.8; // beside it, not on it
        }

        @Override
        protected int nextStartTick(net.minecraft.world.entity.PathfinderMob mob) {
            return reducedTickDelay(200 + mob.getRandom().nextInt(400));
        }

        @Override
        public void tick() {
            super.tick();
            if (isReachedTarget() && mob.getRandom().nextInt(12) == 0)
                mob.getLookControl().setLookAt(blockPos.getX() + 0.5, blockPos.getY() + 0.3, blockPos.getZ() + 0.5);
        }
    }

    // little squeaks as it goes about, and a big one when it is hit or killed (owner, 2026-11-27)
    @Override
    protected SoundEvent getAmbientSound() {
        return com.sablednah.cityworldcyberpunk.CyberEntities.RAT_SQUEAK.get();
    }

    @Override
    public int getAmbientSoundInterval() {
        return 240;
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return com.sablednah.cityworldcyberpunk.CyberEntities.RAT_HURT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return com.sablednah.cityworldcyberpunk.CyberEntities.RAT_DEATH.get();
    }
}
