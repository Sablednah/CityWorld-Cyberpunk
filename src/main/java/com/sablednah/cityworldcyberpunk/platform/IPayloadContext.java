package com.sablednah.cityworldcyberpunk.platform;

import net.minecraft.world.entity.player.Player;

/** Who a message is about: the player who sent it, or the one whose game it came to. */
public interface IPayloadContext {

    Player player();
}
