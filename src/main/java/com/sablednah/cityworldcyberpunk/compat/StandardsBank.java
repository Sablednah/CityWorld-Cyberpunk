package com.sablednah.cityworldcyberpunk.compat;

// From CityWorld: City Kit (same owner, GPL-3.0-only): only the package and the names of the mod differ, so a fix made
// there can be carried here by copying the file again.

import java.lang.reflect.Method;
import java.util.UUID;

import com.sablednah.cityworldcyberpunk.platform.ModList;

/**
 * The bank behind a cash machine: SableCraft Standards' economy, where that mod is installed. Standards' one door
 * to money is {@code com.sablednah.standards.api.economy.Economy} (its ECONOMY-API.md): static {@code isAvailable()},
 * {@code balance(UUID)}, {@code withdraw(UUID, double, String)} (which answers a {@code TransactionResult} whose
 * {@code success()} says whether the money was taken) and {@code format(double)}. They are called by name, so this
 * mod compiles against nothing but NeoForge and loads without Standards; where the mod or a method is not to be
 * found there is simply no bank, and a cash machine says so.
 *
 * <p>Server thread only, as Standards asks: balances live in the world's save data.</p>
 */
public final class StandardsBank {

    private StandardsBank() {
    }

    private static boolean looked;
    private static Method isAvailable, balance, withdraw, format, success;

    private static synchronized boolean api() {
        if (!looked) {
            looked = true;
            if (ModList.get().isLoaded("standards"))
                try {
                    Class<?> economy = Class.forName("com.sablednah.standards.api.economy.Economy");
                    isAvailable = economy.getMethod("isAvailable");
                    balance = economy.getMethod("balance", UUID.class);
                    withdraw = economy.getMethod("withdraw", UUID.class, double.class, String.class);
                    format = economy.getMethod("format", double.class);
                    success = Class.forName("com.sablednah.standards.api.economy.TransactionResult").getMethod("success");
                } catch (ReflectiveOperationException | LinkageError e) {
                    isAvailable = null; // a Standards whose economy is not shaped as this expects: no bank
                }
        }
        return isAvailable != null;
    }

    /** Whether there is money on this server at all: Standards installed, and an economy switched on in it. */
    public static boolean available() {
        if (!api())
            return false;
        try {
            return Boolean.TRUE.equals(isAvailable.invoke(null));
        } catch (ReflectiveOperationException | RuntimeException e) {
            return false;
        }
    }

    /** A player's balance; zero where there is no bank. */
    public static double balance(UUID player) {
        if (!api())
            return 0;
        try {
            return ((Number) balance.invoke(null, player)).doubleValue();
        } catch (ReflectiveOperationException | RuntimeException e) {
            return 0;
        }
    }

    /**
     * Takes money from a player, for a reason Standards may log. True only when the bank says it was taken: a player
     * who cannot afford it, and a bank that refuses or is not there, are all false and nothing has changed.
     */
    public static boolean take(UUID player, double amount, String reason) {
        if (!api())
            return false;
        try {
            return Boolean.TRUE.equals(success.invoke(withdraw.invoke(null, player, amount, reason)));
        } catch (ReflectiveOperationException | RuntimeException e) {
            return false;
        }
    }

    /** An amount as the bank prints it (its currency's sign and decimals); a bare number where there is no bank. */
    public static String format(double amount) {
        if (api())
            try {
                return String.valueOf(format.invoke(null, amount));
            } catch (ReflectiveOperationException | RuntimeException e) {
                // the bare number below
            }
        return amount == Math.rint(amount) ? String.valueOf((long) amount) : String.valueOf(amount);
    }
}
