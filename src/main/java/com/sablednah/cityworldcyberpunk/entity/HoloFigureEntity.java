package com.sablednah.cityworldcyberpunk.entity;

import net.minecraft.nbt.CompoundTag;
import net.minecraft.core.UUIDUtil;
import net.minecraft.nbt.Tag;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.tags.DamageTypeTags;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.level.Level;

/**
 * A figure of light: a player's shape and skin, drawn blue and see-through (owner, 2026-11-27: "no way to override
 * or replicate mannequins to make a holographic one?"). Minecraft's own mannequin is drawn by a renderer fixed to
 * its class, so this is the same idea as an entity of the mod's: it carries a player's profile, the client finds
 * the skin from it, and client/HoloFigureRenderer draws it as a hologram. It stands still, takes no harm, and a
 * statue plinth stands it (block/StatuePlinthBlockEntity) four times in ten.
 */
public class HoloFigureEntity extends Mob {

    // 1.20.1: who the figure is, as two of the game's own kinds of entity data: the player's id, and their name (the
    // later lines send a whole profile, which this line has no kind of data for)
    private static final EntityDataAccessor<java.util.Optional<java.util.UUID>> ID = SynchedEntityData.defineId(
            HoloFigureEntity.class, EntityDataSerializers.OPTIONAL_UUID);
    private static final EntityDataAccessor<String> NAME = SynchedEntityData.defineId(HoloFigureEntity.class,
            EntityDataSerializers.STRING);

    public HoloFigureEntity(EntityType<? extends HoloFigureEntity> type, Level level) {
        super(type, level);
    }

    @Override
    protected float getStandingEyeHeight(net.minecraft.world.entity.Pose pose, net.minecraft.world.entity.EntityDimensions size) {
        return 1.62F; // (1.20.1: the later lines' type builder says this, eyeHeight)
    }

    public static AttributeSupplier.Builder createAttributes() {
        return Mob.createMobAttributes();
    }

    @Override
    protected void defineSynchedData() {
        super.defineSynchedData();
        entityData.define(ID, java.util.Optional.empty());
        entityData.define(NAME, "");
    }

    /** Whose figure this is: their id, or nothing. */
    public java.util.Optional<java.util.UUID> profileId() {
        return entityData.get(ID);
    }

    /** Whose figure this is: their name, or "" (the plinth sends an id alone where it has one). */
    public String profileName() {
        return entityData.get(NAME);
    }

    // saved as the other lines save it: "profile" {id: [four ints], name}
    @Override
    public void addAdditionalSaveData(CompoundTag output) {
        super.addAdditionalSaveData(output);
        CompoundTag profile = new CompoundTag();
        profileId().ifPresent(id -> profile.putIntArray("id", UUIDUtil.uuidToIntArray(id)));
        if (!profileName().isEmpty())
            profile.putString("name", profileName());
        output.put("profile", profile);
    }

    @Override
    public void readAdditionalSaveData(CompoundTag input) {
        super.readAdditionalSaveData(input);
        if (input.contains("profile", Tag.TAG_COMPOUND)) {
            CompoundTag profile = input.getCompound("profile");
            int[] id = profile.getIntArray("id"); // (empty where there is none: the old NBT API answers empty)
            entityData.set(ID, id.length == 4 ? java.util.Optional.of(UUIDUtil.uuidFromIntArray(id)) : java.util.Optional.empty());
            entityData.set(NAME, profile.getString("name"));
        }
    }

    /** Light takes no harm, whatever the source: only its plinth takes it away (which discards it). */
    @Override
    public boolean hurt(DamageSource source, float amount) {
        // (but a figure whose plinth has gone from under it is put out by anything that bypasses invulnerability)
        return !com.sablednah.cityworldcyberpunk.CyberEntities.onPlinth(this)
                && source.is(DamageTypeTags.BYPASSES_INVULNERABILITY) && super.hurt(source, amount);
    }

    /** ...and {@code /kill} does nothing to it (owner, 2026-11-27: "still die to kill commands"). */
    @Override
    public void kill() {
        if (!com.sablednah.cityworldcyberpunk.CyberEntities.onPlinth(this))
            discard();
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
    protected void doPush(net.minecraft.world.entity.Entity entity) {
    }

    @Override
    public boolean canBeCollidedWith() {
        return false; // light: walk through it
    }
}
