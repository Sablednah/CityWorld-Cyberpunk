package com.sablednah.cityworldcyberpunk.block;

import java.util.EnumMap;
import java.util.Map;

import com.sablednah.cityworldcyberpunk.ServerOptions;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.StringRepresentable;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.EnumProperty;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

/**
 * A butcher's, a fishmonger's or a delicatessen's counter: a chilled deck of trays behind glass on the customer's side
 * ({@code facing}), open on the keeper's. What lies on the trays is its {@code goods}. It joins the next into one long
 * counter (block/CupboardRunBlock); its glass stands up into the cell above, which wants to be free.
 */
public class ServeOverBlock extends CupboardRunBlock {

    /** What is on the trays. */
    public enum Goods implements StringRepresentable {
        MEAT("meat"), FISH("fish"), DAIRY("dairy");

        private final String name;

        Goods(String name) {
            this.name = name;
        }

        @Override
        public String getSerializedName() {
            return name;
        }
    }

    public static final EnumProperty<Goods> GOODS = EnumProperty.create("goods", Goods.class);
    /** The top of the deck, and of the glass before it, in sixteenths. */
    private static final double DECK = 12, GLASS = 22;

    private final Map<Direction, VoxelShape> shapes = new EnumMap<>(Direction.class);

    public ServeOverBlock(BlockBehaviour.Properties properties) {
        super(properties, 0, 0, 0, 16, DECK, 16, 3, 2);
        for (Direction facing : Direction.Plane.HORIZONTAL)
            shapes.put(facing, Shapes.or(Turned.box(facing, 0, 0, 0, 16, DECK, 16), Turned.box(facing, 0, DECK, 0, 16, GLASS, 6)));
        registerDefaultState(defaultBlockState().setValue(GOODS, Goods.MEAT));
    }


    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        super.createBlockStateDefinition(builder);
        builder.add(GOODS);
    }

    protected InteractionResult useWithoutItem(BlockState state, Level level, BlockPos pos, Player player, BlockHitResult hit) {
        // (a plain use opens it, so its goods are changed with a sneak, as a coffee machine's look is)
        if (player.isSecondaryUseActive() && player.getMainHandItem().isEmpty() && ServerOptions.styleByHand()) {
            if (!level.isClientSide()) {
                level.setBlock(pos, state.cycle(GOODS), Block.UPDATE_ALL);
                level.playSound(null, pos, SoundEvents.ITEM_FRAME_ROTATE_ITEM, SoundSource.BLOCKS, 0.6F, 1.0F);
            }
            return InteractionResult.sidedSuccess(level.isClientSide());
        }
        return super.useWithoutItem(state, level, pos, player, hit);
    }

    @Override
    public VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        return shapes.get(state.getValue(FACING));
    }

    // 1.20.1: one use() for a block, with or without an item (compat/ItemInteractionResult)
    @Override
    public net.minecraft.world.InteractionResult use(BlockState state, net.minecraft.world.level.Level level, net.minecraft.core.BlockPos pos,
            net.minecraft.world.entity.player.Player player, net.minecraft.world.InteractionHand hand,
            net.minecraft.world.phys.BlockHitResult hit) {
        return hand == net.minecraft.world.InteractionHand.MAIN_HAND ? useWithoutItem(state, level, pos, player, hit)
                : net.minecraft.world.InteractionResult.PASS;
    }
}
