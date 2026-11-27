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
 * that"). Use it to get in; it goes where the driver looks, at a good run, and climbs a kerb or a step by itself.
 * A second player may ride beside the driver. Hit it to pick it up. It needs no fuel and takes no harm.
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

    @Override
    protected void tickRidden(Player driver, Vec3 input) {
        super.tickRidden(driver, input);
        setRot(driver.getYRot(), 0);
        yRotO = yBodyRot = yHeadRot = getYRot();
    }

    @Override
    protected Vec3 getRiddenInput(Player driver, Vec3 input) {
        float forward = driver.zza;
        if (forward <= 0)
            forward *= 0.4F; // reversing is slow
        return new Vec3(driver.xxa * 0.3F, 0, forward);
    }

    @Override
    protected float getRiddenSpeed(Player driver) {
        return (float) getAttributeValue(Attributes.MOVEMENT_SPEED);
    }

    @Override
    protected InteractionResult mobInteract(Player player, InteractionHand hand) {
        if (player.isSecondaryUseActive() || getPassengers().size() >= 2)
            return InteractionResult.PASS;
        if (!level().isClientSide())
            player.startRiding(this);
        return InteractionResult.SUCCESS;
    }

    @Override
    protected boolean canAddPassenger(Entity passenger) {
        return getPassengers().size() < 2;
    }

    @Override
    protected Vec3 getPassengerAttachmentPoint(Entity passenger, EntityDimensions dimensions, float scale) {
        // two seats abreast, the driver on the left
        float side = getPassengers().indexOf(passenger) <= 0 ? 0.42F : -0.42F;
        return new Vec3(side, 0.35, 0.1).yRot(-getYRot() * Mth.DEG_TO_RAD);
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
