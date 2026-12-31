package com.sablednah.cityworldcyberpunk.atm;

// From CityWorld: City Kit (same owner, GPL-3.0-only): only the package and the names of the mod differ, so a fix made
// there can be carried here by copying the file again.

import com.sablednah.cityworldcyberpunk.CyberpunkMod;

import io.netty.buffer.ByteBuf;
import net.minecraft.core.BlockPos;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.resources.ResourceLocation;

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
    public record Open(BlockPos pos, boolean bank, String balance, boolean withdraw, String price, byte result)
            implements CustomPacketPayload {

        public static final Type<Open> TYPE = new Type<>(ResourceLocation.fromNamespaceAndPath(CyberpunkMod.MODID, "atm_open"));
        public static final StreamCodec<ByteBuf, Open> CODEC = StreamCodec.composite(BlockPos.STREAM_CODEC, Open::pos,
                ByteBufCodecs.BOOL, Open::bank, ByteBufCodecs.STRING_UTF8, Open::balance, ByteBufCodecs.BOOL,
                Open::withdraw, ByteBufCodecs.STRING_UTF8, Open::price, ByteBufCodecs.BYTE, Open::result, Open::new);

        @Override
        public Type<Open> type() {
            return TYPE;
        }
    }

    /** Client to server: the player pressed the machine's withdraw button. The server decides everything else. */
    public record Withdraw(BlockPos pos) implements CustomPacketPayload {

        public static final Type<Withdraw> TYPE = new Type<>(ResourceLocation.fromNamespaceAndPath(CyberpunkMod.MODID, "atm_withdraw"));
        public static final StreamCodec<ByteBuf, Withdraw> CODEC = StreamCodec.composite(BlockPos.STREAM_CODEC,
                Withdraw::pos, Withdraw::new);

        @Override
        public Type<Withdraw> type() {
            return TYPE;
        }
    }
}
