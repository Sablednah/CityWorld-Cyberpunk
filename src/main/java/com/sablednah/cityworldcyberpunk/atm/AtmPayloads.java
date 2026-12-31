package com.sablednah.cityworldcyberpunk.atm;

// From CityWorld: City Kit (same owner, GPL-3.0-only): only the package and the names of the mod differ, so a fix made
// there can be carried here by copying the file again.

import net.minecraft.core.BlockPos;
import net.minecraft.network.FriendlyByteBuf;

/** What a cash machine and a player's game say to each other: two messages, one each way. */
public final class AtmPayloads {

    private AtmPayloads() {
    }

    /** What happened to the last withdrawal, for the line under the balance. */
    public static final byte NOTHING = 0, PAID = 1, TOO_POOR = 2, REFUSED = 3;

    /**
     * Server to client: show this machine's screen. The money is sent as the bank prints it (its currency's sign
     * and decimals are the bank's business), so the client needs no bank of its own and no number to format.
     *
     * @param bank     whether there is a bank here at all
     * @param balance  the player's balance, printed
     * @param withdraw whether this machine sells an emerald
     * @param price    what an emerald costs, printed
     * @param result   one of {@link #NOTHING}, {@link #PAID}, {@link #TOO_POOR}, {@link #REFUSED}
     */
    public record Open(BlockPos pos, boolean bank, String balance, boolean withdraw, String price, byte result) {

        void write(FriendlyByteBuf to) {
            to.writeBlockPos(pos);
            to.writeBoolean(bank);
            to.writeUtf(balance);
            to.writeBoolean(withdraw);
            to.writeUtf(price);
            to.writeByte(result);
        }

        static Open read(FriendlyByteBuf from) { // (in the order written)
            return new Open(from.readBlockPos(), from.readBoolean(), from.readUtf(), from.readBoolean(), from.readUtf(),
                    from.readByte());
        }
    }

    /** Client to server: the player pressed the machine's withdraw button. The server decides everything else. */
    public record Withdraw(BlockPos pos) {

        void write(FriendlyByteBuf to) {
            to.writeBlockPos(pos);
        }

        static Withdraw read(FriendlyByteBuf from) {
            return new Withdraw(from.readBlockPos());
        }
    }
}
