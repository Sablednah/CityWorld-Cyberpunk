package com.sablednah.cityworldcyberpunk.platform;

import java.util.EnumMap;
import java.util.Map;
import java.util.function.Consumer;

import com.sablednah.cityworldcyberpunk.platform.client.IClientFluidTypeExtensions;

import net.minecraft.sounds.SoundEvent;

/**
 * What a liquid of the mod is like. Fabric has no such thing. What Forge does by it is done here by the mixins that
 * ask {@link Swimming}, and for ONE kind of liquid, the kind the mod has: a body swims in it and is carried by its
 * stream, nothing drowns in it, it breaks a fall and puts out a fire, a boat floats on it, and two sources of it make no
 * third. A liquid that is said to be anything else stops the game at its start, and is not quietly treated as that kind.
 */
public class FluidType {

    private final Properties properties;

    public FluidType(Properties properties) {
        if (!properties.neverDrowns || !properties.breaksFalls || !properties.putsOutFire || !properties.floatsBoats)
            throw new IllegalArgumentException("A kind of liquid that is not carried over to Fabric (platform/FluidType)");
        this.properties = properties;
    }

    /** How it looks, said to whoever asks: asked on a client only (platform/client/FluidLooks). */
    public void initializeClient(Consumer<IClientFluidTypeExtensions> looks) {
    }

    public String getDescriptionId() {
        return properties.descriptionId;
    }

    /** How thick it is: water is 1000. For other mods' pipes and tanks; its flow is Chemicals' own business. */
    public int getViscosity() {
        return properties.viscosity;
    }

    public int getDensity() {
        return properties.density;
    }

    public SoundEvent getSound(SoundActions action) {
        return properties.sounds.get(action);
    }

    public static final class Properties {

        private String descriptionId;
        private boolean neverDrowns, breaksFalls, putsOutFire, floatsBoats;
        private int density = 1000, viscosity = 1000;
        private final Map<SoundActions, SoundEvent> sounds = new EnumMap<>(SoundActions.class);

        private Properties() {
        }

        public static Properties create() {
            return new Properties();
        }

        public Properties descriptionId(String id) {
            descriptionId = id;
            return this;
        }

        public Properties canDrown(boolean can) {
            neverDrowns = !can;
            return this;
        }

        /** How much of a fall is left once in it, a tick. */
        public Properties fallDistanceModifier(float share) {
            breaksFalls = share == 0;
            return this;
        }

        /** (How bright it is in a bucket drawn by NeoForge's own bucket model, which nothing here uses: the block has its own light.) */
        public Properties lightLevel(int level) {
            return this;
        }

        public Properties canExtinguish(boolean can) {
            putsOutFire = can;
            return this;
        }

        public Properties canConvertToSource(boolean can) {
            if (can)
                throw new IllegalArgumentException("Two sources making a third is not carried over to Fabric");
            return this;
        }

        public Properties supportsBoating(boolean does) {
            floatsBoats = does;
            return this;
        }

        public Properties density(int density) {
            this.density = density;
            return this;
        }

        public Properties viscosity(int viscosity) {
            this.viscosity = viscosity;
            return this;
        }

        public Properties sound(SoundActions action, SoundEvent sound) {
            sounds.put(action, sound);
            return this;
        }
    }
}
