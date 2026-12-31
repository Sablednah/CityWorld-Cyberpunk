package com.sablednah.cityworldcyberpunk;

import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.stream.Collectors;

import com.google.common.collect.ImmutableSet;
import com.sablednah.cityworldcyberpunk.block.KioskBlock;

import net.minecraft.core.Holder;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.resources.ResourceKey;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.entity.ai.village.poi.PoiType;
import net.minecraft.world.entity.npc.VillagerProfession;
import net.minecraft.world.entity.npc.VillagerTrades.ItemListing;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.alchemy.PotionContents;
import net.minecraft.world.item.alchemy.Potions;
import net.minecraft.world.level.block.state.properties.DoubleBlockHalf;
import com.sablednah.cityworldcyberpunk.platform.BasicItemListing;
import com.sablednah.cityworldcyberpunk.platform.VillagerTradesEvent;
import com.sablednah.cityworldcyberpunk.platform.DeferredRegister;

/**
 * A kiosk is a villager's job (owner, 2026-12-01: "is there a way to make kiosks job blocks for villagers? so they
 * pick them up and hang around - and offer relevant trades?"). Each of a kiosk's four trades is a workstation of its
 * own (a point of interest: the booth's lower half in that trade) and a profession that takes it: a noodle vendor,
 * a tea seller, a newsagent, a parts dealer. A villager with no job who can walk up to a free kiosk takes it, keeps
 * to it through the working day and trades what the kiosk sells.
 */
public final class CyberVillagers {

    private CyberVillagers() {
    }

    public static final DeferredRegister<PoiType> POIS = DeferredRegister.create(Registries.POINT_OF_INTEREST_TYPE,
            CyberpunkMod.MODID);
    public static final DeferredRegister<VillagerProfession> PROFESSIONS = DeferredRegister
            .create(Registries.VILLAGER_PROFESSION, CyberpunkMod.MODID);

    /** Trade by trade: the profession's name, and the sound of it at work. */
    private static final Map<KioskBlock.Kind, String> NAMES = new LinkedHashMap<>();
    static {
        NAMES.put(KioskBlock.Kind.NOODLE, "noodle_vendor");
        NAMES.put(KioskBlock.Kind.TEA, "tea_seller");
        NAMES.put(KioskBlock.Kind.NEWS, "newsagent");
        NAMES.put(KioskBlock.Kind.PARTS, "parts_dealer");
        for (Map.Entry<KioskBlock.Kind, String> e : NAMES.entrySet()) {
            KioskBlock.Kind kind = e.getKey();
            String name = e.getValue();
            ResourceKey<PoiType> site = ResourceKey.create(Registries.POINT_OF_INTEREST_TYPE,
                    ResourceLocation.fromNamespaceAndPath(CyberpunkMod.MODID, "kiosk_" + kind.getSerializedName()));
            POIS.register("kiosk_" + kind.getSerializedName(),
                    () -> new PoiType(StreetKitBlocks.KIOSK.get().getStateDefinition().getPossibleStates().stream()
                            .filter(s -> s.getValue(KioskBlock.KIND) == kind && s.getValue(KioskBlock.HALF) == DoubleBlockHalf.LOWER)
                            .collect(Collectors.toSet()), 1, 1));
            SoundEvent sound = switch (kind) {
            case NOODLE -> SoundEvents.VILLAGER_WORK_BUTCHER;
            case TEA -> SoundEvents.VILLAGER_WORK_CLERIC;
            case NEWS -> SoundEvents.VILLAGER_WORK_LIBRARIAN;
            default -> SoundEvents.VILLAGER_WORK_TOOLSMITH;
            };
            // 1.21.1: a profession is named by a word on this line, and the game makes the villager's title from
            // the villager's own key and the profession's id: entity.minecraft.villager.cityworld_cyberpunk.<name>
            // (scripts/creatures.py writes the titles under that key on this branch)
            PROFESSIONS.register(name, () -> new VillagerProfession(name,
                    holder -> holder.is(site), holder -> holder.is(site), ImmutableSet.of(), ImmutableSet.of(),
                    sound));
        }
    }

    private static ItemStack of(String id, int count) {
        ResourceLocation key = id.contains(":") ? ResourceLocation.parse(id) : ResourceLocation.fromNamespaceAndPath(CyberpunkMod.MODID, id);
        Item item = BuiltInRegistries.ITEM.getOptional(key).orElse(Items.AIR);
        return new ItemStack(item, count);
    }

    private static void sell(List<ItemListing> to, int emeralds, ItemStack what, int most, int xp) {
        if (!what.isEmpty())
            to.add(new BasicItemListing(emeralds, what, most, xp));
    }

    private static void buy(List<ItemListing> to, ItemStack what, int emeralds, int most, int xp) {
        if (!what.isEmpty())
            to.add(new BasicItemListing(what, new ItemStack(Items.EMERALD, emeralds), most, xp, 0.05F));
    }

    /** What each sells, level by level (a villager offers two from a level's list as it reaches it). */
    public static void onTrades(VillagerTradesEvent event) {
        ResourceLocation trade = BuiltInRegistries.VILLAGER_PROFESSION.getKey(event.getType());
        if (!trade.getNamespace().equals(CyberpunkMod.MODID))
            return;
        var t = event.getTrades();
        List<ItemListing> one = t.get(1), two = t.get(2), three = t.get(3), four = t.get(4), five = t.get(5);
        switch (trade.getPath()) {
        case "noodle_vendor" -> {
            sell(one, 1, new ItemStack(Items.MUSHROOM_STEW), 12, 2);
            buy(one, new ItemStack(Items.WHEAT, 20), 1, 16, 2);
            sell(one, 1, new ItemStack(Items.BREAD, 4), 16, 1);
            sell(two, 1, new ItemStack(Items.BEETROOT_SOUP), 12, 5);
            buy(two, new ItemStack(Items.CARROT, 22), 1, 16, 10);
            sell(two, 1, new ItemStack(Items.DRIED_KELP, 8), 12, 5);
            sell(three, 2, new ItemStack(Items.RABBIT_STEW), 12, 10);
            buy(three, new ItemStack(Items.EGG, 16), 1, 12, 20);
            sell(four, 1, new ItemStack(Items.COOKED_CHICKEN, 6), 16, 15);
            buy(four, new ItemStack(Items.BROWN_MUSHROOM, 10), 1, 12, 30);
            sell(five, 3, new ItemStack(Items.GOLDEN_CARROT, 3), 12, 30);
            sell(five, 4, new ItemStack(Items.CAKE), 6, 30);
        }
        case "tea_seller" -> {
            sell(one, 1, new ItemStack(Items.HONEY_BOTTLE), 12, 2);
            buy(one, new ItemStack(Items.SUGAR, 16), 1, 16, 2);
            sell(one, 1, new ItemStack(Items.SWEET_BERRIES, 8), 16, 1);
            sell(two, 2, PotionContents.createItemStack(Items.POTION, Potions.SWIFTNESS), 8, 5);
            buy(two, new ItemStack(Items.GLASS_BOTTLE, 9), 1, 16, 10);
            sell(three, 2, new ItemStack(Items.MILK_BUCKET), 8, 10);
            sell(three, 1, new ItemStack(Items.GLOW_BERRIES, 6), 12, 10);
            sell(four, 3, PotionContents.createItemStack(Items.POTION, Potions.NIGHT_VISION), 8, 15);
            buy(four, new ItemStack(Items.HONEYCOMB, 6), 1, 12, 30);
            sell(five, 5, PotionContents.createItemStack(Items.POTION, Potions.REGENERATION), 6, 30);
            sell(five, 4, new ItemStack(Items.HONEY_BLOCK), 8, 30);
        }
        case "newsagent" -> {
            buy(one, new ItemStack(Items.PAPER, 24), 1, 16, 2);
            sell(one, 1, new ItemStack(Items.PAPER, 6), 16, 1);
            sell(one, 2, new ItemStack(Items.BOOK), 12, 2);
            sell(two, 3, new ItemStack(Items.WRITABLE_BOOK), 8, 5);
            buy(two, new ItemStack(Items.INK_SAC, 5), 1, 12, 10);
            sell(two, 2, new ItemStack(Items.PAINTING, 2), 12, 5);
            sell(three, 3, new ItemStack(Items.MAP), 12, 10);
            sell(three, 2, new ItemStack(Items.LANTERN), 12, 10);
            sell(four, 4, new ItemStack(Items.CLOCK), 8, 15);
            sell(four, 4, new ItemStack(Items.COMPASS), 8, 15);
            sell(five, 12, new ItemStack(Items.NAME_TAG), 6, 30);
            sell(five, 3, of("neon_hanging_sign", 2), 8, 30);
        }
        default -> { // the parts dealer
            buy(one, new ItemStack(Items.COPPER_INGOT, 6), 1, 16, 2);
            sell(one, 1, new ItemStack(Items.REDSTONE, 4), 16, 1);
            buy(one, new ItemStack(Items.IRON_NUGGET, 18), 1, 16, 2);
            sell(two, 2, new ItemStack(Items.REPEATER, 2), 12, 5);
            sell(two, 2, of("cable_spool", 1), 12, 5);
            sell(three, 3, new ItemStack(Items.COMPARATOR), 12, 10);
            sell(three, 4, of("crt_terminal", 1), 8, 10);
            sell(three, 2, of("cyan_neon_sign", 2), 12, 10);
            sell(four, 6, of("searchlight", 1), 6, 15);
            sell(four, 5, of("laptop", 1), 6, 15);
            buy(four, new ItemStack(Items.QUARTZ, 12), 1, 12, 30);
            sell(five, 8, of("holographic_plate", 1), 6, 30);
            sell(five, 3, of("billboard", 2), 8, 30);
        }
        }
    }
}
