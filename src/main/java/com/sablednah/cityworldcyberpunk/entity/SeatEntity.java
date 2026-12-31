package com.sablednah.cityworldcyberpunk.entity;

import com.sablednah.cityworldcyberpunk.CyberEntities;

import net.minecraft.core.BlockPos;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.AABB;

/**
 * What a player sits on when they sit on a chair, a sofa or a bench (owner, 2026-11-27: "Sitting on chairs and
 * sofas"): nothing to see, a point at the seat's height that is ridden, and gone as soon as nobody is on it or the
 * seat under it is (one saved with nobody on it goes at its first tick).
 */
public class SeatEntity extends Entity {

    public SeatEntity(EntityType<? extends SeatEntity> type, Level level) {
        super(type, level);
        noPhysics = true;
        setNoGravity(true);
        setInvisible(true);
    }

    /**
     * Sits a player on the seat at {@code pos}, {@code height} blocks up it. Sneaking is left alone (to place a
     * block against the seat), and so is a seat somebody is on.
     */
    public static InteractionResult sit(Level level, BlockPos pos, Player player, double height) {
        return sit(level, pos, player, height, null);
    }

    /**
     * As above, and the sitter is turned to look the way the seat faces (owner, 2026-11-28: "i approach chair,
     * click and im sat facing back lol"): walking up to a chair you face its back.
     */
    public static InteractionResult sit(Level level, BlockPos pos, Player player, double height,
            net.minecraft.core.Direction front) {
        if (player.isSecondaryUseActive() || player.isPassenger())
            return InteractionResult.PASS;
        if (level instanceof ServerLevel server) {
            if (!server.getEntitiesOfClass(SeatEntity.class, new AABB(pos)).isEmpty())
                return InteractionResult.CONSUME;
            SeatEntity seat = new SeatEntity(CyberEntities.SEAT.get(), level);
            seat.setPos(pos.getX() + 0.5, pos.getY() + height, pos.getZ() + 0.5);
            if (front != null)
                seat.setYRot(front.toYRot());
            if (server.addFreshEntity(seat) && player.startRiding(seat) && front != null
                    && player instanceof net.minecraft.server.level.ServerPlayer sitter)
                com.sablednah.cityworldcyberpunk.compat.Turn.face(sitter, front.toYRot()); // the yaw set, the pitch as it is
        }
        return InteractionResult.sidedSuccess(level.isClientSide());
    }

    @Override
    public void tick() {
        super.tick();
        if (!level().isClientSide() && (getPassengers().isEmpty() || level().getBlockState(blockPosition()).isAir()))
            discard();
    }

    /** 1.20.1: a player's own riding offset is -0.35, where the later lines lower a player 0.6: they sit as deep here. */
    @Override
    public double getPassengersRidingOffset() {
        return -0.25;
    }

    @Override
    protected void defineSynchedData() {
    }

    @Override
    protected void readAdditionalSaveData(CompoundTag input) {
    }

    @Override
    protected void addAdditionalSaveData(CompoundTag output) {
    }

    @Override
    public boolean hurt(DamageSource source, float amount) {
        return false;
    }
}
