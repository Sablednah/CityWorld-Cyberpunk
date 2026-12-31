package com.sablednah.cityworldcyberpunk.platform;

import java.util.ArrayList;
import java.util.List;

import it.unimi.dsi.fastutil.ints.Int2ObjectMap;
import it.unimi.dsi.fastutil.ints.Int2ObjectOpenHashMap;
import net.fabricmc.fabric.api.object.builder.v1.trade.TradeOfferHelper;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.entity.npc.villager.VillagerProfession;
import net.minecraft.world.entity.npc.villager.VillagerTrades.ItemListing;

/** What one trade sells, a list to each of a villager's five levels: filled by whoever listens, then {@link #register}ed. */
public final class VillagerTradesEvent {

    private static final int LEVELS = 5;

    private final ResourceKey<VillagerProfession> type;
    private final Int2ObjectMap<List<ItemListing>> trades = new Int2ObjectOpenHashMap<>();

    public VillagerTradesEvent(ResourceKey<VillagerProfession> type) {
        this.type = type;
        for (int level = 1; level <= LEVELS; level++)
            trades.put(level, new ArrayList<>());
    }

    public ResourceKey<VillagerProfession> getType() {
        return type;
    }

    public Int2ObjectMap<List<ItemListing>> getTrades() {
        return trades;
    }

    public void register() {
        for (int level = 1; level <= LEVELS; level++) {
            List<ItemListing> offers = trades.get(level);
            TradeOfferHelper.registerVillagerOffers(type, level, to -> to.addAll(offers));
        }
    }
}
