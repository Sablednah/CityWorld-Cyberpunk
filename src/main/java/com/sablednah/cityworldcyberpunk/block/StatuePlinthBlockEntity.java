package com.sablednah.cityworldcyberpunk.block;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.Optional;
import java.util.UUID;
import java.util.stream.Stream;

import com.sablednah.cityworldcyberpunk.HoloBlocks;
import com.sablednah.cityworldcyberpunk.ServerOptions;

import net.minecraft.core.BlockPos;
import net.minecraft.core.UUIDUtil;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityProcessor;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.storage.LevelResource;
import net.minecraft.world.level.storage.ValueInput;
import net.minecraft.world.level.storage.ValueOutput;

/**
 * Stands the figure on a statue plinth, once: a mannequin with the profile of one of the world's players (everyone
 * with a player file in the save, and whoever is on now), picked by the plinth's position so the same plinth is
 * the same person. The client finds the skin from the profile's id, as it does for a player's head; nothing is
 * fetched here. Remembers the figure it stood, so it is taken down with the plinth and never stood twice.
 */
public class StatuePlinthBlockEntity extends BlockEntity {

    private UUID figure;
    private int wait;

    public StatuePlinthBlockEntity(BlockPos pos, BlockState state) {
        super(HoloBlocks.PLINTH_ENTITY.get(), pos, state);
    }

    public static void serverTick(Level level, BlockPos pos, BlockState state, StatuePlinthBlockEntity plinth) {
        if (plinth.figure != null || !(level instanceof ServerLevel server) || plinth.wait-- > 0)
            return;
        plinth.wait = 100; // not yet: look again in five seconds
        if (!ServerOptions.playerStatues() || !level.getBlockState(pos.above()).isAir())
            return;
        List<UUID> known = players(server.getServer());
        if (known.isEmpty())
            return;
        long h = pos.asLong() * 0x9E3779B97F4A7C15L;
        UUID who = known.get((int) Math.floorMod(h ^ (h >>> 29), (long) known.size()));
        ServerPlayer online = server.getServer().getPlayerList().getPlayer(who);

        // some statues are holograms: the mod's own figure of light in place of the mannequin, by the plinth's position
        boolean hologram = Math.floorMod(h >>> 20, 1000) < ServerOptions.holographicStatues() * 1000;
        CompoundTag tag = new CompoundTag();
        tag.putString("id", hologram ? "cityworld_cyberpunk:holo_figure" : "minecraft:mannequin");
        if (hologram)
            tag.putBoolean("NoAI", true);
        CompoundTag profile = new CompoundTag();
        // the id and nothing else: a profile with an id AND a name counts as complete, is never looked up, and
        // wears a default skin (every statue of the owner while he was in the game, 2026-11-27)
        profile.putIntArray("id", UUIDUtil.uuidToIntArray(who));
        tag.put("profile", profile);
        tag.putBoolean("immovable", true);
        tag.putBoolean("hide_description", true);
        tag.putBoolean("NoGravity", true);
        tag.putBoolean("Invulnerable", true);
        tag.putBoolean("PersistenceRequired", true);
        tag.putBoolean("Silent", true);
        CompoundTag scale = new CompoundTag();
        scale.putString("id", "minecraft:scale");
        scale.putDouble("base", ServerOptions.statueSize());
        ListTag attributes = new ListTag();
        attributes.add(scale);
        tag.put("attributes", attributes);
        float yaw = 90F * Math.floorMod(h >>> 40, 4);
        Entity made = EntityType.loadEntityRecursive(tag, server, EntitySpawnReason.TRIGGERED, EntityProcessor.NOP);
        if (made == null)
            return;
        made.snapTo(pos.getX() + 0.5, pos.getY() + 1.0, pos.getZ() + 0.5, yaw, 0);
        made.setYHeadRot(yaw);
        made.setYBodyRot(yaw);
        if (online != null) {
            made.setCustomName(online.getName());
            made.setCustomNameVisible(false);
        }
        if (server.tryAddFreshEntityWithPassengers(made)) {
            plinth.figure = made.getUUID();
            plinth.setChanged();
        }
    }

    /** Everyone who has played here: the save's player files, and whoever is on. */
    private static List<UUID> players(MinecraftServer server) {
        List<UUID> out = new ArrayList<>();
        Path dir = server.getWorldPath(LevelResource.PLAYER_DATA_DIR);
        if (Files.isDirectory(dir))
            try (Stream<Path> files = Files.list(dir)) {
                files.map(p -> p.getFileName().toString()).filter(n -> n.endsWith(".dat")).sorted().forEach(n -> {
                    try {
                        out.add(UUID.fromString(n.substring(0, n.length() - 4)));
                    } catch (IllegalArgumentException notAPlayer) {
                        // a file of something else's
                    }
                });
            } catch (IOException e) {
                // no list this time
            }
        for (ServerPlayer player : server.getPlayerList().getPlayers())
            if (!out.contains(player.getUUID()))
                out.add(player.getUUID());
        return out;
    }

    @Override
    public void preRemoveSideEffects(BlockPos pos, BlockState state) {
        super.preRemoveSideEffects(pos, state);
        if (figure != null && level instanceof ServerLevel server) {
            Entity stood = server.getEntity(figure);
            if (stood != null)
                stood.discard();
        }
    }

    @Override
    protected void loadAdditional(ValueInput input) {
        super.loadAdditional(input);
        figure = input.read("figure", UUIDUtil.CODEC).orElse(null);
    }

    @Override
    protected void saveAdditional(ValueOutput output) {
        super.saveAdditional(output);
        Optional.ofNullable(figure).ifPresent(id -> output.store("figure", UUIDUtil.CODEC, id));
    }
}
