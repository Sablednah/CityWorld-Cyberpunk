package com.sablednah.cityworldcyberpunk.entity;

import java.util.List;

import com.sablednah.cityworldcyberpunk.CyberEntities;

import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.tags.DamageTypeTags;
import net.minecraft.util.Mth;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityDimensions;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;

import com.sablednah.cityworldcyberpunk.traffic.Trip;

/**
 * A hover car (owner's brief: "maybe sci-fi vehicles in the streets, simple drivable ones, no fuel or anything like
 * that"). Use it to get in. It glides: its nose swings round after the driver's look, never at once; it gathers
 * speed slowly and keeps it when the driver lets go; and through a turn it carries on sideways for a moment
 * before it bites (owner, 2026-11-27: "a bit harder to control and more glidey (think f-zero drifting)"). It climbs
 * a kerb or a step by itself. A second player may ride beside the driver. Hit it to pick it up. It needs no fuel
 * and takes no harm.
 *
 * <p>CityWorld parks them through its vehicle registry (data/cityworld_cyberpunk/cityworld/vehicle/hover_car.json):
 * car parks and kerbs, in one of five paints and one of three designs.</p>
 */
public class HoverCarEntity extends Mob {

    public static final List<String> PAINTS = List.of("red", "white", "black", "blue", "yellow");
    /** Its designs (client/HoverCarModel, in this order): a car is one of them for good. */
    public static final List<String> DESIGNS = List.of("commuter", "executive", "outrider");
    private static final EntityDataAccessor<Integer> PAINT = SynchedEntityData.defineId(HoverCarEntity.class,
            EntityDataSerializers.INT);
    private static final EntityDataAccessor<Integer> DESIGN = SynchedEntityData.defineId(HoverCarEntity.class,
            EntityDataSerializers.INT);

    /**
     * Its steering wheel on the left: a car for a world that drives on the right. The models are drawn with the
     * wheel on the right, as in the UK (owner, 2026-12-04: "Cars are uk steering on right. can we mirror them for
     * USA and have them drive according to the left/right toggle in settings"); where traffic keeps right the car
     * is drawn mirrored and its driver sits on the other side. The server knows the world's side and tells the
     * client through this.
     */
    private static final EntityDataAccessor<Boolean> WHEEL_LEFT = SynchedEntityData.defineId(HoverCarEntity.class,
            EntityDataSerializers.BOOLEAN);

    public HoverCarEntity(EntityType<? extends HoverCarEntity> type, Level level) {
        super(type, level);
        setMaxUpStep(1.1F); // (1.20.1: a step height of its own, where the later lines give it an attribute)
        if (!level.isClientSide())
            setDesign(ownDesign());
    }

    @Override
    protected float getStandingEyeHeight(net.minecraft.world.entity.Pose pose, net.minecraft.world.entity.EntityDimensions size) {
        return 1.4F; // (1.20.1: the later lines' type builder says this, eyeHeight)
    }

    /**
     * The design a car has when nothing says: by what it is, so a car keeps it. That is every car CityWorld parks
     * (its vehicle file names a paint and no design), one from a spawn egg, and every car in a world from before
     * there were designs, which so come out a mix of the three.
     */
    private int ownDesign() {
        return Math.floorMod(getUUID().hashCode(), DESIGNS.size());
    }

    public static AttributeSupplier.Builder createAttributes() {
        return Mob.createMobAttributes().add(Attributes.MAX_HEALTH, 20.0).add(Attributes.MOVEMENT_SPEED, 0.42)
                .add(Attributes.KNOCKBACK_RESISTANCE, 1.0); // (its step height: setMaxUpStep, 1.20.1)
    }

    @Override
    protected void defineSynchedData() {
        super.defineSynchedData();
        entityData.define(PAINT, 0);
        entityData.define(DESIGN, 0);
        entityData.define(WHEEL_LEFT, true); // most worlds drive on the right: so until the server says
    }

    /** Whether its wheel, and so its driver, is on its left. */
    public boolean wheelLeft() {
        return entityData.get(WHEEL_LEFT);
    }

    /** Which of {@link #DESIGNS} it is. */
    public int design() {
        return Mth.clamp(entityData.get(DESIGN), 0, DESIGNS.size() - 1);
    }

    public void setDesign(int design) {
        entityData.set(DESIGN, Math.floorMod(design, DESIGNS.size()));
    }

    /** Which of {@link #PAINTS} it wears. */
    public int paint() {
        return Mth.clamp(entityData.get(PAINT), 0, PAINTS.size() - 1);
    }

    public void setPaint(int paint) {
        entityData.set(PAINT, Math.floorMod(paint, PAINTS.size()));
    }

    @Override
    public void addAdditionalSaveData(CompoundTag output) {
        super.addAdditionalSaveData(output);
        output.putString("Paint", PAINTS.get(paint()));
        output.putString("Design", DESIGNS.get(design()));
    }

    @Override
    public void readAdditionalSaveData(CompoundTag input) {
        super.readAdditionalSaveData(input);
        // (a key that is not there reads as "": no paint of that name, so the first; no design of that name, so its own)
        setPaint(Math.max(0, PAINTS.indexOf(input.getString("Paint"))));
        int design = DESIGNS.indexOf(input.getString("Design"));
        setDesign(design >= 0 ? design : ownDesign()); // (its own id is read before this)
    }

    // ---- driving: the way a saddled horse is ridden ----------------------------------------------------------

    @Override
    public LivingEntity getControllingPassenger() {
        return getFirstPassenger() instanceof Player player ? player : null;
    }

    /** A tick's push at full throttle, what a tick of gliding keeps of its speed, and of its sideways slide. */
    private static final double THRUST = 0.026, GLIDE = 0.97, GRIP = 0.9, TOP = 0.85, REVERSE = 0.3;
    /** How fast the nose follows the driver's look: a share of the angle left, at most this many degrees a tick. */
    private static final float SWING = 0.14F, SWING_MOST = 5.5F;

    @Override
    protected void tickRidden(Player driver, Vec3 input) {
        super.tickRidden(driver, input);
        float left = Mth.wrapDegrees(driver.getYRot() - getYRot());
        setRot(getYRot() + Mth.clamp(left * SWING, -SWING_MOST, SWING_MOST), 0);
        yBodyRot = yHeadRot = getYRot();
    }

    @Override
    public void travel(Vec3 input) {
        if (trip != null && !level().isClientSide()) {
            selfDrive();
            return;
        }
        if (!(getControllingPassenger() instanceof Player)) {
            super.travel(input);
            return;
        }
        // its speed, as so much along its nose and so much across it: the throttle adds to the first, the air takes
        // a little of both, and the second (a slide) dies quicker than the first
        float yaw = getYRot() * Mth.DEG_TO_RAD;
        double fx = -Mth.sin(yaw), fz = Mth.cos(yaw);
        Vec3 speed = getDeltaMovement();
        double along = speed.x * fx + speed.z * fz, across = speed.x * fz + speed.z * -fx;
        along = Mth.clamp((along + input.z * THRUST) * GLIDE, -REVERSE, TOP);
        across = (across + input.x * THRUST) * GRIP;
        setDeltaMovement(fx * along + fz * across, speed.y - 0.08, fz * along - fx * across);
        move(net.minecraft.world.entity.MoverType.SELF, getDeltaMovement());
        if (horizontalCollision)
            setDeltaMovement(getDeltaMovement().multiply(0.4, 1, 0.4)); // a wall takes most of it
    }

    @Override
    protected Vec3 getRiddenInput(Player driver, Vec3 input) {
        float forward = driver.zza;
        if (forward <= 0)
            forward *= 0.5F; // braking and reversing are gentler than the throttle
        return new Vec3(driver.xxa * 0.4F, 0, forward);
    }

    @Override
    protected float getRiddenSpeed(Player driver) {
        return (float) getAttributeValue(Attributes.MOVEMENT_SPEED);
    }

    @Override
    protected InteractionResult mobInteract(Player player, InteractionHand hand) {
        // A dye of one of the paints, used on the car, repaints it (owner, 2026-12-04: "dyes for changing colour";
        // the same five dyes repaint the item on a crafting grid). A dye that is no paint, or the paint it wears
        // already, is not used up, and the click gets in as any other does.
        ItemStack held = player.getItemInHand(hand);
        if (held.getItem() instanceof net.minecraft.world.item.DyeItem dye) {
            int paint = PAINTS.indexOf(dye.getDyeColor().getName());
            if (paint >= 0 && paint != paint()) {
                if (!level().isClientSide()) {
                    setPaint(paint);
                    if (!player.getAbilities().instabuild)
                        held.shrink(1); // (1.20.1)
                    playSound(net.minecraft.sounds.SoundEvents.DYE_USE, 1.0F, 1.0F);
                }
                return InteractionResult.sidedSuccess(level().isClientSide());
            }
        }
        if (player.isSecondaryUseActive() || getPassengers().size() >= 2)
            return InteractionResult.PASS;
        // Whoever gets in is turned to face the way the car does. The car steers to where its driver looks, so
        // boarding from the side swung it a quarter turn at once (owner, 2026-11-29: "the same view pivot when
        // entering a car so it doesn't spin 90deg on entering it").
        if (!level().isClientSide() && player.startRiding(this)
                && player instanceof net.minecraft.server.level.ServerPlayer rider)
            com.sablednah.cityworldcyberpunk.compat.Turn.face(rider, getYRot()); // the yaw set, the pitch as it is
        return InteractionResult.sidedSuccess(level().isClientSide());
    }

    @Override
    protected boolean canAddPassenger(Entity passenger) {
        return getPassengers().size() < 2;
    }

    // 1.20.1: no attachment points on this line; positionRider below puts the rider at this point, with the rider's own
    // riding offset (a player's is -0.35 here, where the later lines lower a player 0.6: so a player's seat is 0.25
    // lower in this method than on those lines, and sits at the same height)
    private Vec3 seatOf(Entity passenger) {
        // two seats abreast, the driver behind the wheel: on the left where the world drives on the right
        // (on the seats, inside: the model's are half a block either side of its middle and half a block back)
        float side = (getPassengers().indexOf(passenger) <= 0) == wheelLeft() ? 0.5F : -0.5F;
        // A player is set down by the game with their hips at the seat. A villager is not (the game stands one up
        // in whatever it rides), and is a head taller sitting: theirs is put so they sit as deep as the roof asks,
        // a little way into the cushion (client/SeatedVillagers bends their legs).
        double seat = passenger instanceof Player ? 0.25 : -0.27;
        return new Vec3(side, seat + hover(0), -0.5).yRot(-getYRot() * Mth.DEG_TO_RAD);
    }

    /** How far a rider who is not a player may turn their head from the way the car points. */
    private static final float GLANCE = 55.0F;

    /**
     * A villager aboard faces the way the car does. Left to themselves they turn to look at whoever is near, and
     * their body follows their head: one drove past riding backwards (owner, 2026-12-02: "they look at me so
     * riding backwards"). Their head may still turn to the side windows. As a boat holds its passengers.
     */
    @Override
    protected void positionRider(Entity passenger, Entity.MoveFunction move) {
        if (!hasPassenger(passenger))
            return;
        Vec3 seat = seatOf(passenger);
        move.accept(passenger, getX() + seat.x, getY() + seat.y + passenger.getMyRidingOffset(), getZ() + seat.z);
        if (passenger instanceof Player || !(passenger instanceof LivingEntity rider))
            return;
        rider.setYBodyRot(getYRot());
        rider.setYRot(getYRot());
        float off = Mth.wrapDegrees(rider.getYHeadRot() - getYRot());
        rider.setYHeadRot(getYRot() + Mth.clamp(off, -GLANCE, GLANCE));
    }

    // ---- traffic: a villager takes it for a drive ------------------------------------------------------------
    // (Owner, 2026-12-01: "can we have villagers decide to get in the hovercars and go for a drive ... and then
    // get out - so there's traffic in the city".) A car standing empty on a street now and then calls a villager
    // who is near, by day. They walk to it and get in; it follows the streets a little way (traffic/Trip), parks
    // at a kerb and lets them out on the pavement. A car in a car park's bay is called the same way, and a drive
    // may end in a bay (traffic/CarParks). All of it is the server's: the car is moved as any mob is, and
    // nothing of the trip is saved (a villager found aboard with no trip, after a restart, is let out).

    /** Ticks between a parked car's looks for a driver, and after a drive before it looks again. */
    private static final int LOOK_EVERY = 120, REST = 900;
    /** How far it calls a villager from, how near they must come to get in, and how long it waits for them. */
    private static final double CALL = 14, REACH = 2.8;
    private static final int PATIENCE = 400;
    /** Its speed along a street, through a corner and coming in to park (blocks a tick), and its turn (degrees a tick). */
    private static final double CRUISE = 0.30, CORNER = 0.14, CRAWL = 0.07;
    private static final float TURN = 7.0F;
    /** Ticks it will sit behind something before it gives the drive up. */
    private static final int GIVE_UP = 300;

    private com.sablednah.cityworldcyberpunk.traffic.Trip trip;
    private net.minecraft.world.entity.npc.Villager called;
    private int look = 200, waited, held, parked;

    private void traffic(ServerLevel level) {
        if (trip != null) {
            if (!(getFirstPassenger() instanceof net.minecraft.world.entity.npc.Villager))
                trip = null; // the driver is gone (or a player took the wheel): the drive is over
            return;
        }
        if (isVehicle()) {
            // a villager aboard and no drive (the world was reloaded mid-drive): out they get
            if (getFirstPassenger() instanceof net.minecraft.world.entity.npc.Villager rider && ++parked > 60) {
                rider.stopRiding();
                parked = 0;
            }
            return;
        }
        if (called != null) {
            if (!called.isAlive() || called.isPassenger() || called.isSleeping() || ++waited > PATIENCE
                    || called.distanceToSqr(this) > (CALL + 8) * (CALL + 8)) {
                called = null;
                look = LOOK_EVERY;
            } else if (called.distanceToSqr(this) <= REACH * REACH) {
                var drive = com.sablednah.cityworldcyberpunk.traffic.Trip.plan(level, this, random);
                var driver = called;
                called = null;
                look = REST;
                if (drive != null && driver.startRiding(this)) {
                    trip = drive;
                    held = 0;
                    stuck = 0;
                    pivoting = pulling = false;
                }
            } else if (waited % 10 == 0) {
                called.getBrain().setMemory(net.minecraft.world.entity.ai.memory.MemoryModuleType.WALK_TARGET,
                        new net.minecraft.world.entity.ai.memory.WalkTarget(position(), 0.6F, 1));
            }
            return;
        }
        if (--look > 0)
            return;
        look = LOOK_EVERY + random.nextInt(LOOK_EVERY);
        // by day and by night (owner, 2026-12-02: "any way we can let them use cars at night too?"): whoever is
        // up and about is called; a villager asleep is not
        if (!onGround()
                || com.sablednah.cityworldcyberpunk.traffic.Trip.plan(level, this, random) == null)
            return;
        var near = level.getEntitiesOfClass(net.minecraft.world.entity.npc.Villager.class,
                getBoundingBox().inflate(CALL, 4, CALL),
                v -> v.isAlive() && !v.isBaby() && !v.isPassenger() && !v.isSleeping() && !v.isTrading());
        if (near.isEmpty() || random.nextInt(2) != 0)
            return;
        called = near.get(random.nextInt(near.size()));
        waited = 0;
    }

    /** Its speed in a car park and tail first, and how fast it turns on the spot (degrees a tick). */
    private static final double WALK = 0.12, REVERSE_AT = 0.08;
    private static final float PIVOT = 5.0F;
    /** Ticks it may make no headway, with nothing seen in its way, before the drive is given up. */
    private static final int STUCK = 100;

    private boolean pivoting, pulling;
    private int stuck;

    /**
     * A tick of a drive: steer for the next stop, keep to a speed, stop for what is in the way, park at the end.
     * On a street it steers as it goes. In a car park it goes at a walk, and where it is not pointing at its next
     * stop it turns on the spot first, as a thing that hovers can; out of a bay whose nose is to the kerb it goes
     * tail first. On a multi-storey's ramps, where a lane is too narrow to turn in, it comes across to a lane's
     * line sideways and turns about on the flat between the lanes (traffic/Decks).
     */
    private void selfDrive() {
        if (passing > 0)
            passing--;
        var stop = trip.target();
        if (stop.how() == Trip.TURN) {
            turnToFace(stop.at());
            return;
        }
        Vec3 target = stop.at();
        double dx = target.x - getX(), dz = target.z - getZ(), far = Math.sqrt(dx * dx + dz * dz);
        // a stop on a street is rounded off; one in a car park is come to, for what follows is a turn on the spot;
        // one come to sideways, on a ramp lane's line, more nearly still
        if (!trip.last() && far < (stop.how() == Trip.DRIVE ? 2.4 : stop.how() == Trip.SLOW ? 0.6
                : stop.how() == Trip.SLIDE ? 0.12 : 0.3)) {
            trip.next++;
            pivoting = false;
            stop = trip.target();
            if (stop.how() == Trip.TURN)
                return; // next tick
            target = stop.at();
            dx = target.x - getX();
            dz = target.z - getZ();
            far = Math.sqrt(dx * dx + dz * dz);
        }
        int how = stop.how();
        if (how == Trip.SLIDE) {
            slideTo(dx, dz, far);
            return;
        }
        boolean parking = trip.last();
        if (parking && far < (how == Trip.DRIVE ? 0.45 : 0.2)) {
            // parked: square to the street or the bay, and the driver out beside it
            setDeltaMovement(0, getDeltaMovement().y, 0);
            setRot(trip.parkedYaw, 0);
            yBodyRot = yHeadRot = getYRot();
            if (++parked > 20) {
                if (getFirstPassenger() instanceof net.minecraft.world.entity.npc.Villager rider) {
                    rider.stopRiding();
                    rider.teleportTo(getX() + trip.outX, getY() + 0.6, getZ() + trip.outZ);
                }
                trip = null;
                pulling = false;
                parked = 0;
                look = REST + random.nextInt(REST);
            }
            move(net.minecraft.world.entity.MoverType.SELF, getDeltaMovement());
            return;
        }
        parked = 0;
        boolean back = how == Trip.BACK;
        float want = (float) (Mth.atan2(-dx, dz) * Mth.RAD_TO_DEG) + (back ? 180 : 0);
        float off = Mth.wrapDegrees(want - getYRot());
        if (how == Trip.DRIVE || how == Trip.SLOW)
            pivoting = false;
        else if (Math.abs(off) > 25)
            pivoting = true;
        else if (Math.abs(off) < 3)
            pivoting = false;
        float turn = pivoting ? PIVOT : TURN;
        setRot(getYRot() + Mth.clamp(off, -turn, turn), 0);
        yBodyRot = yHeadRot = getYRot();
        // something in the way ahead (a car, a person), or behind when it is backing: wait for it
        float yaw = getYRot() * Mth.DEG_TO_RAD;
        double fx = -Mth.sin(yaw), fz = Mth.cos(yaw);
        boolean blocked = false;
        if (!pivoting && (tickCount % 4 == 0 || held > 0)) {
            // on a street it looks a car's length on; in a car park further, but never past the bay it is going into
            double near = how == Trip.DRIVE ? 1.8 : 1.3, reach = how == Trip.DRIVE ? 3.6 : Math.min(4.2, far + 1.2);
            double sign = back ? -1 : 1, mid = sign * (near + reach) / 2, half = Math.max(0.1, (reach - near) / 2);
            double px = getX() + fx * mid, pz = getZ() + fz * mid;
            double hx = Math.abs(fx) * half + Math.abs(fz) * 0.9, hz = Math.abs(fz) * half + Math.abs(fx) * 0.9;
            var ahead = new net.minecraft.world.phys.AABB(px - hx, getY(), pz - hz, px + hx, getY() + 1.6, pz + hz);
            boolean past = passesCars(how);
            var inWay = level().getEntities(this, ahead, e -> e.isPickable() && !hasPassenger(e) && !(past && e instanceof HoverCarEntity));
            blocked = !inWay.isEmpty();
            if (blocked && held > 30 && held % 20 == 0)
                nudge(inWay, fx, fz);
        }
        held = blocked ? held + 1 : 0;
        if (parking && !pulling && held > 60) {
            // someone is parked where it meant to: it drives on to somewhere else
            var onward = com.sablednah.cityworldcyberpunk.traffic.Trip.plan((ServerLevel) level(), this, random);
            if (onward != null) {
                if (how == Trip.DRIVE)
                    onward.fromKerb(position(), getYRot()); // it is half way in to the kerb, behind what took its place
                trip = onward;
                held = 0;
                pivoting = false;
                return;
            }
        }
        // (held at the place it meant to park, with no other drive to be had: it does not sit out the full wait)
        if (held > GIVE_UP || stuck > STUCK || parking && !pulling && held > 120
                || !((ServerLevel) level()).isPositionEntityTicking(net.minecraft.core.BlockPos.containing(target))) {
            // it cannot get on (or the street ahead is not loaded): the drive ends here, at the kerb if there is
            // one beside it, so it is not left in its lane for the next car to wait behind
            Trip aside = pulling ? null : Trip.pullOver((ServerLevel) level(), this);
            held = stuck = 0;
            pivoting = false;
            if (aside != null) {
                trip = aside;
                pulling = true;
                return;
            }
            if (getFirstPassenger() instanceof net.minecraft.world.entity.npc.Villager rider)
                rider.stopRiding();
            trip = null;
            pulling = false;
            look = REST;
            return;
        }
        double speed = blocked || pivoting ? 0
                : back ? -REVERSE_AT
                : how == Trip.CREEP ? (parking && far < 1.5 ? CRAWL : WALK)
                : how == Trip.SLOW ? (far < 3 ? WALK : CORNER)
                : parking ? (far < 5 ? CRAWL : CORNER) : Math.abs(off) > 22 ? CORNER : CRUISE;
        Vec3 now = getDeltaMovement();
        double along = now.x * fx + now.z * fz, across = now.x * fz + now.z * -fx;
        along = Mth.clamp((along + Mth.clamp(speed - along, -THRUST * 1.5, THRUST)) * GLIDE, -0.12, TOP);
        if (speed == 0 && Math.abs(along) < 0.02)
            along = 0;
        across *= 0.6; // it does not slide as a player's does: it is going slowly, and keeps its lane
        double wasX = getX(), wasZ = getZ();
        setDeltaMovement(fx * along + fz * across, now.y - 0.08, fz * along - fx * across);
        move(net.minecraft.world.entity.MoverType.SELF, getDeltaMovement());
        // up against something that is no car and no person (a thing built in its way since the street was laid)
        double moved = Math.abs(getX() - wasX) + Math.abs(getZ() - wasZ);
        stuck = speed != 0 && moved < 0.004 ? stuck + 1 : 0;
    }

    /** Ticks a car in a car park waits for another car before it goes on past it. */
    private static final int WAIT_FOR_CAR = 100;
    private int passing;

    /**
     * In a car park, a car that has waited five seconds for another car goes on as if it were not there. An aisle
     * and a ramp are one car wide and go both ways: two cars nose to nose wait for each other for ever, and a car
     * left standing in an aisle stops every car behind it. Cars do not knock into each other, so the one passes
     * through the other, which is seen for a moment and is better than a car park that has seized up. On a street
     * it never does this: there it waits, and at last pulls over. Once it has begun to pass it goes on passing
     * for three seconds, or it would stop again half way through.
     */
    private boolean passesCars(int how) {
        if (how == Trip.DRIVE || how == Trip.SLOW)
            return false;
        if (held > WAIT_FOR_CAR)
            passing = 60;
        return passing > 0;
    }

    /**
     * Whoever stands in its way and is no car is edged aside, a nudge a second, after a moment's wait: a villager
     * loitering in a car park's aisle does not move for a car, and kept one in its bay until its drive was given
     * up, three times running (dev client, 2026-12-02). Away from the car and to the side: to the side alone left
     * one standing in a bay's mouth, between the pillars, where there is no side to go to (2026-12-03). Never a
     * player.
     */
    private void nudge(List<Entity> inWay, double fx, double fz) {
        for (Entity e : inWay)
            if (e instanceof LivingEntity && !(e instanceof Player) && !(e instanceof HoverCarEntity) && !e.isPassenger()) {
                double ax = e.getX() - getX(), az = e.getZ() - getZ(), far = Math.max(0.1, Math.sqrt(ax * ax + az * az));
                double side = ax * fz - az * fx >= 0 ? 1 : -1;
                e.push(ax / far * 0.25 + fz * side * 0.3, 0.08, az / far * 0.25 - fx * side * 0.3);
            }
    }

    /** A tick of turning on the spot to face a place: no way on it, and on to the next stop once it does. */
    private void turnToFace(Vec3 place) {
        float want = (float) (Mth.atan2(-(place.x - getX()), place.z - getZ()) * Mth.RAD_TO_DEG);
        float off = Mth.wrapDegrees(want - getYRot());
        setRot(getYRot() + Mth.clamp(off, -PIVOT, PIVOT), 0);
        yBodyRot = yHeadRot = getYRot();
        Vec3 now = getDeltaMovement();
        setDeltaMovement(now.x * 0.5, now.y - 0.08, now.z * 0.5);
        move(net.minecraft.world.entity.MoverType.SELF, getDeltaMovement());
        held = stuck = 0;
        if (Math.abs(off) < 1.5F && !trip.last())
            trip.next++;
    }

    /**
     * A tick of going to a stop without turning: sideways on to a ramp lane's line, or along the flat at its end.
     * It waits for whatever is in the way it is going, as it does driving.
     */
    private void slideTo(double dx, double dz, double far) {
        parked = 0;
        pivoting = false;
        double ux = dx / Math.max(far, 1.0E-4), uz = dz / Math.max(far, 1.0E-4);
        boolean blocked = false;
        if (tickCount % 4 == 0 || held > 0) {
            // the car is as long as it points and as wide across: so much of it leads, whichever way it goes
            float yaw = getYRot() * Mth.DEG_TO_RAD;
            double lead = 1.2 + Math.abs(ux * -Mth.sin(yaw) + uz * Mth.cos(yaw)), reach = Math.min(lead + 2.2, lead + far + 0.4);
            double mid = (lead + reach) / 2, half = Math.max(0.1, (reach - lead) / 2);
            double px = getX() + ux * mid, pz = getZ() + uz * mid;
            double hx = Math.abs(ux) * half + Math.abs(uz) * 1.0, hz = Math.abs(uz) * half + Math.abs(ux) * 1.0;
            boolean past = passesCars(Trip.SLIDE);
            var inWay = level().getEntities(this, new net.minecraft.world.phys.AABB(px - hx, getY(), pz - hz, px + hx,
                    getY() + 1.6, pz + hz), e -> e.isPickable() && !hasPassenger(e) && !(past && e instanceof HoverCarEntity));
            blocked = !inWay.isEmpty();
            if (blocked && held > 30 && held % 20 == 0)
                nudge(inWay, ux, uz);
        }
        held = blocked ? held + 1 : 0;
        if (held > GIVE_UP || stuck > STUCK) {
            if (getFirstPassenger() instanceof net.minecraft.world.entity.npc.Villager rider)
                rider.stopRiding();
            trip = null;
            pulling = false;
            held = stuck = 0;
            look = REST;
            return;
        }
        double speed = blocked ? 0 : Math.min(CRAWL + 0.03, Math.max(0.03, far * 0.3));
        Vec3 now = getDeltaMovement();
        double vx = now.x + Mth.clamp(ux * speed - now.x, -0.03, 0.03), vz = now.z + Mth.clamp(uz * speed - now.z, -0.03, 0.03);
        double wasX = getX(), wasZ = getZ();
        setDeltaMovement(vx, now.y - 0.08, vz);
        move(net.minecraft.world.entity.MoverType.SELF, getDeltaMovement());
        stuck = speed != 0 && Math.abs(getX() - wasX) + Math.abs(getZ() - wasZ) < 0.002 ? stuck + 1 : 0;
    }

    // ---- hovering ----------------------------------------------------------------------------------------------
    // With someone aboard it lifts off the ground and bobs, and its nose dips as it gathers speed and lifts as it
    // loses it (owner, 2026-11-30: "when a hover car is occupied can it hover, like 4 or 5 pixels off the ground,
    // a very gentle bob ... pitch forward when accelerating and back when slowing"). Only how it is drawn and where
    // its riders sit: the box it collides with stays on the ground. Worked out each tick on both sides from where
    // the car is, so every player sees the same.

    /** How high it rides when manned (4.5 pixels), how far the bob goes each way, and a tick's share of the rest. */
    private static final float HOVER = 4.5F / 16, BOB = 0.6F / 16, RISE = 0.12F;
    /** Degrees of pitch for a block a tick of speed gained in a tick, the most it pitches, and how fast it follows. */
    private static final float PITCH = 200.0F, PITCH_MOST = 6.0F, PITCH_EASE = 0.2F;
    /**
     * A tick's share of the way its smoothed speed goes to its speed: where the car is moved on this side (its
     * driver's own game, or the server), and where it is only watched and its place comes in eased steps.
     */
    private static final float PACE_EASE = 0.3F, PACE_EASE_SEEN = 0.08F;

    private float lift, liftO, tilt, tiltO;
    private double alongO, pace, paceO;

    @Override
    public void tick() {
        super.tick();
        // The car is drawn the way its body points, and a client is not told that: it works it out, and for a mob
        // with a mob aboard that stands still it does not (a car turning on the spot in a car park showed no turn,
        // then jumped round as it moved off). It is a machine: its body points where it does.
        yBodyRot = yHeadRot = getYRot();
        if (level() instanceof ServerLevel server) {
            // which side its wheel is on, by the side this world drives on (asked once a level; told to clients
            // only when it differs)
            if ((tickCount & 63) == 1) {
                boolean left = !com.sablednah.cityworldcyberpunk.traffic.CityRoads.drivesOnLeft(server);
                if (wheelLeft() != left)
                    entityData.set(WHEEL_LEFT, left);
            }
            traffic(server);
        }
        liftO = lift;
        tiltO = tilt;
        boolean manned = isVehicle();
        lift += ((manned ? HOVER : 0) - lift) * RISE;
        if (lift < 0.001F)
            lift = 0;
        float yaw = getYRot() * Mth.DEG_TO_RAD;
        double along = (getX() - xo) * -Mth.sin(yaw) + (getZ() - zo) * Mth.cos(yaw);
        // Its pitch follows its speed's change, and on a client that watches a car driven by the server its speed
        // tick to tick is uneven (its place comes in steps and is eased between them): taken raw, the nose nodded
        // all the way down a straight street (owner, 2026-12-02: "car movement is a bit juddery"). The speed is
        // smoothed first, so a real gathering or losing of speed still tips it and the unevenness does not.
        paceO = pace;
        pace += (along - pace) * (isControlledByLocalInstance() ? PACE_EASE : PACE_EASE_SEEN);
        float want = manned ? Mth.clamp((float) ((pace - paceO) * PITCH), -PITCH_MOST, PITCH_MOST) : 0;
        alongO = along;
        tilt += (want - tilt) * PITCH_EASE;
    }

    /** How far off the ground it is drawn, bob and all. */
    public float hover(float partialTick) {
        float up = Mth.lerp(partialTick, liftO, lift);
        return up + Mth.sin((tickCount + partialTick) * 0.09F) * BOB * (up / HOVER);
    }

    /** Its pitch in degrees, nose down as it speeds up. */
    public float tilt(float partialTick) {
        return Mth.lerp(partialTick, tiltO, tilt);
    }

    // ---- a thing, not a creature -------------------------------------------------------------------------------

    @Override
    public boolean hurt(DamageSource source, float amount) {
        if (level().isClientSide()) // 1.21.1: a blow is asked of both sides on this line; it is the server's to answer
            return false;
        if (source.is(DamageTypeTags.BYPASSES_INVULNERABILITY))
            return super.hurt(source, amount);
        if (source.getEntity() instanceof Player player && source.getDirectEntity() == player) {
            // hit by hand: picked up, as a boat is
            ejectPassengers();
            if (!player.getAbilities().instabuild)
                spawnAtLocation(HoverCarItem.stack(design(), paint()));
            discard();
            return true;
        }
        return false;
    }

    @Override
    public ItemStack getPickResult() {
        return HoverCarItem.stack(design(), paint());
    }

    @Override
    public boolean causeFallDamage(float distance, float multiplier, DamageSource source) {
        return false;
    }

    @Override
    public boolean removeWhenFarAway(double distance) {
        return false;
    }

    @Override
    public boolean isPushable() {
        return false;
    }

    @Override
    public boolean canBeAffected(net.minecraft.world.effect.MobEffectInstance effect) {
        return false;
    }

    /** 1.20.1: said in the class (later lines read it from the type or a tag): a car on a river's bed is not drowned by it. */
    @Override
    public boolean canBreatheUnderwater() {
        return true;
    }

    @Override
    public boolean fireImmune() {
        return true;
    }
}
