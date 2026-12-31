package com.sablednah.cityworldcyberpunk.platform;

import java.util.Optional;

import org.jspecify.annotations.Nullable;

import net.minecraft.core.component.DataComponentExactPredicate;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.RandomSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.npc.villager.VillagerTrades.ItemListing;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.trading.ItemCost;
import net.minecraft.world.item.trading.MerchantOffer;

/** One thing for another, so many times (the game's own kinds of trade are its own). */
public record BasicItemListing(ItemStack price, ItemStack forSale, int maxTrades, int xp, float priceMult) implements ItemListing {

    /** For emeralds. */
    public BasicItemListing(int emeralds, ItemStack forSale, int maxTrades, int xp) {
        this(new ItemStack(Items.EMERALD, emeralds), forSale, maxTrades, xp, 1);
    }

    @Override
    public @Nullable MerchantOffer getOffer(ServerLevel level, Entity trader, RandomSource random) {
        ItemCost cost = new ItemCost(price.getItemHolder(), price.getCount(), DataComponentExactPredicate.EMPTY, price);
        return new MerchantOffer(cost, Optional.empty(), forSale, maxTrades, xp, priceMult);
    }
}
