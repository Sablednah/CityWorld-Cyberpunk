package com.sablednah.cityworldcyberpunk.platform;

import net.minecraft.core.BlockPos;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;

/** What a player does to the world. */
public final class PlayerInteractEvent {

    private PlayerInteractEvent() {
    }

    /** A block is punched, on the player's own side and then on the server's. Called off, it is neither broken nor hit. */
    public static final class LeftClickBlock {

        /** (Fabric tells of the first blow only.) */
        public enum Action {
            START
        }

        private final Player player;
        private final BlockPos pos;
        private boolean canceled;

        public LeftClickBlock(Player player, BlockPos pos) {
            this.player = player;
            this.pos = pos;
        }

        public Player getEntity() {
            return player;
        }

        public Level getLevel() {
            return player.level();
        }

        public BlockPos getPos() {
            return pos;
        }

        public Action getAction() {
            return Action.START;
        }

        public void setCanceled(boolean canceled) {
            this.canceled = canceled;
        }

        public boolean isCanceled() {
            return canceled;
        }
    }
}
