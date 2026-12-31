package com.sablednah.cityworldcyberpunk.atm;

// From CityWorld: City Kit (same owner, GPL-3.0-only): only the package and the names of the mod differ, so a fix made
// there can be carried here by copying the file again.

import java.util.function.BiConsumer;

import com.sablednah.cityworldcyberpunk.ServerOptions;
import com.sablednah.cityworldcyberpunk.block.AtmBlock;
import com.sablednah.cityworldcyberpunk.compat.StandardsBank;

import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.phys.Vec3;
import com.sablednah.cityworldcyberpunk.platform.PacketDistributor;
import com.sablednah.cityworldcyberpunk.platform.RegisterPayloadHandlersEvent;
import com.sablednah.cityworldcyberpunk.platform.IPayloadContext;

/**
 * The server's half of a cash machine (owner's brief, 2026-12-26: "an ATM that lets people read their Standards
 * balance if its installed. With a setting to let it also let you pay a configurable amount (100 default) for an
 * emerald so you can 'withdraw'"). Using the block sends the player their balance; the screen's button asks for an
 * emerald, and everything about that is decided here, on the server, from where the player really stands and what
 * the bank really holds.
 */
public final class Atm {

    private Atm() {
    }

    /** How far from a machine a player may stand and still be served, in blocks: an arm's reach and a little. */
    private static final double REACH = 6.0;
    /** The reason Standards is given for the money taken, for whoever asks where it went. */
    private static final String REASON = "cityworld_cyberpunk:atm:emerald";

    /** 1.21.1: a message's handler is given where the message is registered, on both sides: this is the client's, set by it. */
    public static volatile BiConsumer<AtmPayloads.Open, IPayloadContext> screen = (message, context) -> {
    };

    public static void register(RegisterPayloadHandlersEvent event) {
        var registrar = event.registrar("1");
        // (what the client does with the first is given by the client half, CyberpunkClient: a server has no screen)
        registrar.playToClient(AtmPayloads.Open.TYPE, AtmPayloads.Open.CODEC, (message, context) -> screen.accept(message, context));
        registrar.playToServer(AtmPayloads.Withdraw.TYPE, AtmPayloads.Withdraw.CODEC, Atm::onWithdraw);
    }

    /** Shows a player the machine at {@code pos}: their balance, and the emerald's price where it sells one. */
    public static void show(ServerPlayer player, BlockPos pos, byte result) {
        boolean bank = StandardsBank.available();
        PacketDistributor.sendToPlayer(player, new AtmPayloads.Open(pos, bank,
                bank ? StandardsBank.format(StandardsBank.balance(player.getUUID())) : "",
                bank && ServerOptions.atmWithdraw(), StandardsBank.format(ServerOptions.atmEmeraldPrice()), result));
    }

    private static void onWithdraw(AtmPayloads.Withdraw message, IPayloadContext context) {
        if (!(context.player() instanceof ServerPlayer player))
            return;
        BlockPos pos = message.pos();
        // a message can say anything: the machine must be there, loaded, and within reach of whoever asks
        if (player.distanceToSqr(Vec3.atCenterOf(pos)) > REACH * REACH || !player.level().isLoaded(pos)
                || !(player.level().getBlockState(pos).getBlock() instanceof AtmBlock))
            return;
        if (!ServerOptions.atmWithdraw() || !StandardsBank.available()) {
            show(player, pos, AtmPayloads.REFUSED);
            return;
        }
        double price = ServerOptions.atmEmeraldPrice();
        if (StandardsBank.balance(player.getUUID()) < price) {
            show(player, pos, AtmPayloads.TOO_POOR);
            return;
        }
        if (!StandardsBank.take(player.getUUID(), price, REASON)) {
            show(player, pos, AtmPayloads.REFUSED);
            return;
        }
        // paid: the emerald into their inventory, or at their feet when that is full
        ItemStack emerald = new ItemStack(Items.EMERALD);
        if (!player.getInventory().add(emerald))
            player.drop(emerald, false);
        show(player, pos, AtmPayloads.PAID);
    }
}
