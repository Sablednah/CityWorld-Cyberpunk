package com.sablednah.cityworldcyberpunk.entity;

import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.NbtOps;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.tags.DamageTypeTags;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.item.component.ResolvableProfile;
import net.minecraft.world.level.Level;

/**
 * A figure of light: a player's shape and skin, drawn blue and see-through (owner, 2026-11-27: "no way to override
 * or replicate mannequins to make a holographic one?"). Minecraft's own mannequin is drawn by a renderer fixed to
 * its class, so this is the same idea as an entity of the mod's: it carries a player's profile, the client finds
 * the skin from it, and client/HoloFigureRenderer draws it as a hologram. It stands still, takes no harm, and a
 * statue plinth stands it (block/StatuePlinthBlockEntity) four times in ten.
 */
public class HoloFigureEntity extends Mob {

    // 1.21.1: the game has no way of sending a profile as an entity's data on this line; the mod registers one
    // (CyberEntities.PROFILE_DATA)
    private static final EntityDataAccessor<ResolvableProfile> PROFILE = SynchedEntityData.defineId(HoloFigureEntity.class,
            com.sablednah.cityworldcyberpunk.CyberEntities.PROFILE_DATA.get());
    /** Nobody's profile: neither a name nor an id. */
    private static final ResolvableProfile NOBODY = new ResolvableProfile(java.util.Optional.empty(), java.util.Optional.empty(),
            new com.mojang.authlib.properties.PropertyMap());

    public HoloFigureEntity(EntityType<? extends HoloFigureEntity> type, Level level) {
        super(type, level);
    }

    public static AttributeSupplier.Builder createAttributes() {
        return Mob.createMobAttributes();
    }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        super.defineSynchedData(builder);
        builder.define(PROFILE, NOBODY);
    }

    public ResolvableProfile profile() {
        return entityData.get(PROFILE);
    }

    @Override
    public void addAdditionalSaveData(CompoundTag output) {
        super.addAdditionalSaveData(output);
        ResolvableProfile.CODEC.encodeStart(NbtOps.INSTANCE, profile()).result().ifPresent(tag -> output.put("profile", tag));
    }

    @Override
    public void readAdditionalSaveData(CompoundTag input) {
        super.readAdditionalSaveData(input);
        if (input.contains("profile"))
            ResolvableProfile.CODEC.parse(NbtOps.INSTANCE, input.get("profile")).result()
                    .ifPresent(profile -> entityData.set(PROFILE, profile));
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
