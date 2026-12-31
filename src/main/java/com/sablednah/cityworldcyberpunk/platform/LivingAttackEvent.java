package com.sablednah.cityworldcyberpunk.platform;

import net.minecraft.world.entity.LivingEntity;

/** A living thing is about to be hurt: called off, nothing comes of it. */
public final class LivingAttackEvent {

    private final LivingEntity entity;
    private boolean canceled;

    public LivingAttackEvent(LivingEntity entity) {
        this.entity = entity;
    }

    public LivingEntity getEntity() {
        return entity;
    }

    public void setCanceled(boolean canceled) {
        this.canceled = canceled;
    }

    public boolean isCanceled() {
        return canceled;
    }
}
