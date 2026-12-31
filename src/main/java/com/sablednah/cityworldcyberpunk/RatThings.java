package com.sablednah.cityworldcyberpunk;

import com.sablednah.cityworldcyberpunk.block.RatCageBlock;
import com.sablednah.cityworldcyberpunk.entity.RatEntity;

import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.Item;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.material.MapColor;
import net.minecraft.world.phys.AABB;
import com.sablednah.cityworldcyberpunk.platform.PlayerInteractEvent;
import com.sablednah.cityworldcyberpunk.platform.DeferredBlock;
import com.sablednah.cityworldcyberpunk.platform.DeferredItem;

/**
 * Things for a pet rat (owner, 2026-11-29; their models and data are scripts/creatures.py's): the cage block, and
 * the bed and the tube that go into a cell of it.
 */
public final class RatThings {

    private RatThings() {
    }

    public static final DeferredBlock<RatCageBlock> CAGE = CyberBlocks.BLOCKS.registerBlock("rat_cage", RatCageBlock::new,
            p -> p.mapColor(MapColor.METAL).strength(1.0F, 3.0F).sound(SoundType.LANTERN).noOcclusion()
                    .isViewBlocking((s, l, pos, box) -> false).isSuffocating((s, l, pos) -> false));
    public static final DeferredItem<BlockItem> CAGE_ITEM = CyberBlocks.ITEMS.registerSimpleBlockItem("rat_cage", CAGE);
    public static final DeferredItem<Item> BED = CyberBlocks.ITEMS.registerSimpleItem("rat_bed");
    public static final DeferredItem<Item> TUBE = CyberBlocks.ITEMS.registerSimpleItem("rat_tube");

    public static void init() {
        com.sablednah.cityworldcyberpunk.platform.NeoForge.EVENT_BUS.addListener(PlayerInteractEvent.LeftClickBlock.class, RatThings::onPunch);
    }

    /**
     * Sneak and punch a cage: your rat goes in at that cell. The one on your shoulder first; else the nearest of
     * yours within eight blocks that is neither caged nor sitting. The punch itself is called off, so a cage is not
     * broken (or, in creative, removed) by putting a rat in it.
     */
    private static void onPunch(PlayerInteractEvent.LeftClickBlock event) {
        Player player = event.getEntity();
        if (!player.isShiftKeyDown() || !(event.getLevel().getBlockState(event.getPos()).getBlock() instanceof RatCageBlock))
            return;
        event.setCanceled(true);
        if (event.getLevel().isClientSide() || event.getAction() != PlayerInteractEvent.LeftClickBlock.Action.START)
            return;
        RatEntity mine = RatEntity.perchedOn(player);
        if (mine == null)
            for (RatEntity rat : event.getLevel().getEntitiesOfClass(RatEntity.class, new AABB(player.blockPosition()).inflate(8),
                    r -> r.isOwnedBy(player) && !r.isCaged() && !r.isOrderedToSit()))
                if (mine == null || rat.distanceToSqr(player) < mine.distanceToSqr(player))
                    mine = rat;
        if (mine != null)
            mine.setCage(event.getPos().immutable());
    }
}
