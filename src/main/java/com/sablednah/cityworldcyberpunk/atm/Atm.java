package com.sablednah.cityworldcyberpunk.atm;

// From CityWorld: City Kit (same owner, GPL-3.0-only): only the package and the names of the mod differ, so a fix made
// there can be carried here by copying the file again.

import java.util.function.Consumer;

import com.sablednah.cityworldcyberpunk.CyberpunkMod;
import com.sablednah.cityworldcyberpunk.ServerOptions;
import com.sablednah.cityworldcyberpunk.block.AtmBlock;
import com.sablednah.cityworldcyberpunk.compat.StandardsBank;

import net.minecraft.core.BlockPos;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.phys.Vec3;
import com.sablednah.cityworldcyberpunk.platform.NetworkDirection;
import com.sablednah.cityworldcyberpunk.platform.NetworkRegistry;
import com.sablednah.cityworldcyberpunk.platform.PacketDistributor;
import com.sablednah.cityworldcyberpunk.platform.SimpleChannel;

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
    public static volatile Consumer<AtmPayloads.Open> screen = message -> {
    };

    /** 1.20.1: Forge's channel for the two messages. Both sides must have the mod, and the same version of what they say. */
    private static final String VERSION = "1";
    private static final SimpleChannel CHANNEL = NetworkRegistry.newSimpleChannel(new ResourceLocation(CyberpunkMod.MODID, "atm"),
            () -> VERSION, VERSION::equals, VERSION::equals);

    public static void register() {
        // (what the client does with the first is given by the client half, CyberpunkClient: a server has no screen)
        CHANNEL.messageBuilder(AtmPayloads.Open.class, 0, NetworkDirection.PLAY_TO_CLIENT)
                .encoder(AtmPayloads.Open::write).decoder(AtmPayloads.Open::read)
                .consumerMainThread((message, context) -> screen.accept(message)).add();
        CHANNEL.messageBuilder(AtmPayloads.Withdraw.class, 1, NetworkDirection.PLAY_TO_SERVER)
                .encoder(AtmPayloads.Withdraw::write).decoder(AtmPayloads.Withdraw::read)
                .consumerMainThread((message, context) -> onWithdraw(message, context.get().getSender())).add();
    }

    /** The client's button: asks the server for an emerald. */
    public static void askWithdraw(BlockPos pos) {
        CHANNEL.sendToServer(new AtmPayloads.Withdraw(pos));
    }

    /** Shows a player the machine at {@code pos}: their balance, and the emerald's price where it sells one. */
    public static void show(ServerPlayer player, BlockPos pos, byte result) {
        boolean bank = StandardsBank.available();
        CHANNEL.send(PacketDistributor.PLAYER.with(() -> player), new AtmPayloads.Open(pos, bank,
                bank ? StandardsBank.format(StandardsBank.balance(player.getUUID())) : "",
                bank && ServerOptions.atmWithdraw(), StandardsBank.format(ServerOptions.atmEmeraldPrice()), result));
    }

    private static void onWithdraw(AtmPayloads.Withdraw message, ServerPlayer player) {
        if (player == null)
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
