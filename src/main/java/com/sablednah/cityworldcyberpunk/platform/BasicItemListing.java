package com.sablednah.cityworldcyberpunk.platform;

import java.util.Optional;

import org.jetbrains.annotations.Nullable;

import net.minecraft.core.component.DataComponentPredicate;
import net.minecraft.util.RandomSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.npc.VillagerTrades.ItemListing;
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
    public MerchantOffer getOffer(Entity trader, RandomSource random) {
        ItemCost cost = new ItemCost(price.getItemHolder(), price.getCount(), DataComponentPredicate.EMPTY, price);
        return new MerchantOffer(cost, Optional.empty(), forSale, maxTrades, xp, priceMult);
    }
}
