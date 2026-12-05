package com.sablednah.cityworldcyberpunk.block;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.UUID;
import java.util.stream.Stream;

import com.sablednah.cityworldcyberpunk.HoloBlocks;
import com.sablednah.cityworldcyberpunk.ServerOptions;

import net.minecraft.core.BlockPos;
import net.minecraft.core.HolderLookup;
import net.minecraft.core.UUIDUtil;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.storage.LevelResource;

/**
 * Stands the figure on a statue plinth, once: a mannequin with the profile of one of the world's players (everyone
 * with a player file in the save, and whoever is on now), picked by the plinth's position so the same plinth is
 * the same person. The client finds the skin from the profile's id, as it does for a player's head; nothing is
 * fetched here. Remembers the figure it stood, so it is taken down with the plinth and never stood twice.
 *
 * <p><b>1.21.1:</b> this Minecraft has no mannequin (it came later). A plinth whose statue would be a hologram
 * stands the mod's figure of light as on the other lines; one whose statue would be solid stands NOTHING here
 * (see {@link #serverTick}). What a solid statue should be on this line is the owner's to decide.</p>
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
        // everyone who has played here, and the names the world's options list (so a new world's statues are not
        // all of its one player: "they are all me", owner 2026-11-27)
        List<UUID> known = players(server.getServer());
        List<String> named = ServerOptions.statuePlayers();
        if (known.isEmpty() && named.isEmpty())
            return;
        long h = pos.asLong() * 0x9E3779B97F4A7C15L;
        int pick = (int) Math.floorMod(h ^ (h >>> 29), (long) (known.size() + named.size()));
        UUID who = pick < known.size() ? known.get(pick) : null;
        String name = who == null ? named.get(pick - known.size()) : null;
        ServerPlayer online = who == null ? null : server.getServer().getPlayerList().getPlayer(who);

        // some statues are holograms: the mod's own figure of light in place of the mannequin, by the plinth's position
        boolean hologram = Math.floorMod(h >>> 20, 1000) < ServerOptions.holographicStatues() * 1000;
        // 1.21.1: no mannequin in this Minecraft, and nothing invented in its place: a solid statue's plinth stands
        // empty (it is asked again every five seconds, and answers the same)
        if (!hologram)
            return;
        CompoundTag tag = new CompoundTag();
        tag.putString("id", "cityworld_cyberpunk:holo_figure");
        tag.putBoolean("NoAI", true);
        CompoundTag profile = new CompoundTag();
        // the id and nothing else: a profile with an id AND a name counts as complete, is never looked up, and
        // wears a default skin (every statue of the owner while he was in the game, 2026-11-27)
        // (...or the name and nothing else, for someone the options name)
        if (who != null)
            profile.putIntArray("id", UUIDUtil.uuidToIntArray(who));
        else
            profile.putString("name", name);
        tag.put("profile", profile);
        tag.putBoolean("immovable", true);
        tag.putBoolean("hide_description", true);
        tag.putBoolean("NoGravity", true);
        tag.putBoolean("Invulnerable", true);
        tag.putBoolean("PersistenceRequired", true);
        tag.putBoolean("Silent", true);
        ListTag marks = new ListTag();
        marks.add(net.minecraft.nbt.StringTag.valueOf(com.sablednah.cityworldcyberpunk.CyberEntities.STATUE_TAG));
        tag.put("Tags", marks);
        CompoundTag scale = new CompoundTag();
        scale.putString("id", "minecraft:generic.scale"); // 1.21.1: the attribute's id on this line
        scale.putDouble("base", ServerOptions.statueSize());
        ListTag attributes = new ListTag();
        attributes.add(scale);
        tag.put("attributes", attributes);
        float yaw = 90F * Math.floorMod(h >>> 40, 4);
        Entity made = EntityType.loadEntityRecursive(tag, server, entity -> entity);
        if (made == null)
            return;
        made.moveTo(pos.getX() + 0.5, pos.getY() + 1.0, pos.getZ() + 0.5, yaw, 0);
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

    /** The plinth is going: its figure goes with it. (1.21.1: called from the block's onRemove.) */
    public void takeDown() {
        if (figure != null && level instanceof ServerLevel server) {
            Entity stood = server.getEntity(figure);
            if (stood != null)
                stood.discard();
        }
    }

    @Override
    protected void loadAdditional(CompoundTag input, HolderLookup.Provider registries) {
        super.loadAdditional(input, registries);
        figure = input.hasUUID("figure") ? input.getUUID("figure") : null;
    }

    @Override
    protected void saveAdditional(CompoundTag output, HolderLookup.Provider registries) {
        super.saveAdditional(output, registries);
        if (figure != null)
            output.putUUID("figure", figure); // (an int array, as the id's codec writes it on the other lines)
    }
}
