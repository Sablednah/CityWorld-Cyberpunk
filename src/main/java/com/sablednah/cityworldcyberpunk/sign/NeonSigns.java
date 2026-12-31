package com.sablednah.cityworldcyberpunk.sign;

import java.util.List;
import java.util.function.UnaryOperator;

import com.sablednah.cityworldcyberpunk.CyberBlocks;
import com.sablednah.cityworldcyberpunk.CyberpunkMod;

import net.minecraft.core.BlockPos;
import net.minecraft.core.component.DataComponentGetter;
import net.minecraft.core.component.DataComponentType;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.registries.Registries;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.item.DyeColor;
import net.minecraft.world.item.HangingSignItem;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.StandingAndWallBlockItem;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.block.entity.SignText;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.properties.BlockSetType;
import net.minecraft.world.level.block.state.properties.WoodType;
import net.minecraft.world.level.material.MapColor;
import com.sablednah.cityworldcyberpunk.platform.DeferredBlock;
import com.sablednah.cityworldcyberpunk.platform.DeferredHolder;
import com.sablednah.cityworldcyberpunk.platform.DeferredItem;
import com.sablednah.cityworldcyberpunk.platform.DeferredRegister;

/**
 * Neon signs: a dark board of metal and black glass whose text is lit neon from the start, in the neon font, in one
 * of the city's neon colours (by position: a street of them is never one colour). A sign and a hanging sign, each with
 * its wall form, made on vanilla's sign classes so they edit, dye, wax and glow-ink like any sign.
 *
 * <p>CityWorld writes its street names, plaques and shop boards through {@code #cityworld:fittings/sign} and
 * {@code #cityworld:fittings/hanging_sign} (7.4); the cyberpunk look fills both with these, and CityWorld's text
 * lands on the lit default text this block entity starts with.</p>
 */
public final class NeonSigns {

    private NeonSigns() {
    }

    /** The "wood" of the signs: its name picks the editor's pictures (gui/signs/neon, gui/hanging_signs/neon); 26.2+: the boards are block models. */
    public static final WoodType NEON = com.sablednah.cityworldcyberpunk.platform.WoodTypes.register(new WoodType(CyberpunkMod.MODID + ":neon", BlockSetType.IRON,
            SoundType.METAL, SoundType.CHAIN, SoundEvents.IRON_DOOR_CLOSE, SoundEvents.IRON_DOOR_OPEN));

    private static final UnaryOperator<BlockBehaviour.Properties> BOARD = p -> p.mapColor(MapColor.COLOR_BLACK)
            .forceSolidOn().noCollision().strength(1.0F).sound(SoundType.METAL).lightLevel(s -> 6);

    public static final DeferredBlock<NeonSignBlocks.Standing> SIGN = CyberBlocks.BLOCKS.registerBlock("neon_sign",
            p -> new NeonSignBlocks.Standing(NEON, p), BOARD);
    public static final DeferredBlock<NeonSignBlocks.Wall> WALL_SIGN = CyberBlocks.BLOCKS.registerBlock("neon_wall_sign",
            p -> new NeonSignBlocks.Wall(NEON, p), BOARD);
    public static final DeferredBlock<NeonSignBlocks.Ceiling> HANGING_SIGN = CyberBlocks.BLOCKS.registerBlock(
            "neon_hanging_sign", p -> new NeonSignBlocks.Ceiling(NEON, p), BOARD);
    public static final DeferredBlock<NeonSignBlocks.WallHanging> WALL_HANGING_SIGN = CyberBlocks.BLOCKS.registerBlock(
            "neon_wall_hanging_sign", p -> new NeonSignBlocks.WallHanging(NEON, p), BOARD);

    public static final DeferredItem<StandingAndWallBlockItem> SIGN_ITEM = CyberBlocks.ITEMS.registerItem("neon_sign",
            // 26.x (26.3): SignItem is gone; a sign is the standing-or-wall item that attaches downward, with sign text
            p -> new StandingAndWallBlockItem(SIGN.get(), WALL_SIGN.get(), net.minecraft.core.Direction.DOWN, p),
            (Item.Properties p) -> p.stacksTo(16).useBlockDescriptionPrefix().signText());
    public static final DeferredItem<HangingSignItem> HANGING_SIGN_ITEM = CyberBlocks.ITEMS.registerItem("neon_hanging_sign",
            p -> new HangingSignItem(HANGING_SIGN.get(), WALL_HANGING_SIGN.get(), p),
            (Item.Properties p) -> p.stacksTo(16).useBlockDescriptionPrefix().signText());

    public static final DeferredRegister<BlockEntityType<?>> TYPES = DeferredRegister.create(Registries.BLOCK_ENTITY_TYPE,
            CyberpunkMod.MODID);
    public static final DeferredHolder<BlockEntityType<?>, BlockEntityType<NeonSignBlockEntity>> SIGN_ENTITY = TYPES.register(
            "neon_sign", () -> com.sablednah.cityworldcyberpunk.platform.BlockEntityTypes.of(NeonSignBlockEntity::new, SIGN.get(), WALL_SIGN.get()));
    public static final DeferredHolder<BlockEntityType<?>, BlockEntityType<NeonHangingSignBlockEntity>> HANGING_SIGN_ENTITY =
            TYPES.register("neon_hanging_sign",
                    () -> com.sablednah.cityworldcyberpunk.platform.BlockEntityTypes.of(NeonHangingSignBlockEntity::new, HANGING_SIGN.get(), WALL_HANGING_SIGN.get()));

    /** The items, for the creative tab. */
    public static List<DeferredItem<? extends Item>> items() {
        return List.of(SIGN_ITEM, HANGING_SIGN_ITEM);
    }

    /** Loads the class (and so registers its entries) before the registers fire. */
    public static void init() {
    }

    private static final DyeColor[] TUBES = { DyeColor.PINK, DyeColor.CYAN, DyeColor.LIME, DyeColor.YELLOW,
            DyeColor.ORANGE, DyeColor.MAGENTA, DyeColor.LIGHT_BLUE, DyeColor.RED, DyeColor.WHITE, DyeColor.PURPLE };

    /** A new sign's text: lit, in a neon colour chosen by where the sign stands (both faces the same). */
    static SignText litText(BlockPos pos) {
        long h = pos.asLong() * 0x9E3779B97F4A7C15L;
        DyeColor colour = TUBES[(int) Math.floorMod(h ^ (h >>> 29), (long) TUBES.length)];
        return SignText.EMPTY.withGlowingText(true).withColor(colour);
    }

    /**
     * 26.x (26.3): a sign no longer asks its class for its first text (createDefaultSignText is gone): it starts
     * with the empty text, and takes its text from its item's components as it is placed. So a neon sign is handed
     * its components through this: where they hold no text for a face, that face's is the lit one.
     */
    static DataComponentGetter lit(DataComponentGetter from, BlockPos pos) {
        return new DataComponentGetter() {
            @Override
            @SuppressWarnings("unchecked")
            public <T> T get(DataComponentType<? extends T> type) {
                T value = from.get(type);
                if ((type == DataComponents.SIGN_TEXT_FRONT || type == DataComponents.SIGN_TEXT_BACK)
                        && (value == null || SignText.EMPTY.equals(value)))
                    return (T) litText(pos);
                return value;
            }
        };
    }
}
