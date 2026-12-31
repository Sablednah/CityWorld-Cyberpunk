package com.sablednah.cityworldcyberpunk.entity;

import com.sablednah.cityworldcyberpunk.CyberEntities;

import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.vehicle.minecart.AbstractMinecart;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.context.UseOnContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.BaseRailBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.RailShape;
import net.minecraft.world.level.gameevent.GameEvent;
import net.minecraft.world.phys.Vec3;

/**
 * A train or a carriage in the hand: used on a rail it stands one there, as a minecart's item does (and nowhere
 * else: it runs on rails). Its nose points the way the player is looking, along the rail; stood within reach of
 * the free end of a train on the same track, it is coupled to that train and faces as the train does.
 */
public class RailTrainItem extends Item {

    private final RailTrainEntity.Kind kind;

    public RailTrainItem(RailTrainEntity.Kind kind, Item.Properties properties) {
        super(properties);
        this.kind = kind;
    }

    @Override
    public InteractionResult useOn(UseOnContext context) {
        Level level = context.getLevel();
        BlockPos pos = context.getClickedPos();
        BlockState state = level.getBlockState(pos);
        if (!BaseRailBlock.isRail(state))
            return InteractionResult.FAIL;
        ItemStack stack = context.getItemInHand();
        Player player = context.getPlayer();
        // (where the game stands a minecart: on the rail's surface, half a block up on a slope)
        RailShape shape = ((BaseRailBlock) state.getBlock()).getRailDirection(state, level, pos, null);
        RailTrainEntity train = AbstractMinecart.createMinecart(level, pos.getX() + 0.5,
                pos.getY() + 0.0625 + (shape.isSlope() ? 0.5 : 0.0), pos.getZ() + 0.5, CyberEntities.TRAINS.get(kind).get(),
                EntitySpawnReason.DISPENSER, stack, player);
        if (train == null)
            return InteractionResult.FAIL;
        if (level instanceof ServerLevel server) {
            if (player != null) {
                Vec3 look = player.getLookAngle();
                train.face(look.x, look.z);
            }
            server.addFreshEntity(train);
            // (stood at the free end of a train on this track, it joins it: entity/RailTrainEntity, "coupling by hand")
            train.placedBy(server, player);
            server.gameEvent(GameEvent.ENTITY_PLACE, pos, GameEvent.Context.of(player, server.getBlockState(pos.below())));
        }
        stack.shrink(1);
        return InteractionResult.SUCCESS;
    }
}
