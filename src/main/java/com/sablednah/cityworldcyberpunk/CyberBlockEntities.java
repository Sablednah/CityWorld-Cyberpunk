package com.sablednah.cityworldcyberpunk;

import java.util.function.Supplier;

import com.sablednah.cityworldcyberpunk.block.CableBlockEntity;

import net.minecraft.core.registries.Registries;
import net.minecraft.world.level.block.entity.BlockEntityType;
import com.sablednah.cityworldcyberpunk.compat.DeferredRegister;

/** The mod's block entities. */
public final class CyberBlockEntities {

    private CyberBlockEntities() {
    }

    public static final DeferredRegister<BlockEntityType<?>> TYPES = DeferredRegister.create(Registries.BLOCK_ENTITY_TYPE,
            CyberpunkMod.MODID);

    public static final Supplier<BlockEntityType<CableBlockEntity>> CABLE = TYPES.register("cable",
            () -> BlockEntityType.Builder.of(CableBlockEntity::new, CyberBlocks.CABLE_BRACKET.get(),
                    StreetKitBlocks.FESTOON.get(), StreetKitBlocks.BANNER.get()).build(null));

    /** A garbage can's or a dumpster's contents (one type: the block says how big). */
    public static final Supplier<BlockEntityType<com.sablednah.cityworldcyberpunk.block.BinBlockEntity>> BIN =
            TYPES.register("bin", () -> BlockEntityType.Builder.of(com.sablednah.cityworldcyberpunk.block.BinBlockEntity::new,
                    java.util.stream.Stream.concat(java.util.stream.Stream.of(CyberBlocks.GARBAGE_CAN.get(), CyberBlocks.DUMPSTER.get()),
                            // 1.20.1: cabinets and lockers too (the later lines add them by BlockEntityTypeAddBlocksEvent)
                            CyberBlocks.STORAGE.stream().map(block -> (net.minecraft.world.level.block.Block) block.get()))
                            .toArray(net.minecraft.world.level.block.Block[]::new)).build(null));

    /** A billboard panel: its place in its screen, and the screen's stepped-on picture. */
    public static final Supplier<BlockEntityType<com.sablednah.cityworldcyberpunk.block.BillboardBlockEntity>> BILLBOARD =
            TYPES.register("billboard", () -> BlockEntityType.Builder.of(
                    com.sablednah.cityworldcyberpunk.block.BillboardBlockEntity::new, StreetKitBlocks.BILLBOARD.get()).build(null));
}
