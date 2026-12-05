package com.sablednah.cityworldcyberpunk.entity;

import java.util.ArrayList;
import java.util.EnumSet;
import java.util.List;
import java.util.Optional;

import com.sablednah.cityworldcyberpunk.CyberpunkMod;
import com.sablednah.cityworldcyberpunk.block.RatCageBlock;

import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.tags.TagKey;
import net.minecraft.util.Mth;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.AgeableMob;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.TamableAnimal;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.AvoidEntityGoal;
import net.minecraft.world.entity.ai.goal.FloatGoal;
import net.minecraft.world.entity.ai.goal.FollowOwnerGoal;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.ai.goal.PanicGoal;
import net.minecraft.world.entity.ai.goal.RandomLookAroundGoal;
import net.minecraft.world.entity.ai.goal.SitWhenOrderedToGoal;
import net.minecraft.world.entity.ai.goal.TemptGoal;
import net.minecraft.world.entity.ai.goal.WaterAvoidingRandomStrollGoal;
import net.minecraft.world.entity.animal.Cat;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;

/**
 * A rat (owner's brief: "alleys with dumpsters and garbage piles (rat mobs?)"). Wild, it harms nobody: it noses
 * about the rubbish, and bolts from a player who comes within a few blocks and from any cat. CityWorld stands them
 * in the alleys through spawn files (data/cityworld_cyberpunk/cityworld/spawn/rat_*.json); they do not spawn by
 * themselves.
 *
 * <p><b>A pet</b> (owner, 2026-11-29: "tame with grains and fruits. If they can sit on players' shoulders - and
 * sometimes stand on hind legs to look around that'd be cool. tamed rats will curl up in beds and happily play and
 * nap inside a cage - and follow owner"). A rat does not run from someone holding its food (item tag {@code
 * cityworld_cyberpunk:rat_food}), and fed it, one time in three, is theirs. A tame rat follows its owner; used with
 * an empty hand it sits (curled up) or gets up; used while sneaking it climbs to its owner's shoulder, and comes
 * down when they stay crouched for two seconds (it is on their shoulder for this session: it gets down if they leave). Put in a cage (block/RatCageBlock) it lives there: it wanders the
 * cage, naps in a bed, plays in a tube, and stands up to look out. Any rat stands up on its hind legs now and then.
 */
public class RatEntity extends TamableAnimal {

    public static final TagKey<Item> FOOD = TagKey.create(Registries.ITEM,
            new ResourceLocation(CyberpunkMod.MODID, "rat_food"));

    private static final EntityDataAccessor<Boolean> STANDING = SynchedEntityData.defineId(RatEntity.class,
            EntityDataSerializers.BOOLEAN);
    private static final EntityDataAccessor<Boolean> CURLED = SynchedEntityData.defineId(RatEntity.class,
            EntityDataSerializers.BOOLEAN);
    private static final EntityDataAccessor<Optional<BlockPos>> CAGE = SynchedEntityData.defineId(RatEntity.class,
            EntityDataSerializers.OPTIONAL_BLOCK_POS);
    /** Whose shoulder it is on: that player's entity id, so both sides can find them. */
    private static final EntityDataAccessor<java.util.OptionalInt> PERCH = SynchedEntityData.defineId(RatEntity.class,
            EntityDataSerializers.OPTIONAL_UNSIGNED_INT);

    /** How long its owner has been crouched with it on their shoulder. */
    private int crouched;

    public RatEntity(EntityType<? extends RatEntity> type, Level level) {
        super(type, level);
    }

    @Override
    protected float getStandingEyeHeight(net.minecraft.world.entity.Pose pose, net.minecraft.world.entity.EntityDimensions size) {
        return 0.2F; // (1.20.1: the later lines' type builder says this, eyeHeight)
    }

    public static AttributeSupplier.Builder createAttributes() {
        // (1.21.1: a plain mob's set. The later lines' tempt goal reads minecraft:tempt_range and needs an animal's
        // set; this line has neither that attribute nor a set for animals, and its tempt goal reads none.)
        return net.minecraft.world.entity.Mob.createMobAttributes().add(Attributes.MAX_HEALTH, 4.0)
                .add(Attributes.MOVEMENT_SPEED, 0.3);
    }

    @Override
    protected void defineSynchedData() {
        super.defineSynchedData();
        entityData.define(STANDING, false);
        entityData.define(CURLED, false);
        entityData.define(CAGE, Optional.empty());
        entityData.define(PERCH, java.util.OptionalInt.empty());
    }

    @Override
    protected void registerGoals() {
        // on a shoulder it does nothing of its own
        goalSelector.addGoal(0, new Goal() {
            {
                setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP));
            }

            @Override
            public boolean canUse() {
                return isPerched();
            }
        });
        goalSelector.addGoal(1, new FloatGoal(this));
        goalSelector.addGoal(1, new CageLife(this));
        goalSelector.addGoal(2, new SitWhenOrderedToGoal(this));
        goalSelector.addGoal(3, new PanicGoal(this, 1.8) {
            @Override
            public boolean canUse() {
                return !isTame() && super.canUse();
            }
        });
        goalSelector.addGoal(4, new TemptGoal(this, 1.1, net.minecraft.world.item.crafting.Ingredient.of(FOOD), false));
        goalSelector.addGoal(5, new AvoidEntityGoal<>(this, Cat.class, 10.0F, 1.4, 1.9));
        // a wild rat keeps clear of people, unless one is holding out something to eat
        goalSelector.addGoal(6, new AvoidEntityGoal<>(this, Player.class, 5.0F, 1.2, 1.7,
                living -> !isTame() && living instanceof Player player && !player.getMainHandItem().is(FOOD)
                        && !player.getOffhandItem().is(FOOD)));
        // ...and of the people of the city, who do not care for them (owner, 2026-11-27)
        goalSelector.addGoal(6, new AvoidEntityGoal<>(this, net.minecraft.world.entity.npc.AbstractVillager.class,
                4.0F, 1.2, 1.6, living -> !isTame()));
        goalSelector.addGoal(7, new FollowOwnerGoal(this, 1.3, 5.0F, 2.0F, false));
        goalSelector.addGoal(8, new StandUp(this));
        goalSelector.addGoal(9, new NoseInRubbish(this));
        goalSelector.addGoal(10, new WaterAvoidingRandomStrollGoal(this, 1.0));
        goalSelector.addGoal(11, new RandomLookAroundGoal(this));
    }

    // ---- a pet --------------------------------------------------------------------------------------------------

    @Override
    public boolean isFood(ItemStack stack) {
        return stack.is(FOOD);
    }

    @Override
    public AgeableMob getBreedOffspring(ServerLevel level, AgeableMob other) {
        return null;
    }

    @Override
    public boolean canFallInLove() {
        return false;
    }

    @Override
    public InteractionResult mobInteract(Player player, InteractionHand hand) {
        ItemStack held = player.getItemInHand(hand);
        if (!isTame() && held.is(FOOD)) {
            usePlayerItem(player, hand, held);
            if (!level().isClientSide()) {
                if (random.nextInt(3) == 0 && !net.minecraftforge.event.ForgeEventFactory.onAnimalTame(this, player)) {
                    tame(player);
                    navigation.stop();
                    level().broadcastEntityEvent(this, (byte) 7);
                } else
                    level().broadcastEntityEvent(this, (byte) 6);
            }
            return InteractionResult.sidedSuccess(level().isClientSide());
        }
        if (isTame() && isOwnedBy(player)) {
            if (!level().isClientSide()) {
                if (held.is(FOOD) && getHealth() < getMaxHealth()) {
                    usePlayerItem(player, hand, held);
                    heal(2.0F);
                } else if (player.isSecondaryUseActive() && !isCaged()) {
                    // up on to the shoulder (one rat at a time)
                    if (perchedOn(player) == null)
                        perchOn(player);
                } else if (!isCaged())
                    setOrderedToSit(!isOrderedToSit());
            }
            return InteractionResult.sidedSuccess(level().isClientSide());
        }
        return super.mobInteract(player, hand);
    }

    // ---- on a shoulder ---------------------------------------------------------------------------------------
    // The game lets nothing ride a player (a player's entity type does not save, and startRiding refuses a vehicle
    // that does not), and it draws only a parrot from the shoulder data it keeps. So a rat on a shoulder is still
    // its own entity in the world: each tick, on the server and on every client, it puts itself beside its
    // owner's head. Moved after its own tick, from where it was put the tick before, it is drawn gliding with them.

    public boolean isPerched() {
        return entityData.get(PERCH).isPresent();
    }

    private Player perchOwner() {
        var id = entityData.get(PERCH);
        return id.isPresent() && level().getEntity(id.getAsInt()) instanceof Player player ? player : null;
    }

    /** The rat on this player's shoulder, if there is one. */
    public static RatEntity perchedOn(Player player) {
        for (RatEntity rat : player.level().getEntitiesOfClass(RatEntity.class, player.getBoundingBox().inflate(2),
                r -> r.perchOwner() == player))
            return rat;
        return null;
    }

    public void perchOn(Player player) {
        setOrderedToSit(false);
        navigation.stop();
        entityData.set(STANDING, false);
        entityData.set(CURLED, false);
        entityData.set(PERCH, java.util.OptionalInt.of(player.getId()));
        crouched = 0;
        hold(player);
    }

    public void hopOff() {
        Player owner = perchOwner();
        entityData.set(PERCH, java.util.OptionalInt.empty());
        if (owner != null)
            moveTo(owner.getX(), owner.getY(), owner.getZ(), owner.getYRot(), 0);
    }

    private void hold(Player owner) {
        float yaw = owner.yBodyRot * Mth.DEG_TO_RAD;
        double side = 0.36;
        setPos(owner.getX() - Mth.cos(yaw) * side, owner.getY() + owner.getBbHeight() * 0.78,
                owner.getZ() - Mth.sin(yaw) * side);
        setDeltaMovement(net.minecraft.world.phys.Vec3.ZERO);
        setYRot(owner.yBodyRot);
        yBodyRot = yHeadRot = owner.yBodyRot;
        fallDistance = 0;
        setOnGround(true);
    }

    @Override
    public boolean isPushable() {
        return !isPerched() && super.isPushable();
    }

    /**
     * A rat on a shoulder pushes nobody. Every living thing shoves whatever its box touches, each tick, and the box of
     * a rat held at its owner's shoulder touches its owner: they were walked about while trying to stand still
     * (owner, 2026-11-30). One rat is let off: a rat named Remy steers whoever carries it, as that rat would.
     */
    @Override
    protected void pushEntities() {
        if (isPerched() && !isRemy())
            return;
        super.pushEntities();
    }

    private boolean isRemy() {
        return hasCustomName() && "remy".equalsIgnoreCase(getCustomName().getString().trim());
    }

    @Override
    public boolean isPickable() {
        return !isPerched() && super.isPickable(); // or it would be in the way of everything its owner clicks on
    }

    @Override
    public boolean isInvulnerableTo(DamageSource source) {
        return isPerched() && source.is(net.minecraft.world.damagesource.DamageTypes.IN_WALL) || super.isInvulnerableTo(source);
    }

    @Override
    public void tick() {
        super.tick();
        Player perch = perchOwner();
        if (perch != null && perch.isAlive())
            hold(perch);
        if (level().isClientSide())
            return;
        // it comes down off the shoulder when its owner stays crouched, gets wet, or is gone
        if (isPerched()) {
            if (perch == null || !perch.isAlive() || perch.isSpectator())
                hopOff();
            else {
                crouched = perch.isShiftKeyDown() ? crouched + 1 : 0;
                if (crouched >= 40 || perch.isInWater()) {
                    hopOff();
                    crouched = 0;
                }
            }
        }
        // a sitting pet curls up; a caged one's pose is its cage life's own
        if (!isCaged())
            entityData.set(CURLED, isTame() && isInSittingPose());
        // a cage that is no longer there lets it go
        if (isCaged() && tickCount % 20 == 0 && !(level().getBlockState(cage()).getBlock() instanceof RatCageBlock))
            setCage(null);
    }

    public boolean isStanding() {
        return entityData.get(STANDING);
    }

    public boolean isCurled() {
        return entityData.get(CURLED);
    }

    public boolean isCaged() {
        return entityData.get(CAGE).isPresent();
    }

    public BlockPos cage() {
        return entityData.get(CAGE).orElse(null);
    }

    /** Puts the rat in the cage that has a cell here (it is set down in that cell), or lets it out with null. */
    public void setCage(BlockPos cell) {
        entityData.set(CAGE, Optional.ofNullable(cell));
        entityData.set(STANDING, false);
        entityData.set(CURLED, false);
        if (cell != null) {
            entityData.set(PERCH, java.util.OptionalInt.empty());
            setOrderedToSit(false);
            navigation.stop();
            moveTo(cell.getX() + 0.5, cell.getY() + 0.07, cell.getZ() + 0.5, getYRot(), 0);
        }
    }

    @Override
    public void addAdditionalSaveData(CompoundTag output) {
        super.addAdditionalSaveData(output);
        // (three ints, as the position's codec writes it on the other lines)
        if (cage() != null)
            output.putIntArray("Cage", new int[] { cage().getX(), cage().getY(), cage().getZ() });
    }

    @Override
    public void readAdditionalSaveData(CompoundTag input) {
        super.readAdditionalSaveData(input);
        int[] cage = input.getIntArray("Cage"); // (empty where there is no such key)
        entityData.set(CAGE, cage.length == 3 ? Optional.of(new BlockPos(cage[0], cage[1], cage[2])) : Optional.empty());
    }

    /** Up on its hind legs for a few seconds, looking about: any rat with nothing better to do. */
    private static class StandUp extends Goal {
        private final RatEntity rat;
        private int left;

        StandUp(RatEntity rat) {
            this.rat = rat;
            setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK));
        }

        @Override
        public boolean canUse() {
            return !rat.isCaged() && !rat.isInSittingPose() && !rat.isPerched() && rat.onGround()
                    && rat.getNavigation().isDone() && rat.getRandom().nextInt(reducedTickDelay(400)) == 0;
        }

        @Override
        public void start() {
            left = adjustedTickDelay(60 + rat.getRandom().nextInt(60));
            rat.entityData.set(STANDING, true);
            rat.getNavigation().stop();
        }

        @Override
        public boolean canContinueToUse() {
            return left > 0 && !rat.isInSittingPose() && !rat.isCaged();
        }

        @Override
        public void tick() {
            left--;
            if (rat.getRandom().nextInt(15) == 0)
                rat.getLookControl().setLookAt(rat.getX() + rat.getRandom().nextGaussian() * 6, rat.getEyeY() + 1.5,
                        rat.getZ() + rat.getRandom().nextGaussian() * 6);
        }

        @Override
        public void stop() {
            rat.entityData.set(STANDING, false);
        }
    }

    /**
     * Life in a cage: the rat keeps to the cells of the cage it was put in. It wanders from cell to cell, naps
     * curled up (in a bed, where the cage has one), plays where there is a tube, and stands up to look out. It
     * walks straight to where it is going: a cage is open inside, and the game's path-finding would send it at the
     * bars.
     */
    private static class CageLife extends Goal {
        private final RatEntity rat;
        private List<BlockPos> cells = List.of();
        private int refresh, left;
        private BlockPos target;
        private int doing; // 0 wandering, 1 napping, 2 playing, 3 looking out

        CageLife(RatEntity rat) {
            this.rat = rat;
            setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP));
        }

        @Override
        public boolean canUse() {
            return rat.isCaged();
        }

        @Override
        public boolean requiresUpdateEveryTick() {
            return true;
        }

        @Override
        public void start() {
            refresh = 0;
            left = 0;
        }

        @Override
        public void stop() {
            rat.entityData.set(STANDING, false);
            rat.entityData.set(CURLED, false);
        }

        private void decide() {
            var random = rat.getRandom();
            // the cells it can stand in: those of the cage with no cage cell under them
            List<BlockPos> floor = new ArrayList<>(), beds = new ArrayList<>(), tubes = new ArrayList<>();
            for (BlockPos p : cells) {
                var state = rat.level().getBlockState(p);
                if (!(state.getBlock() instanceof RatCageBlock) || state.getValue(RatCageBlock.DOWN))
                    continue;
                floor.add(p);
                if (state.getValue(RatCageBlock.BED))
                    beds.add(p);
                if (state.getValue(RatCageBlock.TUBE))
                    tubes.add(p);
            }
            if (floor.isEmpty()) {
                target = null;
                left = 40;
                return;
            }
            int roll = random.nextInt(100);
            if (roll < 30) {
                doing = 1;
                target = (beds.isEmpty() ? floor : beds).get(random.nextInt((beds.isEmpty() ? floor : beds).size()));
                left = 200 + random.nextInt(400);
            } else if (roll < 50 && !tubes.isEmpty()) {
                doing = 2;
                target = tubes.get(random.nextInt(tubes.size()));
                left = 80 + random.nextInt(80);
            } else if (roll < 62) {
                doing = 3;
                target = null;
                left = 60 + random.nextInt(60);
            } else {
                doing = 0;
                target = floor.get(random.nextInt(floor.size()));
                left = 40 + random.nextInt(80);
            }
        }

        @Override
        public void tick() {
            if (--refresh <= 0) {
                cells = RatCageBlock.cells(rat.level(), rat.cage(), 256);
                refresh = 100;
            }
            if (--left <= 0) {
                rat.entityData.set(STANDING, false);
                rat.entityData.set(CURLED, false);
                decide();
            }
            boolean there = true;
            if (target != null) {
                double tx = target.getX() + 0.5, tz = target.getZ() + 0.5;
                there = rat.distanceToSqr(tx, rat.getY(), tz) < 0.09;
                if (!there)
                    rat.getMoveControl().setWantedPosition(tx, rat.getY(), tz, 0.7);
            }
            switch (doing) {
            case 1 -> rat.entityData.set(CURLED, there);
            case 2 -> {
                // a hop and a spin, and it is plainly pleased with itself
                if (there && rat.onGround() && rat.getRandom().nextInt(12) == 0) {
                    rat.getJumpControl().jump();
                    rat.setYRot(rat.getYRot() + 90);
                    if (rat.level() instanceof ServerLevel level && rat.getRandom().nextInt(3) == 0)
                        level.sendParticles(ParticleTypes.HAPPY_VILLAGER, rat.getX(), rat.getY() + 0.4, rat.getZ(), 2, 0.2, 0.2,
                                0.2, 0);
                }
            }
            case 3 -> {
                rat.entityData.set(STANDING, true);
                if (rat.getRandom().nextInt(20) == 0)
                    rat.getLookControl().setLookAt(rat.getX() + rat.getRandom().nextGaussian() * 6, rat.getEyeY() + 1,
                            rat.getZ() + rat.getRandom().nextGaussian() * 6);
            }
            default -> {
            }
            }
        }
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
     * Now and then a wild rat makes for the nearest rubbish and noses about beside it for a while (the owner saw
     * them at the bins, where CityWorld stands them, and asked whether that was by design: now it is).
     */
    private static class NoseInRubbish extends net.minecraft.world.entity.ai.goal.MoveToBlockGoal {
        private final RatEntity rat;

        NoseInRubbish(RatEntity rat) {
            super(rat, 1.0, 10, 2);
            this.rat = rat;
        }

        @Override
        public boolean canUse() {
            return !rat.isTame() && super.canUse();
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
        return isCurled() ? null : com.sablednah.cityworldcyberpunk.CyberEntities.RAT_SQUEAK.get();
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
