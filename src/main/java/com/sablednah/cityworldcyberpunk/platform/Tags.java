package com.sablednah.cityworldcyberpunk.platform;

import net.fabricmc.fabric.api.tag.convention.v2.ConventionalBlockTags;
import net.minecraft.tags.TagKey;
import net.minecraft.world.level.block.Block;

/** The tags both loaders have, by one name each ({@code #c:glass_blocks} is the same tag on either). */
public final class Tags {

    private Tags() {
    }

    public static final class Blocks {

        private Blocks() {
        }

        public static final TagKey<Block> GLASS_BLOCKS = ConventionalBlockTags.GLASS_BLOCKS;
        public static final TagKey<Block> GLASS_PANES = ConventionalBlockTags.GLASS_PANES;
    }
}
