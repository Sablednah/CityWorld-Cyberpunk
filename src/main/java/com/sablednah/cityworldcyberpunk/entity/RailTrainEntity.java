package com.sablednah.cityworldcyberpunk.entity;

import java.util.Objects;
import java.util.UUID;

import org.jetbrains.annotations.Nullable;

import com.mojang.datafixers.util.Pair;
import com.sablednah.cityworldcyberpunk.CyberEntities;
import com.sablednah.cityworldcyberpunk.CyberpunkMod;
import com.sablednah.cityworldcyberpunk.ServerOptions;

import net.minecraft.nbt.CompoundTag;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.Vec3i;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.tags.TagKey;
import net.minecraft.util.Mth;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Pose;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.vehicle.DismountHelper;
import net.minecraft.world.entity.vehicle.AbstractMinecart;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.BaseRailBlock;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.RailShape;
import net.minecraft.world.phys.Vec3;

/**
 * A train on rails (owner, 2026-12-26: "maglift trains to run overground ... and cyberpunk metro trains for the
 * subway"): the maglev and the metro, each a driving car with a nose and a carriage. It is a minecart underneath,
 * so it runs on any rail a minecart does and the game does the following of the track (corners, slopes, the snap
 * to the line). This file and CityWorld: City Kit's entity/TrainEntity are ONE mechanism kept in two mods: what
 * differs here is the four vehicles, their sizes and seats (RailTrainSizes, generated with the model by
 * scripts/trains.py) and the names. A change to how a train runs belongs in both. What is its own:
 *
 * <ul>
 * <li><b>A motor.</b> Its speed along the track is a number of its own, handed to the minecart code each tick as
 * the velocity that code will move it by. So a slope does not slow it, a booster does not launch it, and nothing
 * pushes it along: left alone it brakes to a stand and stays where it is (CityWorld parks them).</li>
 * <li><b>A driver.</b> The first player in a driving car has the throttle: forward and back, read on the server
 * from the keys the client reports (the same the game reads to nudge a minecart).</li>
 * <li><b>A front.</b> A minecart has none and turns about as it likes; a train keeps a heading, a direction along
 * the track that follows the rail round and never flips when it stops or backs up.</li>
 * <li><b>Couplings.</b> One that carries the tag {@code cityworld.couple:<uuid>} follows the vehicle of that id,
 * keeping the coupling's length from it (CityWorld tags each carriage with the one ahead). A player couples by
 * hand (the part of this file headed "coupling by hand"): a vehicle stood on the rail near the free end of a
 * train joins it, and sneak-and-use couples a loose vehicle or lets a coupled one go.</li>
 * <li><b>An automatic mode</b> (owner, 2026-12-28: "can cyperpunk hace the auto trains for both lines"; the part of
 * this file headed "automatic mode", as the City Kit's). Switched on at a
 * driving car (the driver's jump key), the train runs by itself at a cruising speed, stops
 * where the track says there is a station, waits, and goes on; at the end of the line it waits and goes back.
 * It reads only blocks that are loaded and never loads a chunk: it stops at the edge of what the server is
 * running and waits there. A train a world generator parked (CityWorld's) starts in this mode, if the server's
 * options say so.</li>
 * </ul>
 *
 * <p>All of it is worked out for the game's standing minecart rules, the only ones this Minecraft line has.</p>
 */
public class RailTrainEntity extends AbstractMinecart {

    /** The four vehicles: which line's look it has, whether it is the driving car, and where its riders sit. */
    public enum Kind {
        MAGLEV_TRAIN("maglev_train", "maglev", true),
        MAGLEV_CAR("maglev_car", "maglev", false),
        METRO_TRAIN("metro_train", "metro", true),
        METRO_CAR("metro_car", "metro", false);

        /** Its entity's id, and its item's. */
        public final String id;
        /** "maglev" or "metro": the skin (textures/entity/train/) and the shape of the model. */
        public final String family;
        /** A driving car: it has the nose, and its first rider the throttle. */
        public final boolean driven;
        /**
         * A seat to each rider, the driver's first: how far ahead of the vehicle's middle and how far to one side
         * of it, in blocks (RailTrainSizes: they are the benches of the model).
         */
        private final double[][] seats;
        /** Its doors, the same on both sides: how far ahead of the vehicle's middle each is. */
        private final double[] doors;
        /** Half the width it is drawn. */
        private final double halfWide;
        /** How far past the box the game collides a click still finds it: to the saloon's side. */
        private final float pickRadius;

        Kind(String id, String family, boolean driven) {
            this.id = id;
            this.family = family;
            this.driven = driven;
            this.seats = RailTrainSizes.seats(id);
            this.doors = RailTrainSizes.doors(id);
            this.halfWide = RailTrainSizes.halfWide(id);
            this.pickRadius = RailTrainSizes.pickRadius(id);
        }
    }

    /** The scoreboard tag that couples one to the vehicle ahead: this and that vehicle's id. */
    public static final String COUPLE = "cityworld.couple:";

    /** Which way its nose points, as an entity's yaw (0 is south, 90 west): told to clients, who draw and seat by it. */
    private static final EntityDataAccessor<Float> HEADING = SynchedEntityData.defineId(RailTrainEntity.class,
            EntityDataSerializers.FLOAT);

    /** Which side's doors are open: bit 1 the right's (facing the way its nose points), bit 2 the left's. */
    private static final EntityDataAccessor<Byte> DOORS = SynchedEntityData.defineId(RailTrainEntity.class, EntityDataSerializers.BYTE);
    private static final int RIGHT = 1, LEFT = 2;
    /** The ticks a door takes to slide, how long a train has stood before they open, and how long before it sets off they shut. */
    private static final int DOOR_SLIDE = 12, DOOR_SETTLE = 8, DOOR_WARNING = 30;
    /** How often a train that stands looks at the platform again (somebody may be building it). */
    private static final int DOOR_LOOK = 40;

    /** How high over the rail a rider's seat is (the bench's top, in the model). */
    private static final double SEAT_HEIGHT = RailTrainSizes.SEAT_HEIGHT;
    /** Of a step along a sloping rail, the share that is ground covered: the rail climbs one in one. */
    private static final double SLOPE = Math.sqrt(0.5);
    // Two numbers of the game's own (AbstractMinecart.moveAlongTrack), undone where the motor hands over its
    // speed: a minecart with anyone in it moves by three quarters of its velocity, and one on a slope is first
    // pulled downhill by this much.
    private static final double RIDDEN_SHARE = 0.75, SLOPE_PULL = 0.0078125;
    /** What a tick of rolling leaves a ridden minecart of its speed (AbstractMinecart.applyNaturalSlowdown). */
    private static final double RIDDEN_SLOWDOWN = 0.997;
    // The coupling's give. A follower takes the speed of the one ahead plus this share of what the gap is out by,
    // and no more than so much: a share of a fifth settles without overshoot even when the one ahead is read a
    // tick late (which it is, whenever the follower's turn comes first). A gap out by less than the slack is left.
    private static final double GAIN = 0.2, CATCH_UP = 0.1, SLACK = 0.01;
    /** A coupling parts when the one ahead is further off than this, in blocks. */
    private static final double REACH = 12.0;
    /** How many ticks one waits for a vehicle ahead that is not there, before looking whether it ever will be. */
    private static final int PATIENCE = 100;
    /** A train rolling slower than this with no throttle has stopped (or it would creep for minutes). */
    private static final double STANDSTILL = 0.005;
    /** Another train this far to the side is on another track. */
    private static final double BESIDE = 1.5;
    /** Two vehicles are one behind the other when the line between them lies this near to both their headings. */
    private static final double IN_LINE = 0.995;
    /** In one tick it goes no further into the next rail's block than this: or it could come out of the far side. */
    private static final double ONE_BLOCK = 0.95;
    /**
     * Room shorter than this is no room. (NOT in the City Kit's file yet, 2026-12-28.) Drawn up a coupling's length
     * short of another train, the sum that says how much room is left came to 1.3E-15 of a block and not 0: a step
     * the game cannot make, which the tick then read as "something solid stopped it", and the train took the other
     * train for the end of the line (it waited a station's wait and went back, its patience never counted).
     * Measured headless, PLAN.md 6q.
     */
    private static final double HAIR = 1.0E-6;

    /** What one takes for a train on its line, and stops a coupling's length short of: the mod's own, and other mods'. */
    public static final TagKey<EntityType<?>> TRAINS = TagKey.create(Registries.ENTITY_TYPE,
            new ResourceLocation(CyberpunkMod.MODID, "trains"));
    /**
     * What a train in automatic mode stops for. Under its rail: a stop (it waits and goes on) or a terminus (it
     * waits and goes back). Beside its rail, at the rail's height: a platform's edge, of whose length it stops at
     * the middle.
     */
    public static final TagKey<Block> STATION_STOP = blockTag("station_stop"), STATION_TERMINUS = blockTag("station_terminus"),
            PLATFORM_EDGE = blockTag("platform_edge");

    private static TagKey<Block> blockTag(String path) {
        return TagKey.create(Registries.BLOCK, new ResourceLocation(CyberpunkMod.MODID, path));
    }

    /**
     * A train running by itself nose first does not run while the track this many couplings behind it is not
     * running: carriages standing there have no turns, and it would pull away from them.
     */
    private static final int TAIL = 3;
    /** Standing on a rail, two vehicles nearer than this are on top of one another: neither is at the other's end. */
    private static final double APART = 1.0;
    /** Following a chain of couplings, no further than this many vehicles (a ring of them would never end). */
    private static final int CHAIN = 64;

    /** In automatic mode it is at a stop when the stop is no further ahead than this, in blocks. */
    private static final double ARRIVED = 0.01;
    /** A stop it has run past by more than this is behind it. */
    private static final double PASSED = 0.05;
    /** How many rails ahead it ever looks for a stop, and how many rails of a platform it measures either way. */
    private static final int FAR = 48, PLATFORM = 64;

    private final Kind kind;

    // ---- the server's ----
    /** Its heading, exactly: a unit vector along the ground (HEADING is the same, as an angle). */
    private double forwardX, forwardZ = 1.0;
    /** How far along the track it goes this tick, in blocks: nose first when positive. */
    private double speed;
    /** The game tick it last had its turn in: a follower asks whether the one ahead has moved yet this tick. */
    private long movedAt = -1;
    /** Braked to a stand with the brake still held: it does not set off backwards until the key is let go. */
    private boolean stopHeld;
    /** Held back this tick by the end of the line, another train or a wall: so the one pushing it stops too. */
    private boolean blocked;
    /**
     * Why it is held (set with {@code blocked}): the track ends here, or the track goes on into chunks the server
     * is not running. Handed up a train from the car at its front, so the one that drives knows.
     */
    private boolean ended, edge;
    /** Held this tick by another train standing in its way, not one of its own (handed up a train as those are). */
    private boolean byTrain;
    /** Set by {@link #onward}: the rail it would go on to is in a chunk the server is not running. */
    private boolean edgeAhead;
    /** Automatic: ticks it has stood at that edge; the carriages it had when it turned there, and where. */
    private int atEdge;
    private int edgeTail = -1;
    private @Nullable Vec3 turnedAt;
    /** Something solid stopped it last tick (read in the next: a train running by itself takes it for the end of the line). */
    private boolean struck;
    /** How many vehicles follow this one, as the one behind last said, and the game tick it said so in. */
    private int trailing;
    private long trailingAt = -1;

    // ---- the doors' ----
    /** How many ticks it has stood, and the sides that had a platform when it last looked. */
    private int stood;
    private int platforms;
    /** Its doors are to be shut: it is about to set off, or stands where it is not to open them. Handed down a train. */
    private boolean shut = true;
    /** A client's: how far open each side's doors are, 0 to 1, last tick and this (0 the right's, 1 the left's). */
    private final float[] doorWas = new float[2], doorNow = new float[2];

    // ---- automatic mode's ----
    /** Running by itself (a driving car's; kept with it). */
    private boolean auto;
    /** The way it runs by itself: 1 nose first, -1 tail first (pushing its carriages). */
    private int way = 1;
    /** How many more ticks it waits where it has stopped, and whether it then goes back the way it came. */
    private int dwell;
    private boolean turnBack;
    /** How many ticks it has stood behind another train (after its patience it goes back the way it came). */
    private int held;
    /** Where it stood when that count began. */
    private @Nullable Vec3 heldAt;
    /** The rail of the stop it last waited at: not stopped at again until it has left it. */
    private @Nullable BlockPos served;
    /** Read back from a save in the middle of a wait: the rail under it is the stop it is waiting at. */
    private boolean servedHere;
    /** The driver's jump key was down last tick (it switches the mode as it goes down). */
    private boolean jumpHeld;
    /** How long its driver has sat there: they are told the jump key's use, once the game's own line has been read. */
    private int driverTicks;
    private static final int TELL_DRIVER = 50;
    /** It had a driver last tick (a jump key that is down as they board switches nothing). */
    private boolean hadDriver;
    /** The platform last measured: its rails, and the one at its middle (null: a platform the track ends at). */
    private final java.util.Set<BlockPos> platform = new java.util.HashSet<>();
    private @Nullable BlockPos platformMiddle;
    /** What {@link #look} found: the nearest stop ahead, how far along the track, and the rail it is at. */
    private Stop stop = Stop.NONE;
    private double stopAt;
    private @Nullable BlockPos stopRail;

    /** What a train in automatic mode stops for. */
    private enum Stop {
        NONE, STATION, TERMINUS, END, EDGE
    }
    private @Nullable UUID leaderId;
    private @Nullable Entity leader;
    /**
     * A follower's: what the gap to the one ahead is out by (NaN when not known), which end of this one that one
     * is at (1 the nose, -1 the tail), and the last of its moves counted into the gap.
     */
    private double gap = Double.NaN, towards = 1.0;
    private long leaderMoveCounted = -1;
    /** Whether the tags have been read for a coupling yet, and how long the one ahead has not been found. */
    private boolean tagsRead;
    private int leaderMissing;

    public RailTrainEntity(EntityType<? extends RailTrainEntity> type, Level level, Kind kind) {
        super(type, level);
        this.kind = kind;
    }

    public Kind kind() {
        return kind;
    }

    @Override
    protected void defineSynchedData() {
        super.defineSynchedData();
        entityData.define(HEADING, 0.0F);
        entityData.define(DOORS, (byte) 0);
    }

    // ---- its heading --------------------------------------------------------------------------------------------

    /** The way its nose points, along the ground: a unit vector. */
    public Vec3 forward() {
        float yaw = entityData.get(HEADING) * Mth.DEG_TO_RAD;
        return new Vec3(-Mth.sin(yaw), 0.0, Mth.cos(yaw));
    }

    /**
     * Points its nose this way (any length; nothing if there is none). On a rail the heading then settles on the
     * rail's own line, whichever end of it is nearer this.
     */
    public void face(double x, double z) {
        double length = Math.sqrt(x * x + z * z);
        if (length < 1.0E-6)
            return;
        forwardX = x / length;
        forwardZ = z / length;
        entityData.set(HEADING, (float) (Mth.atan2(-forwardX, forwardZ) * Mth.RAD_TO_DEG));
    }

    /**
     * The track under it climbing toward its nose (1), level (0) or falling (-1): its riders tip with the floor.
     * Read from the rail, so a client knows it too.
     */
    public int climb() {
        Rail rail = rail();
        if (rail == null || rail.rise == 0)
            return 0;
        Vec3 forward = forward();
        return forward.x * rail.alongX + forward.z * rail.alongZ < 0 ? -rail.rise : rail.rise;
    }

    /**
     * The rail it stands on: the line the track runs along there (a unit vector from the rail's first end to its
     * second), how it climbs along that line (1 up, 0 level, -1 down), and the two ends.
     */
    private record Rail(BlockPos pos, double alongX, double alongZ, int rise, Vec3i endA, Vec3i endB) {
    }

    private @Nullable Rail rail() {
        return railAt(getCurrentRailPosition());
    }

    private @Nullable Rail railAt(BlockPos pos) {
        if (!level().isLoaded(pos))
            return null; // (asking would load the chunk)
        BlockState state = level().getBlockState(pos);
        if (!BaseRailBlock.isRail(state))
            return null;
        RailShape shape = ((BaseRailBlock) state.getBlock()).getRailDirection(state, level(), pos, this);
        Pair<Vec3i, Vec3i> ends = exits(shape);
        Vec3i a = ends.getFirst(), b = ends.getSecond();
        double x = b.getX() - a.getX(), z = b.getZ() - a.getZ(), length = Math.sqrt(x * x + z * z);
        return new Rail(pos, x / length, z / length, b.getY() - a.getY(), a, b);
    }

    /**
     * The rail the track goes on to from this one, the way it is moving (1 nose first, -1 tail first): none at the
     * end of the line (or at the edge of what the server is running: {@link #onward}). Off a slope's upper end
     * that is a rail one block higher; off anything else, one at this height or the top of a slope down. (Where
     * the minecart code will look, a moment later.)
     */
    private @Nullable Rail beyond(Rail rail, double way) {
        double moveX = forwardX * way, moveZ = forwardZ * way;
        boolean second = rail.endB.getX() * moveX + rail.endB.getZ() * moveZ >= rail.endA.getX() * moveX + rail.endA.getZ() * moveZ;
        Vec3i end = second ? rail.endB : rail.endA, other = second ? rail.endA : rail.endB;
        return onward(rail, end, other);
    }

    /**
     * The rail past that end of this one, or none; with none, {@code edgeAhead} says whether that is because the
     * track goes on into a chunk the server is not running, or one not loaded at all (a train stops short of
     * such a chunk: it never runs into it, and never loads it). A loaded chunk with no rail there is the end of
     * the track, running or not.
     */
    private @Nullable Rail onward(Rail rail, Vec3i end, Vec3i other) {
        BlockPos beside = rail.pos.offset(end.getX(), 0, end.getZ());
        BlockPos first = end.getY() > other.getY() ? beside.above() : beside;
        Rail next = railAt(first);
        if (next == null)
            next = railAt(first.below());
        edgeAhead = next == null ? !level().isLoaded(first)
                : !(level() instanceof ServerLevel server) || !server.isPositionEntityTicking(next.pos);
        return edgeAhead ? null : next;
    }

    /**
     * Lays its heading along this rail, toward whichever end the heading is nearer: so it turns with the track,
     * an eighth of a turn at a corner, and never about. Come onto a rail square across its heading (two corners
     * that make a hairpin, or a rail laid across the line), the end it came in by is behind the way it is going.
     */
    private void follow(Rail rail) {
        double along = forwardX * rail.alongX + forwardZ * rail.alongZ;
        if (Math.abs(along) < 0.01) {
            double in = (getX() - rail.pos.getX() - 0.5) * rail.alongX + (getZ() - rail.pos.getZ() - 0.5) * rail.alongZ;
            along = speed < 0 ? in : -in;
        }
        face(along < 0 ? -rail.alongX : rail.alongX, along < 0 ? -rail.alongZ : rail.alongZ);
    }

    // ---- a tick ---------------------------------------------------------------------------------------------------

    @Override
    public void tick() {
        if (!(level() instanceof ServerLevel level)) {
            super.tick(); // a client only glides to where the server says it is
            slideDoors();
            return;
        }
        Rail rail = rail();
        boolean wasStruck = struck;
        struck = false;
        blocked = false;
        ended = false;
        edge = false;
        byTrain = false;
        if (rail == null) {
            // off the track it is a minecart off the track, and falls or slides as one does
            speed = 0;
            stopHeld = false;
            gap = Double.NaN;
        } else {
            follow(rail);
            double wanted = motor(level, rail);
            Rail next = wanted == 0 ? null : beyond(rail, Math.signum(wanted));
            speed = clear(level, rail, next, wanted);
            // (held at the end of the line, itself or the carriage it pushes, or by something solid on the line)
            if (running() && dwell == 0 && (wasStruck || wanted != 0 && speed == 0 && ended))
                arrive(Stop.END, null);
            // stood behind another train: after its patience it goes back the way it came (or two trains that met
            // on one track, and one that came up behind a parked one, would stand there for good)
            // (a train held through a carriage it pushes is held every other tick, the carriage wanting to move
            // only when this one has: so the count is of the ticks it is held, and starts again when it has got
            // a block away)
            if (running() && dwell == 0 && wanted != 0 && speed == 0 && byTrain) {
                if (held == 0)
                    heldAt = position();
                int patience = ServerOptions.trainBlockedPatience();
                if (patience > 0 && ++held >= patience) {
                    held = 0;
                    way = -way;
                }
            } else if (held > 0 && (!running() || heldAt == null || position().distanceToSqr(heldAt) > 1.0)) {
                held = 0;
            }
            handOver(rail, next);
        }
        workDoors(level, rail);
        movedAt = level.getGameTime();
        // 1.21.1: the minecart code nudges a slow cart by its rider's own movement, ten times what later lines do by
        // their keys, and off the rail's line at that: a train is moved by its motor alone
        if (getFirstPassenger() instanceof Player rider)
            rider.setDeltaMovement(rider.getDeltaMovement().multiply(0.0, 1.0, 0.0));
        Vec3 from = position();
        super.tick();
        if (rail == null || isRemoved())
            return;
        Vec3 moved = position().subtract(from);
        if (speed == 0 && moved.lengthSqr() < 1.0E-5) {
            // (a rider's movement keys nudge a slow minecart along, a thousandth of a block a tick: not this one)
            setPos(from);
        } else if (moved.length() < Math.abs(speed) * 0.5) {
            // something solid stopped it: the motor does not go on pushing at full speed
            speed = Math.copySign(moved.length(), speed);
            blocked = true;
            ended = true; // (as good as the end of the line: a train running by itself goes back)
            struck = true;
        }
        gap -= towards * speed; // (a follower's: it has closed on the one ahead by that much)
        Rail now = rail();
        if (now != null)
            follow(now);
    }

    /** The speed the motor wants this tick: the coupling's, the driver's, or the brake's. */
    private double motor(ServerLevel level, Rail rail) {
        double top = ServerOptions.trainTopSpeed();
        Entity ahead = leader(level);
        if (leaderId != null) {
            stopHeld = false;
            if (ahead != null)
                return keepUp(ahead, top);
            gap = Double.NaN;
            return brake(speed); // (waiting for one not loaded yet: stood still)
        }
        gap = Double.NaN;
        ServerPlayer driver = kind.driven && getFirstPassenger() instanceof ServerPlayer player ? player : null;
        if (driver != null) {
            // the driver's jump key switches the mode, as it goes down: a key that was down as they boarded
            // (one who jumps aboard) counts from when it is next let go
            boolean jump = driver.jumping;
            if (jump && !jumpHeld && hadDriver)
                switchAutomatic(driver);
            jumpHeld = jump;
            hadDriver = true;
            if (++driverTicks == TELL_DRIVER)
                say(driver, "driving", Component.keybind("key.jump"));
        } else {
            jumpHeld = false;
            hadDriver = false;
            driverTicks = 0;
        }
        if (running()) {
            stopHeld = false;
            return automatic(level, rail, top);
        }
        if (driver != null)
            return throttle(driver, top);
        stopHeld = false;
        return brake(speed);
    }

    private static double brake(double speed) {
        double braking = ServerOptions.trainBraking();
        return Math.abs(speed) <= braking ? 0 : speed - Math.copySign(braking, speed);
    }

    /**
     * The driver's keys: forward is the way the nose points and back the other, whichever way they look. A key
     * against the way it is rolling is the brake; with neither held it rolls on, losing what a ridden minecart
     * loses.
     */
    private double throttle(ServerPlayer driver, double top) {
        int want = driver.zza == 0 ? 0 : driver.zza > 0 ? 1 : -1; // (as the client reports its keys on this line)
        if (want == 0) {
            stopHeld = false;
            double rolling = speed * RIDDEN_SLOWDOWN;
            return Math.abs(rolling) < STANDSTILL ? 0 : rolling;
        }
        if (stopHeld)
            return 0;
        if (speed * want < 0) {
            double slowed = brake(speed);
            stopHeld = slowed == 0;
            return slowed;
        }
        return Mth.clamp(speed + want * ServerOptions.trainAcceleration(), -top, top);
    }

    /**
     * A follower's speed: that of the one ahead, and a little more or less to bring the gap back to the coupling's
     * length. "Ahead" is whichever end of this one the leader is at, and the leader's speed is taken as leaving or
     * closing along the line between the two, so it holds round a corner, where their headings differ.
     *
     * <p>The gap is one along the TRACK. With the two in line that is the distance between them, and is measured.
     * Round a corner or over the brow of a slope the distance is shorter than the track, and a follower steering
     * by it surges and hangs back by three quarters of a block (in a model of this): there the gap is counted
     * instead, from the last one measured and what each has travelled since.</p>
     */
    private double keepUp(Entity ahead, double top) {
        Vec3 to = ahead.position().subtract(position());
        towards = to.x * forwardX + to.z * forwardZ < 0 ? -1 : 1;
        double leaving = 0;
        double out = to.length() - ServerOptions.trainCouplingLength();
        if (ahead instanceof RailTrainEntity train) {
            train.trailing = 1 + trailing();
            train.trailingAt = level().getGameTime();
            // (one that has stopped having turns, at the edge of what the server is running, is standing still,
            // whatever speed it was last doing)
            double theirs = level().getGameTime() - train.movedAt > 1 ? 0 : train.speed;
            leaving = train.forwardX * to.x + train.forwardZ * to.z < 0 ? -theirs : theirs;
            // (a count that has gone astray, as when one of the two missed a turn, lasts until they are next in
            // line)
            if (!Double.isNaN(gap) && !inLine(train, to))
                out = gap + (train.movedAt != leaderMoveCounted ? leaving : 0);
            leaderMoveCounted = train.movedAt;
            gap = out;
            // Which of the two has its turn first in a tick is the game's affair. If the one ahead has moved
            // already, the gap is measured from where it is now, and is put back to what it was before that move:
            // or the follower would sit a tick's travel too close at speed (0.6 of a block, in a model of this).
            if (train.movedAt == level().getGameTime())
                out -= leaving;
        } else {
            gap = Double.NaN;
        }
        if (Math.abs(out) < SLACK)
            out = 0;
        double closing = Mth.clamp(leaving + Mth.clamp(out * GAIN, -CATCH_UP, CATCH_UP), -top - CATCH_UP, top + CATCH_UP);
        return Math.abs(closing) < 1.0E-4 ? 0 : towards * closing;
    }

    /**
     * Whether the straight line to the one ahead is the track between them: it lies along both their headings,
     * and they are on the level at one height, or on one slope.
     */
    private boolean inLine(RailTrainEntity ahead, Vec3 to) {
        double flat = Math.sqrt(to.x * to.x + to.z * to.z);
        if (flat < 1.0E-6 || Math.abs(to.x * forwardX + to.z * forwardZ) < IN_LINE * flat
                || Math.abs(to.x * ahead.forwardX + to.z * ahead.forwardZ) < IN_LINE * flat)
            return false;
        boolean sloping = climb() != 0;
        if (sloping != (ahead.climb() != 0))
            return false;
        return Math.abs(sloping ? Math.abs(to.y) - flat : to.y) < 0.1;
    }

    /**
     * The wanted speed, cut to the room the line has: it stops at the middle of the last rail and does not run off
     * the end, and it stops a coupling's length short of another train in its way (their buffers; the boxes the
     * game collides are a minecart's, far shorter than the trains look).
     */
    private double clear(ServerLevel level, Rail rail, @Nullable Rail next, double wanted) {
        if (wanted == 0)
            return 0;
        double way = Math.signum(wanted), room = Math.abs(wanted);
        double moveX = forwardX * way, moveZ = forwardZ * way;
        if (next == null) {
            double toMiddle = (rail.pos.getX() + 0.5 - getX()) * moveX + (rail.pos.getZ() + 0.5 - getZ()) * moveZ;
            double toEnd = Math.max(0, toMiddle) / (rail.rise == 0 ? 1.0 : SLOPE);
            if (toEnd < room) {
                room = toEnd;
                ended = !edgeAhead;
                edge = edgeAhead;
            }
        }
        double length = ServerOptions.trainCouplingLength();
        // (a train running by itself slows for one ahead as it does for a stop, so it looks its braking distance on)
        double slowing = running() ? ServerOptions.trainBraking() : 0;
        double sight = length + room + 1.0 + (slowing > 0 ? room * room / (2 * slowing) : 0);
        for (AbstractMinecart other : level.getEntitiesOfClass(AbstractMinecart.class, getBoundingBox().inflate(sight),
                cart -> cart != this && (cart instanceof RailTrainEntity || cart.getType().is(TRAINS)))) {
            RailTrainEntity train = other instanceof RailTrainEntity its ? its : null;
            // the one it follows is the coupling's business; one that follows it moves out of its way, unless
            // that one is held itself
            boolean pushed = train != null && getUUID().equals(train.leaderId);
            // (one it pushes that has stopped having turns stands at the edge of what the server is running, and
            // does not move out of its way)
            boolean stood = pushed && level.getGameTime() - train.movedAt > 1;
            if (other == leader || pushed && !train.blocked && !stood)
                continue;
            Vec3 to = other.position().subtract(position());
            if (to.x * moveX + to.z * moveZ <= 0 || Math.abs(to.x * moveZ - to.z * moveX) > BESIDE || Math.abs(to.y) > length)
                continue;
            double clear = Math.max(0, to.length() - length);
            if (slowing > 0 && !pushed && clear > 2 * slowing)
                clear = Math.sqrt(2 * slowing * clear);
            if (clear < room) {
                room = clear;
                // (held by the carriage it pushes: for the reason that one is held)
                ended = pushed && train.ended && !stood;
                edge = pushed && (train.edge || stood);
                byTrain = pushed ? train.byTrain && !stood : true;
            }
        }
        if (room < HAIR)
            room = 0;
        blocked = room < Math.abs(wanted);
        return way * room;
    }

    /**
     * Gives the minecart code the velocity that makes it move this tick's distance: along the heading (which lies
     * on the rail), with what that code will take off or add put back first.
     *
     * <p>That code moves a cart in a straight line over the ground and lays it on the rail it lands on a tick
     * later. So a step that ends on the next rail is not the length it was on this one: shorter on to a slope,
     * longer off one, and across a corner only the part along the new line counts. The part of the step past
     * this rail's end is sized for the rail it lands on, or a train gains or loses up to a fifth of a block at
     * every such join and its carriages cannot hold their distance (both in a model of that code).</p>
     */
    private void handOver(Rail rail, @Nullable Rail next) {
        double step = Math.abs(speed), way = speed < 0 ? -1 : 1;
        double here = rail.rise == 0 ? 1.0 : SLOPE;
        double ground = step * here;
        if (next != null) {
            double moveX = forwardX * way, moveZ = forwardZ * way;
            // (a corner's rail is the short way across its block; the others run edge to edge)
            double half = rail.alongX != 0 && rail.alongZ != 0 ? SLOPE / 2 : 0.5;
            double toEnd = half - ((getX() - rail.pos.getX() - 0.5) * moveX + (getZ() - rail.pos.getZ() - 0.5) * moveZ);
            if (toEnd >= 0 && ground > toEnd) {
                double turn = Math.max(0.5, Math.abs(moveX * next.alongX + moveZ * next.alongZ));
                double there = (next.rise == 0 ? 1.0 : SLOPE) / turn;
                ground = toEnd + Math.min((step - toEnd / here) * there, ONE_BLOCK);
            }
        }
        ground *= way;
        double x = forwardX * ground, z = forwardZ * ground;
        if (isVehicle()) {
            x /= RIDDEN_SHARE;
            z /= RIDDEN_SHARE;
        }
        if (rail.rise != 0) {
            double pull = SLOPE_PULL * (isInWater() ? 0.2 : 1.0);
            x += rail.alongX * rail.rise * pull;
            z += rail.alongZ * rail.rise * pull;
        }
        setDeltaMovement(x, 0.0, z);
    }

    /**
     * The game's cap on a minecart's speed is 0.4 blocks a tick, asked for here: a train's is its own top speed,
     * and the little more a follower may take to close a gap. (The cap is on a tick's move over the ground, which
     * into a corner is longer than the step along the track: by no more than the diagonal of a square.)
     */
    @Override
    protected double getMaxSpeed() {
        return (ServerOptions.trainTopSpeed() + CATCH_UP) * Math.sqrt(2.0);
    }

    /** 1.21.1: NeoForge asks this for a cart on a rail, and answers with the rail's own cap (0.4) and the cart's (1.2). */
    @Override
    public double getMaxSpeedWithRail() {
        return getMaxSpeed();
    }

    /** 1.21.1: a cart that takes passengers by itself picks up any animal it meets; a train does not (nor on later lines). */
    @Override
    public boolean canBeRidden() {
        return false;
    }

    @Override
    public AbstractMinecart.Type getMinecartType() {
        return AbstractMinecart.Type.RIDEABLE; // (a plain cart: what it is a cart OF is asked for loot, power and sounds)
    }

    // ---- automatic mode -------------------------------------------------------------------------------------------

    /** 1.20.1: its name stands over the model's roof, not the box's top (the later lines' type builder says this). */
    @Override
    public float getNameTagOffsetY() {
        return RailTrainSizes.top(kind.id) + 0.5F;
    }

    /** Whether it is running by itself: switched to, a driving car at the head of its train, and the server allows it. */
    private boolean running() {
        return auto && kind.driven && leaderId == null && ServerOptions.trainAutomatic();
    }

    /** Whether it is switched to run by itself. */
    public boolean isAutomatic() {
        return auto;
    }

    /** Automatic mode on or off, by this player (told on the action bar what came of it). */
    private void switchAutomatic(Player player) {
        String said;
        if (auto) {
            setAutomatic(false);
            said = "auto_off";
        } else if (!ServerOptions.trainAutomatic()) {
            said = "auto_disabled";
        } else {
            setAutomatic(true);
            said = "auto_on";
        }
        say(player, said);
    }

    /** A line on the player's action bar, of the trains' own (lang: message.cityworld_cyberpunk.train.*). */
    private static void say(Player player, String what, Object... with) {
        player.displayClientMessage(Component.translatable("message." + CyberpunkMod.MODID + ".train." + what, with), true);
    }

    /** Sets it running by itself, the way it is rolling (nose first from a stand), or hands it back to a driver. */
    public void setAutomatic(boolean on) {
        auto = on && kind.driven;
        way = speed < 0 ? -1 : 1;
        dwell = 0;
        held = 0;
        turnBack = false;
        served = null;
        servedHere = false;
        atEdge = 0;
        edgeTail = -1;
        stopHeld = false;
        platform.clear();
        platformMiddle = null;
    }

    /** How many vehicles follow this one (each tells the one ahead, every tick it is coupled). */
    private int trailing() {
        return level().getGameTime() - trailingAt > 2 ? 0 : trailing;
    }

    /**
     * The speed a train running by itself wants this tick: its cruising speed, less as a stop comes near (the
     * speed its brake takes off in the distance left, so it draws up at the stop and not past it), none while it
     * waits there.
     */
    private double automatic(ServerLevel level, Rail rail, double top) {
        if (servedHere) {
            served = rail.pos;
            servedHere = false;
        }
        if (served != null && !served.equals(rail.pos))
            served = null;
        if (dwell > 0) {
            if (--dwell == 0 && turnBack) {
                way = -way;
                turnBack = false;
            }
            return brake(speed);
        }
        if (speed * way < 0)
            return brake(speed); // (switched on while rolling the other way)
        if (way > 0 && !tailRunning(level))
            return brake(speed); // (its carriages, if it has any, are standing where nothing has a turn)
        double cruise = Math.min(top, ServerOptions.trainCruiseSpeed()), braking = ServerOptions.trainBraking();
        // (pushing, the end of the line comes to the far carriage first: so far ahead of this one)
        double train = way < 0 ? trailing() * ServerOptions.trainCouplingLength() : 0;
        look(level, rail, cruise * cruise / (2 * braking) + 2.0 + train, train);
        double limit = cruise;
        if (stop != Stop.EDGE)
            atEdge = 0;
        if (stop != Stop.NONE) {
            double left = stopAt - (stop == Stop.END || stop == Stop.EDGE ? train : 0);
            if (left <= ARRIVED) {
                if (stop != Stop.EDGE)
                    atEdge = 0;
                arrive(stop, stopRail);
                return 0;
            }
            limit = Math.min(cruise, Math.min(left, Math.sqrt(2 * braking * left)));
        }
        return way * Math.min(limit, Math.abs(speed) + ServerOptions.trainAcceleration());
    }

    /**
     * Whether the track behind its tail is running, a few couplings back in a straight line. Where it is not, any
     * carriages there are standing still whatever this one does (the server gives them no turns), and a train that
     * set off would leave them and part its couplings: so it waits, as it waits at the edge ahead. It cannot ask
     * the carriages themselves: one that has no turns says nothing.
     */
    private boolean tailRunning(ServerLevel level) {
        double length = ServerOptions.trainCouplingLength();
        // (it turned at the edge with its carriages first: no more of the track behind is asked for than they stand
        // on, or it would wait there for the track past the edge)
        if (edgeTail >= 0 && (turnedAt == null || position().distanceToSqr(turnedAt) > (TAIL + 1) * length * (TAIL + 1) * length))
            edgeTail = -1;
        int tail = edgeTail < 0 ? TAIL : Math.min(TAIL, edgeTail);
        for (int n = 1; n <= tail; n++) {
            double back = n * length;
            if (!level.isPositionEntityTicking(BlockPos.containing(getX() - forwardX * back, getY(), getZ() - forwardZ * back)))
                return false;
        }
        return true;
    }

    /**
     * It has drawn up at a stop: it waits there. At the edge of what the server is running it stands a while, in
     * case the edge moves on with a player, and then goes back the way it came. (It only stood there at first: so
     * every train ran out from its station to the edge, and stayed. "i rarely see a placed one", the owner,
     * 2026-12-28; in his save 9 trains of 14 stood in a tunnel at a chunk's border and 21 stations of 23 had none.)
     */
    private void arrive(Stop at, @Nullable BlockPos rail) {
        if (at == Stop.EDGE) {
            int wait = ServerOptions.trainEdgeWait();
            if (wait > 0 && ++atEdge >= wait) {
                atEdge = 0;
                served = null;
                if (way < 0) { // (it pushed its carriages here: it knows how many it has to pull away)
                    edgeTail = trailing();
                    turnedAt = position();
                }
                way = -way;
            }
            return;
        }
        served = rail;
        turnBack = at != Stop.STATION;
        dwell = ServerOptions.trainStationDwell();
        if (dwell == 0 && turnBack) {
            way = -way;
            turnBack = false;
        }
    }

    /**
     * Looks along the track the way it is going, no further than {@code reach} blocks, for the first thing to
     * stop at: a station (a block of {@code #cityworld_cyberpunk:station_stop} under a rail, or the middle of a
     * platform), a terminus ({@code station_terminus} under a rail), the end of the track, or the edge of what
     * the server is running. Answers in {@code stop}, {@code stopAt} (how far, along the track, from where it
     * is) and {@code stopRail}. It reads loaded blocks only.
     *
     * <p>{@code train}: how far ahead of this one the far carriage is, when it is pushing them (or 0). A station
     * or a terminus is this car's to stop over, the end of the track is the far carriage's: so having found one
     * it looks on for the other, that much further, and answers the end where the carriage would be at it first.
     * (NOT in the City Kit's file yet, 2026-12-28. Without it a train going home tail first aimed its driving car
     * at the terminus marker, three rails from the buffers, and ran its carriages into the end of the line at
     * full speed: with two carriages the couplings closed up by 0.4 of a block. Measured headless, PLAN.md 6q.)</p>
     */
    private void look(ServerLevel level, Rail rail, double reach, double train) {
        stop = Stop.NONE;
        stopRail = null;
        Stop first = Stop.NONE;
        double firstAhead = 0;
        BlockPos firstRail = null;
        double moveX = forwardX * way, moveZ = forwardZ * way;
        // how far ahead the middle of the rail it is on is (behind it, when less than nothing)
        double ahead = ((rail.pos.getX() + 0.5 - getX()) * moveX + (rail.pos.getZ() + 0.5 - getZ()) * moveZ)
                / (rail.rise == 0 ? 1.0 : SLOPE);
        boolean second = rail.endB.getX() * moveX + rail.endB.getZ() * moveZ >= rail.endA.getX() * moveX + rail.endA.getZ() * moveZ;
        Rail at = rail;
        for (int n = 0; n < FAR && ahead <= reach; n++) {
            if (first == Stop.NONE && ahead >= -PASSED && !at.pos.equals(served)) {
                BlockState under = level.getBlockState(at.pos.below()); // (the rail's own chunk: loaded)
                Stop here = under.is(STATION_TERMINUS) ? Stop.TERMINUS
                        : under.is(STATION_STOP) || at.pos.equals(platformMiddle(level, at, second)) ? Stop.STATION : Stop.NONE;
                if (here != Stop.NONE) {
                    if (train <= 0) {
                        found(here, ahead, at.pos);
                        return;
                    }
                    // (pushing: on, no further than the far carriage will be when this car stands here)
                    first = here;
                    firstAhead = ahead;
                    firstRail = at.pos;
                    reach = Math.min(reach, ahead + train);
                }
            }
            Vec3i end = second ? at.endB : at.endA, other = second ? at.endA : at.endB;
            Rail next = onward(at, end, other);
            if (next == null) {
                // (with a stop found first, this end is within the train's length of it: the carriage's comes first)
                found(edgeAhead ? Stop.EDGE : Stop.END, ahead, at.pos);
                return;
            }
            ahead += half(at) + half(next);
            second = outBySecond(next, end);
            at = next;
        }
        if (first != Stop.NONE)
            found(first, firstAhead, firstRail);
    }

    /**
     * Come onto a rail out of the end {@code end} of the one before it: whether the track goes on out of this
     * rail's second end (or its first). By the end that does not lead back to the rail it came from.
     */
    private static boolean outBySecond(Rail next, Vec3i end) {
        return next.endA.getX() == -end.getX() && next.endA.getZ() == -end.getZ()
                || !(next.endB.getX() == -end.getX() && next.endB.getZ() == -end.getZ())
                        && next.endB.getX() * end.getX() + next.endB.getZ() * end.getZ() >= next.endA.getX() * end.getX()
                                + next.endA.getZ() * end.getZ();
    }

    private void found(Stop what, double ahead, BlockPos rail) {
        stop = what;
        stopAt = Math.max(0, ahead);
        stopRail = rail;
    }

    /** Half the length of a rail, along the track: a corner cuts across its block, a slope climbs through it. */
    private static double half(Rail rail) {
        return rail.rise != 0 ? 0.5 / SLOPE : rail.alongX != 0 && rail.alongZ != 0 ? SLOPE / 2 : 0.5;
    }

    /** Whether this rail runs along a platform: level, straight, a platform's edge beside it at its own height. */
    private boolean atPlatform(ServerLevel level, Rail rail) {
        if (rail.rise != 0 || rail.alongX != 0 && rail.alongZ != 0)
            return false;
        int sideX = rail.alongX != 0 ? 0 : 1, sideZ = rail.alongX != 0 ? 1 : 0;
        return edgeAt(level, rail.pos.offset(sideX, 0, sideZ)) || edgeAt(level, rail.pos.offset(-sideX, 0, -sideZ));
    }

    private static boolean edgeAt(ServerLevel level, BlockPos pos) {
        return level.isLoaded(pos) && level.getBlockState(pos).is(PLATFORM_EDGE);
    }

    /**
     * The rail at the middle of the platform this rail runs along, or null: it runs along none, or the track
     * ends at this platform (then the end of the track is the stop, and one wait is enough). A platform is
     * measured once, both ways along the track from the first of its rails the train comes to, and remembered
     * until the train comes to a rail that is not of it.
     */
    private @Nullable BlockPos platformMiddle(ServerLevel level, Rail rail, boolean second) {
        if (platform.contains(rail.pos))
            return platformMiddle;
        if (!atPlatform(level, rail))
            return null;
        platform.clear();
        platformMiddle = null;
        java.util.ArrayList<BlockPos> rails = new java.util.ArrayList<>();
        boolean terminus = false;
        for (int pass = 0; pass < 2; pass++) {
            // on from this rail, then back from it
            boolean out = pass == 0 ? second : !second;
            Rail at = rail;
            for (int n = 0; n < PLATFORM; n++) {
                Vec3i end = out ? at.endB : at.endA, other = out ? at.endA : at.endB;
                Rail next = onward(at, end, other);
                if (next == null) {
                    terminus |= !edgeAhead;
                    break;
                }
                if (!atPlatform(level, next))
                    break;
                if (pass == 0)
                    rails.add(next.pos);
                else
                    rails.add(0, next.pos);
                // (a platform's rails are straight: out of the next by the same end)
                at = next;
            }
            if (pass == 0)
                rails.add(0, rail.pos);
        }
        platform.addAll(rails);
        if (!terminus)
            platformMiddle = rails.get(rails.size() / 2);
        return platformMiddle;
    }

    // ---- the doors --------------------------------------------------------------------------------------------------
    // Owner, 2026-12-28: "and - opening and lcosing doors at station would be good too". A vehicle standing beside a
    // platform opens the doors of that side, and shuts them before it sets off. Each vehicle of a train looks at its
    // own sides (a train longer than its platform keeps the far carriage's shut); the car at the head says whether
    // it is a time to have them open, and that is handed down the train a vehicle a tick.

    /** The server's turn: the doors a standing vehicle has open, and none on one that moves or is about to. */
    private void workDoors(ServerLevel level, @Nullable Rail rail) {
        if (leaderId != null)
            shut = !(leader instanceof RailTrainEntity ahead) || ahead.shut;
        else if (running())
            shut = dwell <= DOOR_WARNING; // (waiting at a stop, and not yet about to leave: not held on the line)
        else
            shut = false;
        if (rail == null || speed != 0 || rail.rise != 0) {
            stood = 0;
            openDoors(0);
            return;
        }
        if (stood++ % DOOR_LOOK == 0)
            platforms = platformSides(level);
        if (shut)
            openDoors(0);
        else if (stood > DOOR_SETTLE)
            openDoors(platforms);
    }

    private void openDoors(int sides) {
        int now = entityData.get(DOORS);
        if (now == sides)
            return;
        entityData.set(DOORS, (byte) sides);
        level().playSound(null, getX(), getY() + 1.0, getZ(), sides == 0 ? SoundEvents.IRON_DOOR_CLOSE : SoundEvents.IRON_DOOR_OPEN,
                SoundSource.NEUTRAL, 0.35F, 1.3F);
    }

    /** The sides with a platform at one of its doors. */
    private int platformSides(ServerLevel level) {
        int out = 0;
        for (double door : kind.doors) {
            if (platformAt(level, door, 1) != null)
                out |= RIGHT;
            if (platformAt(level, door, -1) != null)
                out |= LEFT;
        }
        return out;
    }

    /** How many blocks out from the track's own a person stands clear of its side. */
    private int nearest() {
        return Math.max(1, Mth.ceil(kind.halfWide + 0.2));
    }

    /**
     * A platform beside it: the block to stand in, or null. So far ahead of its middle, on that side (1 its right, -1
     * its left), as near as a person stands clear of the train's side (or nearer, if there is only that). A platform
     * is a floor level with the top of the rail's own block (which is where the trains' floors are) with room over it
     * to stand, at least two blocks deep: so a wall's top or a viaduct's parapet is none.
     */
    private @Nullable BlockPos platformAt(ServerLevel level, double ahead, int side) {
        for (int n = nearest(); n >= 1; n--)
            if (standable(level, beside(ahead, side, n))
                    && (standable(level, beside(ahead, side, n + 1)) || n > 1 && standable(level, beside(ahead, side, n - 1))))
                return beside(ahead, side, n).above();
        return null;
    }

    /** The block at the rail's own height so far ahead of its middle and so many blocks out to that side. */
    private BlockPos beside(double ahead, int side, int out) {
        // (its right is a quarter turn on from its nose: -z, x)
        return BlockPos.containing(getX() + forwardX * ahead - forwardZ * side * out, getY() + 0.1,
                getZ() + forwardZ * ahead + forwardX * side * out);
    }

    /** Whether that block has a whole top, with room over it for a person (a mat on it is no hindrance). */
    private static boolean standable(ServerLevel level, BlockPos floor) {
        if (!level.isLoaded(floor) || !level.getBlockState(floor).isFaceSturdy(level, floor, Direction.UP))
            return false;
        BlockPos feet = floor.above(), head = feet.above();
        return level.getBlockState(feet).getCollisionShape(level, feet).max(Direction.Axis.Y) < 0.2
                && level.getBlockState(head).getCollisionShape(level, head).isEmpty() && level.getFluidState(feet).isEmpty()
                && !BaseRailBlock.isRail(level.getBlockState(feet));
    }

    /** A client's: each side's doors a little further toward where the server says they are. */
    private void slideDoors() {
        int open = entityData.get(DOORS);
        for (int side = 0; side < 2; side++) {
            doorWas[side] = doorNow[side];
            doorNow[side] = Mth.clamp(doorNow[side] + ((open & 1 << side) != 0 ? 1.0F : -1.0F) / DOOR_SLIDE, 0.0F, 1.0F);
        }
    }

    /** How far open the doors of its right (or its left) are drawn, 0 to 1: slow to start and to stop. */
    public float doorsOpen(boolean right, float partialTick) {
        int side = right ? 0 : 1;
        float t = Mth.lerp(partialTick, doorWas[side], doorNow[side]);
        return t * t * (3.0F - 2.0F * t);
    }

    // ---- getting off ------------------------------------------------------------------------------------------------

    /**
     * Where one who gets off is put (owner, 2026-12-28: "can shift-exiting train put player on platform if possible
     * instead of n tracks lol"; a minecart looks only at the eight blocks round it, and finds the track's bed).
     * On a platform beside the vehicle, if there is one: on the side they look to before the other, at the place
     * nearest where they sat, clear of the train's side. With none, on the ground beside it, off every rail. And
     * with none of that, where a minecart would.
     */
    @Override
    public Vec3 getDismountLocationForPassenger(LivingEntity rider) {
        if (!(level() instanceof ServerLevel level))
            return super.getDismountLocationForPassenger(rider);
        Vec3 look = rider.getLookAngle();
        int first = -look.x * forwardZ + look.z * forwardX < 0 ? -1 : 1;
        double sat = Mth.clamp((rider.getX() - getX()) * forwardX + (rider.getZ() - getZ()) * forwardZ, -1.5, 1.5);
        for (int side = first, sides = 0; sides < 2; side = -side, sides++)
            for (int n = 0; n <= 2 * OFF_ALONG; n++) {
                BlockPos at = platformAt(level, sat + step(n), side);
                Vec3 place = at == null ? null : placeAt(level, rider, at);
                if (place != null)
                    return place;
            }
        for (int side = first, sides = 0; sides < 2; side = -side, sides++)
            for (int n = 0; n <= 2 * OFF_ALONG; n++)
                for (int out : new int[] {nearest(), nearest() + 1, nearest() + 2, 1})
                    for (int down = 0; down <= 2; down++) { // (no higher: a top a block up that is no platform is a parapet)
                        Vec3 place = placeAt(level, rider, beside(sat + step(n), side, out).below(down));
                        if (place != null)
                            return place;
                    }
        return super.getDismountLocationForPassenger(rider);
    }

    /** How many blocks up and down the train one getting off is looked a place for. */
    private static final int OFF_ALONG = 4;

    /** 0, 1, -1, 2, -2, ... */
    private static int step(int n) {
        return (n & 1) == 0 ? -n / 2 : (n + 1) / 2;
    }

    /** Where they would stand in that block, or null: no floor there, no room, something that hurts, or a rail. */
    private static @Nullable Vec3 placeAt(ServerLevel level, LivingEntity rider, BlockPos feet) {
        if (!level.isLoaded(feet) || BaseRailBlock.isRail(level.getBlockState(feet)) || !level.getFluidState(feet).isEmpty())
            return null;
        Vec3 place = DismountHelper.findSafeDismountLocation(rider.getType(), level, feet, true);
        if (place == null || !DismountHelper.canDismountTo(level, place, rider, Pose.STANDING))
            return null;
        rider.setPose(Pose.STANDING);
        return place;
    }

    // ---- couplings ------------------------------------------------------------------------------------------------

    /** Couples this one behind (or before) that vehicle: it follows it from now on. */
    public void coupleTo(Entity ahead) {
        uncouple();
        addTag(COUPLE + ahead.getUUID());
        leaderId = ahead.getUUID();
        leader = ahead;
    }

    /** Lets go of the vehicle it follows. */
    public void uncouple() {
        getTags().removeIf(tag -> tag.startsWith(COUPLE));
        leaderId = null;
        leader = null;
        leaderMissing = 0;
        gap = Double.NaN;
    }

    /** Whether it follows another vehicle. */
    public boolean isCoupled() {
        return followed() != null;
    }

    /** The id of the vehicle it follows, or null (its tags read first, if it has not had a turn yet). */
    private @Nullable UUID followed() {
        if (!tagsRead)
            readCoupling();
        return leaderId;
    }

    // ---- coupling by hand -------------------------------------------------------------------------------------------
    // Owner, 2026-12-28: "The trains both types - i can tconnect the carrages - is that in ?" A coupling is one
    // vehicle following another, so a train is a chain from its last carriage to its head. A vehicle has two ends,
    // its nose and its tail, and one is free when nothing is coupled at it: neither the vehicle it follows nor one
    // that follows it. By hand a vehicle is only ever coupled to a FREE END, of a vehicle the track leads to
    // within the reach the server's options give: so never across to the next track, never into the middle of a
    // train, and never to one of its own train (a ring of couplings would hold itself still).

    /** Which end of this one a place is at: 1 its nose, -1 its tail. */
    private int endAt(Vec3 place) {
        return (place.x - getX()) * forwardX + (place.z - getZ()) * forwardZ < 0 ? -1 : 1;
    }

    /** Whether nothing is coupled at that end of it (1 the nose, -1 the tail). */
    private boolean endFree(ServerLevel level, int end) {
        UUID ahead = followed();
        if (ahead != null) {
            Entity it = level.getEntity(ahead);
            if (it == null || endAt(it.position()) == end)
                return false; // (one that is not here could be at either end)
        }
        for (RailTrainEntity other : level.getEntitiesOfClass(RailTrainEntity.class, getBoundingBox().inflate(REACH),
                train -> train != this && getUUID().equals(train.followed())))
            if (endAt(other.position()) == end)
                return false;
        return true;
    }

    /** The vehicle at the head of its train (itself, if it follows nothing); null where one of the chain is not here. */
    private @Nullable RailTrainEntity head(ServerLevel level) {
        RailTrainEntity at = this;
        for (int n = 0; n < CHAIN; n++) {
            UUID ahead = at.followed();
            if (ahead == null)
                return at;
            if (!(level.getEntity(ahead) instanceof RailTrainEntity next) || next == this)
                return null;
            at = next;
        }
        return null;
    }

    /** Whether it follows that one, itself or down a chain of couplings (taken as so where the chain cannot be read). */
    private boolean behind(ServerLevel level, RailTrainEntity that) {
        RailTrainEntity at = this;
        for (int n = 0; n < CHAIN; n++) {
            UUID ahead = at.followed();
            if (ahead == null)
                return false;
            if (ahead.equals(that.getUUID()))
                return true;
            if (!(level.getEntity(ahead) instanceof RailTrainEntity next))
                return false;
            at = next;
        }
        return true;
    }

    /**
     * Whether the track leads from the rail under this one to the rail under that one, in no more than so many
     * blocks of track (either way along it: round a corner, up a slope, and never across to the track beside).
     */
    private boolean trackLeadsTo(RailTrainEntity that, double reach) {
        Rail from = rail(), to = that.rail();
        if (from == null || to == null)
            return false;
        if (from.pos.equals(to.pos))
            return true;
        boolean was = edgeAhead; // (reading the track onward notes whether it ran out: this tick's own note is kept)
        try {
            return walkTo(from, to, reach);
        } finally {
            edgeAhead = was;
        }
    }

    private boolean walkTo(Rail from, Rail to, double reach) {
        for (int pass = 0; pass < 2; pass++) {
            boolean second = pass == 0;
            Rail at = from;
            double along = 0;
            for (int n = 0; n < FAR && along <= reach; n++) {
                Vec3i end = second ? at.endB : at.endA, other = second ? at.endA : at.endB;
                Rail next = onward(at, end, other);
                if (next == null)
                    break;
                if (next.pos.equals(to.pos))
                    return true;
                along += half(at) + half(next);
                second = outBySecond(next, end);
                at = next;
            }
        }
        return false;
    }

    /**
     * The vehicle this one could be coupled to: within the options' reach, the track leading to it, the end of
     * each that faces the other free, and not of this one's own train. Of several, one of a train with a driving
     * car at its head before a loose carriage, and then the nearest.
     */
    private @Nullable RailTrainEntity nearestEnd(ServerLevel level) {
        double reach = ServerOptions.trainCouplingReach();
        RailTrainEntity best = null;
        double least = Double.MAX_VALUE;
        for (RailTrainEntity other : level.getEntitiesOfClass(RailTrainEntity.class, getBoundingBox().inflate(reach),
                train -> train != this)) {
            double distance = other.position().distanceTo(position());
            if (distance > reach || distance < APART || !endFree(level, endAt(other.position()))
                    || !other.endFree(level, other.endAt(position())) || other.behind(level, this)
                    || !trackLeadsTo(other, reach))
                continue;
            RailTrainEntity head = other.head(level);
            double rank = distance + (head != null && head.kind.driven ? 0 : reach);
            if (rank < least) {
                least = rank;
                best = other;
            }
        }
        return best;
    }

    /**
     * Stood on a rail by a player (entity/RailTrainItem), its nose already pointed the way they look: it joins the
     * train whose free end it stands at, if there is one, and the player is told. It follows the vehicle already
     * there and faces the way that one does; but a driving car stood before a carriage that follows nothing
     * takes that carriage (and what follows it) as its train, its nose away from them.
     */
    public void placedBy(ServerLevel level, @Nullable Player player) {
        settle();
        RailTrainEntity other = nearestEnd(level);
        if (other == null)
            return;
        if (kind.driven && !other.kind.driven && other.followed() == null) {
            face(getX() - other.getX(), getZ() - other.getZ());
            settle();
            other.coupleTo(this);
            if (player != null)
                say(player, "coupled_ahead", other.getName());
            return;
        }
        face(other.forwardX, other.forwardZ);
        settle();
        coupleTo(other);
        if (player != null)
            say(player, "coupled", other.getName());
    }

    /** Lays its heading along the rail it stands on (as its first turn would). */
    private void settle() {
        Rail rail = rail();
        if (rail != null)
            follow(rail);
    }

    /**
     * Sneak and use, on the server: the couplings, and nothing else. (Owner, 2026-12-28: "uncouple and autoamic for
     * trains is same thing now...": on a driving car this used to switch the automatic mode, so unhitching the
     * engine sent the train off. The mode is the driver's alone now, on the jump key.) One that follows another
     * lets go of it, and what follows this one stays with it; the head of a train lets go of what follows it; one
     * coupled to nothing joins the nearest free end in reach.
     */
    private void sneakUsed(ServerLevel level, Player player) {
        if (followed() != null) {
            uncouple();
            say(player, "uncoupled");
            return;
        }
        boolean parted = false;
        for (RailTrainEntity behind : level.getEntitiesOfClass(RailTrainEntity.class, getBoundingBox().inflate(REACH),
                train -> train != this && getUUID().equals(train.followed()))) {
            behind.uncouple();
            parted = true;
        }
        if (parted) {
            say(player, "uncoupled");
            return;
        }
        RailTrainEntity other = nearestEnd(level);
        if (other == null) {
            say(player, "nothing_to_couple");
        } else if (kind.driven && !other.kind.driven && other.followed() == null) {
            other.coupleTo(this); // (an engine takes loose carriages as its train, and does not follow them)
            say(player, "coupled_ahead", other.getName());
        } else {
            setAutomatic(false); // (one that is pulled does not drive, nor set off by itself when it is let go)
            coupleTo(other);
            say(player, "coupled", other.getName());
        }
    }

    /** The coupling its tags name (a command may put the tag on or take it off: looked at now and then). */
    private void readCoupling() {
        tagsRead = true;
        UUID tagged = null;
        for (String tag : getTags()) {
            if (!tag.startsWith(COUPLE))
                continue;
            try {
                tagged = UUID.fromString(tag.substring(COUPLE.length()));
            } catch (IllegalArgumentException notAnId) {
                // a tag that names nothing couples it to nothing
            }
            break;
        }
        if (!Objects.equals(tagged, leaderId)) {
            leaderId = tagged;
            leader = null;
            leaderMissing = 0;
            gap = Double.NaN;
        }
    }

    /**
     * The vehicle it follows, if that is here. One that was destroyed, or has got too far off, is let go of. One
     * that is merely not loaded is waited for: a train parked across the edge of what is loaded keeps its
     * couplings, and only when the place the leader would be is loaded and it is still not there is it given up.
     */
    private @Nullable Entity leader(ServerLevel level) {
        if (!tagsRead || (tickCount & 15) == 0)
            readCoupling();
        if (leaderId == null)
            return null;
        if (leader != null && leader.isRemoved()) {
            Entity.RemovalReason why = leader.getRemovalReason();
            leader = null;
            if (why != null && why.shouldDestroy()) {
                uncouple();
                return null;
            }
        }
        if (leader == null) {
            if (leaderMissing % 10 == 0)
                leader = level.getEntity(leaderId);
            if (leader == null || leader == this) {
                leader = null;
                if (++leaderMissing > PATIENCE && leaderMissing % 20 == 0 && loaded(level, 1) && loaded(level, -1))
                    uncouple();
                return null;
            }
        }
        leaderMissing = 0;
        if (leader.distanceToSqr(this) > REACH * REACH) {
            uncouple();
            return null;
        }
        return leader;
    }

    /** Whether the place a coupling's length before it (1) or behind it (-1) is loaded, entities and all. */
    private boolean loaded(ServerLevel level, int side) {
        double length = ServerOptions.trainCouplingLength() * side;
        BlockPos place = BlockPos.containing(getX() + forwardX * length, getY(), getZ() + forwardZ * length);
        return level.isPositionEntityTicking(place) && level.areEntitiesLoaded(ChunkPos.asLong(place));
    }

    /**
     * People and animals on the line do not stop a train, as they would a minecart (whose box is solid to
     * anything that can be pushed): it goes through them. Other things on rails, and boats, it does run into.
     */
    @Override
    public boolean canCollideWith(Entity entity) {
        return !(entity instanceof LivingEntity) && super.canCollideWith(entity);
    }

    // ---- riders -----------------------------------------------------------------------------------------------------

    @Override
    public InteractionResult interact(Player player, InteractionHand hand) {
        InteractionResult result = super.interact(player, hand);
        if (result.consumesAction())
            return result;
        if (player.isSecondaryUseActive()) {
            // sneak and use: a coupling made or let go (the automatic mode is the driver's jump key)
            if (!(level() instanceof ServerLevel level))
                return InteractionResult.sidedSuccess(level().isClientSide());
            sneakUsed(level, player);
            return InteractionResult.CONSUME;
        }
        if (!canAddPassenger(player))
            return InteractionResult.PASS;
        if (level().isClientSide())
            return InteractionResult.sidedSuccess(level().isClientSide());
        return player.startRiding(this) ? InteractionResult.CONSUME : InteractionResult.PASS;
    }

    @Override
    protected boolean canAddPassenger(Entity passenger) {
        return getPassengers().size() < kind.seats.length;
    }

    /** 1.20.1: no attachment points on this line (entity/CarEntity has the sum of a player's height in a seat). */
    @Override
    protected void positionRider(Entity passenger, Entity.MoveFunction move) {
        if (!hasPassenger(passenger))
            return;
        Vec3 seat = seatOf(passenger);
        move.accept(passenger, getX() + seat.x, getY() + seat.y + passenger.getMyRidingOffset()
                - (passenger instanceof Player ? 0.25 : 0.0), getZ() + seat.z);
    }

    private Vec3 seatOf(Entity passenger) {
        // on a bench: so far ahead of the middle along the floor, so far to one side and so far up from
        // it, the floor tipping with a slope as the model does
        double[] seat = kind.seats[Mth.clamp(getPassengers().indexOf(passenger), 0, kind.seats.length - 1)];
        double ahead = seat[0], aside = seat[1];
        Vec3 forward = forward();
        int climb = climb();
        double flat = climb == 0 ? 1.0 : SLOPE, rise = climb * SLOPE;
        double along = ahead * flat - SEAT_HEIGHT * rise;
        return new Vec3(forward.x * along - forward.z * aside, ahead * rise + SEAT_HEIGHT * flat,
                forward.z * along + forward.x * aside);
    }

    /**
     * What a click takes for the train reaches past the box the game collides, to the saloon's side. That box is
     * kept a minecart's width (CyberEntities) so the train never stands in the platform beside its rail; the
     * saloon above the platform is wider.
     */
    @Override
    public float getPickRadius() {
        return kind.pickRadius;
    }

    /**
     * It is a good deal longer and wider than the box the game collides, and the mainline's roof is higher: not
     * dropped from view while its ends still show (a mainline carriage on a bend reaches 2.1 blocks from its middle).
     * (1.21.1: the client's renderer asks the entity for this.)
     */
    @Override
    public net.minecraft.world.phys.AABB getBoundingBoxForCulling() {
        return getBoundingBox().inflate(1.8, 1.0, 1.8);
    }

    // ---- in the hand ------------------------------------------------------------------------------------------------

    private Item item() {
        return CyberEntities.TRAIN_ITEMS.get(kind).get();
    }

    @Override
    protected Item getDropItem() {
        return item(); // broken, it drops itself and no minecart
    }

    @Override
    public ItemStack getPickResult() {
        return new ItemStack(item());
    }

    // ---- kept ---------------------------------------------------------------------------------------------------------

    @Override
    protected void addAdditionalSaveData(CompoundTag output) {
        super.addAdditionalSaveData(output);
        output.putDouble("ForwardX", forwardX);
        output.putDouble("ForwardZ", forwardZ);
        output.putBoolean(SEEN, true);
        output.putByte("DoorsOpen", entityData.get(DOORS)); // (so one that is loaded again stands as it stood)
        if (auto) {
            output.putBoolean("Automatic", true);
            output.putInt("AutomaticWay", way);
            output.putInt("AutomaticWait", dwell);
            output.putBoolean("AutomaticTurnBack", turnBack);
            output.putBoolean("AutomaticServed", served != null || servedHere);
        }
    }

    /** Kept with every vehicle the mod has saved: one read without it has never been in the mod's hands. */
    private static final String SEEN = "CyberSeen";

    /**
     * Its heading is kept as {@code ForwardX} and {@code ForwardZ}, the two CityWorld writes into a train it
     * parks; one with neither (summoned by hand) points the way its {@code Rotation} says.
     *
     * <p><b>Starting on automatic</b> (owner, 2026-12-28: "can we have then starting in stations in automatic
     * mode"; the server's option {@code trains.startAutomatic}). A train CityWorld parks is written into the chunk
     * as bare data: a heading, a place, its couplings, and nothing the game or this mod writes when it saves an
     * entity. So a driving car read with a heading, with none of the mod's own mark ({@code CyberSeen}), none of the
     * game's ({@code PortalCooldown}, which every saved entity has), no word about its mode ({@code Automatic})
     * and no coupling ahead of it is a parked train seen for the first time, and it starts in automatic mode: it
     * waits one station's wait where it stands, and sets off nose first. That is once: from its first save it
     * carries the mark and keeps whatever mode it is in. One a player stands from the item is not read from data
     * at all, and one saved by a build of the mod from before the mark has the game's.</p>
     */
    @Override
    protected void readAdditionalSaveData(CompoundTag input) {
        super.readAdditionalSaveData(input);
        double x = input.getDouble("ForwardX"), z = input.getDouble("ForwardZ");
        boolean headed = x * x + z * z >= 1.0E-6;
        if (!headed) {
            float yaw = getYRot() * Mth.DEG_TO_RAD; // (read before this)
            x = -Mth.sin(yaw);
            z = Mth.cos(yaw);
        }
        face(x, z);
        entityData.set(DOORS, input.getByte("DoorsOpen"));
        auto = input.getBoolean("Automatic");
        way = (input.contains("AutomaticWay") ? input.getInt("AutomaticWay") : 1) < 0 ? -1 : 1;
        dwell = Math.max(0, input.getInt("AutomaticWait"));
        turnBack = input.getBoolean("AutomaticTurnBack");
        servedHere = input.getBoolean("AutomaticServed");
        boolean parked = headed && !input.getBoolean(SEEN) && !input.contains("PortalCooldown")
                && !input.contains("Automatic");
        if (parked && kind.driven && ServerOptions.trainAutomatic() && ServerOptions.trainsStartAutomatic()
                && getTags().stream().noneMatch(tag -> tag.startsWith(COUPLE))) {
            auto = true;
            way = 1;
            dwell = ServerOptions.trainStationDwell();
            turnBack = false;
            servedHere = true; // (a stop it was parked over is the one it is waiting at)
        }
    }
}
