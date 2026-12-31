package com.sablednah.cityworldcyberpunk.platform;

import net.fabricmc.fabric.api.tag.convention.v1.ConventionalBlockTags;
import net.minecraft.tags.TagKey;
import net.minecraft.world.level.block.Block;

/** The tags both loaders have, each by its own name on this line ({@code #forge:glass} is {@code #c:glass_blocks} here). */
public final class Tags {

    private Tags() {
    }

    public static final class Blocks {

        private Blocks() {
        }

        public static final TagKey<Block> GLASS = ConventionalBlockTags.GLASS_BLOCKS;
        public static final TagKey<Block> GLASS_PANES = ConventionalBlockTags.GLASS_PANES;
    }
}
