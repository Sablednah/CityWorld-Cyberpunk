package com.sablednah.cityworldcyberpunk;

import java.util.LinkedHashMap;
import java.util.Map;
import java.util.stream.Collectors;

import com.google.common.collect.ImmutableSet;
import com.sablednah.cityworldcyberpunk.block.KioskBlock;

import it.unimi.dsi.fastutil.ints.Int2ObjectMap;
import it.unimi.dsi.fastutil.ints.Int2ObjectOpenHashMap;

import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.resources.ResourceKey;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.entity.ai.village.poi.PoiType;
import net.minecraft.world.entity.npc.villager.VillagerProfession;
import net.minecraft.world.item.trading.TradeSet;
import net.minecraft.world.level.block.state.properties.DoubleBlockHalf;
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
                    Identifier.fromNamespaceAndPath(CyberpunkMod.MODID, "kiosk_" + kind.getSerializedName()));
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
            PROFESSIONS.register(name, () -> new VillagerProfession(
                    Component.translatable("entity." + CyberpunkMod.MODID + ".villager." + name),
                    holder -> holder.is(site), holder -> holder.is(site), ImmutableSet.of(), ImmutableSet.of(),
                    sound, trades(name)));
        }
    }

    // 26.x: what each sells is data now (the game's villager_trade and trade_set registries; NeoForge's
    // VillagerTradesEvent is gone). The same table, level by level, is written by scripts/creatures.py to
    // data/cityworld_cyberpunk/villager_trade, tags/villager_trade and trade_set; a villager still offers two
    // from a level's list as it reaches it.
    private static Int2ObjectMap<ResourceKey<TradeSet>> trades(String name) {
        Int2ObjectMap<ResourceKey<TradeSet>> sets = new Int2ObjectOpenHashMap<>();
        for (int level = 1; level <= 5; level++)
            sets.put(level, ResourceKey.create(Registries.TRADE_SET,
                    Identifier.fromNamespaceAndPath(CyberpunkMod.MODID, name + "/level_" + level)));
        return sets;
    }
}
