package com.sablednah.cityworldcyberpunk.entity;

import java.util.List;

import com.sablednah.cityworldcyberpunk.CyberEntities;

import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.tags.DamageTypeTags;
import net.minecraft.util.Mth;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityDimensions;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.storage.ValueInput;
import net.minecraft.world.level.storage.ValueOutput;
import net.minecraft.world.phys.Vec3;

/**
 * A hover car (owner's brief: "maybe sci-fi vehicles in the streets, simple drivable ones, no fuel or anything like
 * that"). Use it to get in. It glides: its nose swings round after the driver's look, never at once; it gathers
 * speed slowly and keeps it when the driver lets go; and through a turn it carries on sideways for a moment
 * before it bites (owner, 2026-11-27: "a bit harder to control and more glidey (think f-zero drifting)"). It climbs
 * a kerb or a step by itself. A second player may ride beside the driver. Hit it to pick it up. It needs no fuel
 * and takes no harm.
 *
 * <p>CityWorld parks them through its vehicle registry (data/cityworld_cyberpunk/cityworld/vehicle/hover_car.json):
 * car parks and kerbs, in one of five paints.</p>
 */
public class HoverCarEntity extends Mob {

    public static final List<String> PAINTS = List.of("red", "white", "black", "blue", "yellow");
    private static final EntityDataAccessor<Integer> PAINT = SynchedEntityData.defineId(HoverCarEntity.class,
            EntityDataSerializers.INT);

    public HoverCarEntity(EntityType<? extends HoverCarEntity> type, Level level) {
        super(type, level);
    }

    public static AttributeSupplier.Builder createAttributes() {
        return Mob.createMobAttributes().add(Attributes.MAX_HEALTH, 20.0).add(Attributes.MOVEMENT_SPEED, 0.42)
                .add(Attributes.STEP_HEIGHT, 1.1).add(Attributes.KNOCKBACK_RESISTANCE, 1.0);
    }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        super.defineSynchedData(builder);
        builder.define(PAINT, 0);
    }

    /** Which of {@link #PAINTS} it wears. */
    public int paint() {
        return Mth.clamp(entityData.get(PAINT), 0, PAINTS.size() - 1);
    }

    public void setPaint(int paint) {
        entityData.set(PAINT, Math.floorMod(paint, PAINTS.size()));
    }

    @Override
    protected void addAdditionalSaveData(ValueOutput output) {
        super.addAdditionalSaveData(output);
        output.putString("Paint", PAINTS.get(paint()));
    }

    @Override
    protected void readAdditionalSaveData(ValueInput input) {
        super.readAdditionalSaveData(input);
        setPaint(Math.max(0, PAINTS.indexOf(input.getStringOr("Paint", PAINTS.get(0)))));
    }

    // ---- driving: the way a saddled horse is ridden ----------------------------------------------------------

    @Override
    public LivingEntity getControllingPassenger() {
        return getFirstPassenger() instanceof Player player ? player : null;
    }

    /** A tick's push at full throttle, what a tick of gliding keeps of its speed, and of its sideways slide. */
    private static final double THRUST = 0.026, GLIDE = 0.97, GRIP = 0.9, TOP = 0.85, REVERSE = 0.3;
    /** How fast the nose follows the driver's look: a share of the angle left, at most this many degrees a tick. */
    private static final float SWING = 0.14F, SWING_MOST = 5.5F;

    @Override
    protected void tickRidden(Player driver, Vec3 input) {
        super.tickRidden(driver, input);
        float left = Mth.wrapDegrees(driver.getYRot() - getYRot());
        setRot(getYRot() + Mth.clamp(left * SWING, -SWING_MOST, SWING_MOST), 0);
        yBodyRot = yHeadRot = getYRot();
    }

    @Override
    public void travel(Vec3 input) {
        if (!(getControllingPassenger() instanceof Player)) {
            super.travel(input);
            return;
        }
        // its speed, as so much along its nose and so much across it: the throttle adds to the first, the air takes
        // a little of both, and the second (a slide) dies quicker than the first
        float yaw = getYRot() * Mth.DEG_TO_RAD;
        double fx = -Mth.sin(yaw), fz = Mth.cos(yaw);
        Vec3 speed = getDeltaMovement();
        double along = speed.x * fx + speed.z * fz, across = speed.x * fz + speed.z * -fx;
        along = Mth.clamp((along + input.z * THRUST) * GLIDE, -REVERSE, TOP);
        across = (across + input.x * THRUST) * GRIP;
        setDeltaMovement(fx * along + fz * across, speed.y - 0.08, fz * along - fx * across);
        move(net.minecraft.world.entity.MoverType.SELF, getDeltaMovement());
        if (horizontalCollision)
            setDeltaMovement(getDeltaMovement().multiply(0.4, 1, 0.4)); // a wall takes most of it
    }

    @Override
    protected Vec3 getRiddenInput(Player driver, Vec3 input) {
        float forward = driver.zza;
        if (forward <= 0)
            forward *= 0.5F; // braking and reversing are gentler than the throttle
        return new Vec3(driver.xxa * 0.4F, 0, forward);
    }

    @Override
    protected float getRiddenSpeed(Player driver) {
        return (float) getAttributeValue(Attributes.MOVEMENT_SPEED);
    }

    @Override
    protected InteractionResult mobInteract(Player player, InteractionHand hand) {
        if (player.isSecondaryUseActive() || getPassengers().size() >= 2)
            return InteractionResult.PASS;
        // Whoever gets in is turned to face the way the car does. The car steers to where its driver looks, so
        // boarding from the side swung it a quarter turn at once (owner, 2026-11-29: "the same view pivot when
        // entering a car so it doesn't spin 90deg on entering it").
        if (!level().isClientSide() && player.startRiding(this)
                && player instanceof net.minecraft.server.level.ServerPlayer rider)
            rider.forceSetRotation(getYRot(), false, 0.0F, true); // the yaw set, the pitch as it is
        return InteractionResult.SUCCESS;
    }

    @Override
    protected boolean canAddPassenger(Entity passenger) {
        return getPassengers().size() < 2;
    }

    @Override
    protected Vec3 getPassengerAttachmentPoint(Entity passenger, EntityDimensions dimensions, float scale) {
        // two seats abreast, the driver on the left
        // (on the seats, inside: the model's are half a block either side of its middle and half a block back)
        float side = getPassengers().indexOf(passenger) <= 0 ? 0.5F : -0.5F;
        return new Vec3(side, 0.5 + hover(0), -0.5).yRot(-getYRot() * Mth.DEG_TO_RAD);
    }

    // ---- hovering ----------------------------------------------------------------------------------------------
    // With someone aboard it lifts off the ground and bobs, and its nose dips as it gathers speed and lifts as it
    // loses it (owner, 2026-11-30: "when a hover car is occupied can it hover, like 4 or 5 pixels off the ground,
    // a very gentle bob ... pitch forward when accelerating and back when slowing"). Only how it is drawn and where
    // its riders sit: the box it collides with stays on the ground. Worked out each tick on both sides from where
    // the car is, so every player sees the same.

    /** How high it rides when manned (4.5 pixels), how far the bob goes each way, and a tick's share of the rest. */
    private static final float HOVER = 4.5F / 16, BOB = 0.6F / 16, RISE = 0.12F;
    /** Degrees of pitch for a block a tick of speed gained in a tick, the most it pitches, and how fast it follows. */
    private static final float PITCH = 200.0F, PITCH_MOST = 6.0F, PITCH_EASE = 0.2F;

    private float lift, liftO, tilt, tiltO;
    private double alongO;

    @Override
    public void tick() {
        super.tick();
        liftO = lift;
        tiltO = tilt;
        boolean manned = isVehicle();
        lift += ((manned ? HOVER : 0) - lift) * RISE;
        if (lift < 0.001F)
            lift = 0;
        float yaw = getYRot() * Mth.DEG_TO_RAD;
        double along = (getX() - xo) * -Mth.sin(yaw) + (getZ() - zo) * Mth.cos(yaw);
        float want = manned ? Mth.clamp((float) ((along - alongO) * PITCH), -PITCH_MOST, PITCH_MOST) : 0;
        alongO = along;
        tilt += (want - tilt) * PITCH_EASE;
    }

    /** How far off the ground it is drawn, bob and all. */
    public float hover(float partialTick) {
        float up = Mth.lerp(partialTick, liftO, lift);
        return up + Mth.sin((tickCount + partialTick) * 0.09F) * BOB * (up / HOVER);
    }

    /** Its pitch in degrees, nose down as it speeds up. */
    public float tilt(float partialTick) {
        return Mth.lerp(partialTick, tiltO, tilt);
    }

    // ---- a thing, not a creature -------------------------------------------------------------------------------

    @Override
    public boolean hurtServer(ServerLevel level, DamageSource source, float amount) {
        if (source.is(DamageTypeTags.BYPASSES_INVULNERABILITY))
            return super.hurtServer(level, source, amount);
        if (source.getEntity() instanceof Player player && source.getDirectEntity() == player) {
            // hit by hand: picked up, as a boat is
            ejectPassengers();
            if (!player.hasInfiniteMaterials())
                spawnAtLocation(level, new ItemStack(CyberEntities.HOVER_CAR_ITEM.get()));
            discard();
            return true;
        }
        return false;
    }

    @Override
    public ItemStack getPickResult() {
        return new ItemStack(CyberEntities.HOVER_CAR_ITEM.get());
    }

    @Override
    public boolean causeFallDamage(double distance, float multiplier, DamageSource source) {
        return false;
    }

    @Override
    public boolean removeWhenFarAway(double distance) {
        return false;
    }

    @Override
    public boolean isPushable() {
        return false;
    }

    @Override
    public boolean canBeAffected(net.minecraft.world.effect.MobEffectInstance effect) {
        return false;
    }

    @Override
    public boolean fireImmune() {
        return true;
    }

    @Override
    public boolean canBreatheUnderwater() {
        return true;
    }
}
