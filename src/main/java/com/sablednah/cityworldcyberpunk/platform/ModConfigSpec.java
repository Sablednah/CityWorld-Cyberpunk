package com.sablednah.cityworldcyberpunk.platform;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Deque;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.function.Predicate;
import java.util.function.Supplier;
import java.util.regex.Matcher;
import java.util.regex.Pattern;
import java.util.stream.Collectors;

import com.sablednah.cityworldcyberpunk.CyberpunkMod;

import net.fabricmc.loader.api.FabricLoader;

/**
 * A settings file. Fabric has none of its own, so this reads and writes the one NeoForge would: the same file
 * ({@code config/cityworld_cyberpunk-common.toml}, {@code -client.toml}), sections, keys, defaults, ranges and comments, in
 * the same shape, so a file carried from the one loader to the other is read as it is.
 *
 * <p>It is read as the game starts, and again when {@link #load} is called (CyberpunkMod and CyberpunkClient say when). It is
 * the small part of TOML those files are written in: {@code [section]} headers and {@code key = value} lines whose value
 * is {@code true}, {@code false}, a number or a list of names in quotes. A value that is missing or cannot be read takes its default, a number
 * outside its range is brought into it, and the file is then written again whole.</p>
 */
public final class ModConfigSpec {

    /** One line of the file: a section's head, or a setting. */
    private sealed interface Line permits Section, Value {
    }

    private record Section(String path, List<String> comment) implements Line {
    }

    /** One setting: where it is in the file, its default, and what was last read. */
    public abstract static sealed class Value<T> implements Supplier<T>, Line permits BooleanValue, DoubleValue, IntValue, ConfigValue {

        private final String section, key;
        private final List<String> comment;
        private final T unset;
        private volatile T value;

        private Value(String section, String key, List<String> comment, T unset) {
            this.section = section;
            this.key = key;
            this.comment = comment;
            this.unset = unset;
        }

        /** What was read. Before the file is read there is no answer, as on NeoForge: the callers have their own. */
        @Override
        public T get() {
            T read = value;
            if (read == null)
                throw new IllegalStateException("Cannot get config value before config is loaded.");
            return read;
        }

        public T getDefault() {
            return unset;
        }

        private String path() {
            return section.isEmpty() ? key : section + "." + key;
        }

        /** What a file's text stands for, or null where it is no such value. */
        abstract T parse(String text);

        /** That, brought into the range. */
        T bound(T value) {
            return value;
        }

        /** The value as the file has it. */
        String written() {
            return String.valueOf(value);
        }

        /** The line of the comment that says the default and the range, each with its own. */
        List<String> range() {
            return List.of();
        }

        /** Takes the file's text (null: it has none). False when the file is to be written again. */
        private boolean take(String text) {
            T read = text == null ? null : parse(text);
            if (read == null) {
                if (text != null)
                    CyberpunkMod.LOGGER.warn("{} = {} is not understood: using {}", path(), text, unset);
                value = unset;
                return false;
            }
            T bound = bound(read);
            if (!bound.equals(read))
                CyberpunkMod.LOGGER.warn("{} = {} is out of its range: using {}", path(), text, bound);
            value = bound;
            return bound.equals(read);
        }
    }

    public static final class BooleanValue extends Value<Boolean> {

        private BooleanValue(String section, String key, List<String> comment, boolean unset) {
            super(section, key, comment, unset);
        }

        @Override
        Boolean parse(String text) {
            return text.equals("true") ? Boolean.TRUE : text.equals("false") ? Boolean.FALSE : null;
        }
    }

    public static final class DoubleValue extends Value<Double> {

        private final double least, most;

        private DoubleValue(String section, String key, List<String> comment, double unset, double least, double most) {
            super(section, key, comment, unset);
            this.least = least;
            this.most = most;
        }

        @Override
        Double parse(String text) {
            try {
                double read = Double.parseDouble(text.replace("_", ""));
                return Double.isNaN(read) ? null : read;
            } catch (NumberFormatException e) {
                return null;
            }
        }

        @Override
        Double bound(Double value) {
            return Math.max(least, Math.min(most, value));
        }

        @Override
        List<String> range() {
            return List.of(" Default: " + getDefault(), " Range: " + least + " ~ " + most);
        }
    }

    public static final class IntValue extends Value<Integer> {

        private final int least, most;

        private IntValue(String section, String key, List<String> comment, int unset, int least, int most) {
            super(section, key, comment, unset);
            this.least = least;
            this.most = most;
        }

        @Override
        Integer parse(String text) {
            try {
                return (int) Math.max(Integer.MIN_VALUE, Math.min(Integer.MAX_VALUE, Double.parseDouble(text.replace("_", ""))));
            } catch (NumberFormatException e) {
                return null;
            }
        }

        @Override
        Integer bound(Integer value) {
            return Math.max(least, Math.min(most, value));
        }

        @Override
        List<String> range() {
            return List.of(" Default: " + getDefault(), " Range: " + least + " ~ " + most);
        }
    }

    /** A list of names. (The one kind of list there is: T is always {@code List<? extends String>}.) */
    public static final class ConfigValue<T> extends Value<T> {

        private static final Pattern NAME = Pattern.compile("\\s*(?:\"([^\"\\\\]*)\"|'([^']*)')\\s*(,|$)");
        private final Predicate<Object> valid;

        private ConfigValue(String section, String key, List<String> comment, T unset, Predicate<Object> valid) {
            super(section, key, comment, unset);
            this.valid = valid;
        }

        @Override
        @SuppressWarnings("unchecked")
        T parse(String text) {
            if (!text.startsWith("[") || !text.endsWith("]"))
                return null;
            String inside = text.substring(1, text.length() - 1).strip();
            List<String> names = new ArrayList<>();
            Matcher name = NAME.matcher(inside);
            int at = 0;
            for (; at < inside.length(); at = name.end()) {
                if (!name.find(at) || name.start() != at)
                    return null;
                names.add(name.group(1) != null ? name.group(1) : name.group(2));
            }
            return (T) List.copyOf(names);
        }

        /** Without the names that cannot be one. */
        @Override
        @SuppressWarnings("unchecked")
        T bound(T value) {
            return (T) ((List<String>) value).stream().filter(valid).toList();
        }

        @Override
        String written() {
            return ((List<?>) get()).stream().map(name -> '"' + name.toString() + '"').collect(Collectors.joining(", ", "[", "]"));
        }
    }

    /** The settings, said one after another in the order the file has them. */
    public static final class Builder {

        private final List<Line> lines = new ArrayList<>();
        private final Deque<String> sections = new ArrayDeque<>();
        private List<String> comment = List.of();

        public Builder comment(String... comment) {
            this.comment = List.of(comment);
            return this;
        }

        /** (The name of a setting on NeoForge's settings screen, which Fabric has none of.) */
        public Builder translation(String key) {
            return this;
        }

        private List<String> comment() {
            List<String> said = comment;
            comment = List.of();
            return said;
        }

        public Builder push(String section) {
            sections.addLast(section);
            lines.add(new Section(String.join(".", sections), comment()));
            return this;
        }

        public Builder pop() {
            sections.removeLast();
            return this;
        }

        public BooleanValue define(String key, boolean unset) {
            return add(new BooleanValue(String.join(".", sections), key, comment(), unset));
        }

        public DoubleValue defineInRange(String key, double unset, double least, double most) {
            return add(new DoubleValue(String.join(".", sections), key, comment(), unset, least, most));
        }

        public IntValue defineInRange(String key, int unset, int least, int most) {
            return add(new IntValue(String.join(".", sections), key, comment(), unset, least, most));
        }

        /** ({@code added} is what a settings screen puts in a new line of the list.) */
        public <T> ConfigValue<List<? extends T>> defineListAllowEmpty(String key, List<? extends T> unset, Supplier<T> added,
                Predicate<Object> valid) {
            return add(new ConfigValue<>(String.join(".", sections), key, comment(), unset, valid));
        }

        private <V extends Value<?>> V add(V value) {
            lines.add(value);
            return value;
        }

        public ModConfigSpec build() {
            return new ModConfigSpec(List.copyOf(lines));
        }
    }

    private final List<Line> lines;

    private ModConfigSpec(List<Line> lines) {
        this.lines = lines;
    }

    /** Reads {@code config/<name>}, and writes it where it is missing or something in it was. */
    public synchronized void load(String name) {
        Path file = FabricLoader.getInstance().getConfigDir().resolve(name);
        try {
            boolean whole = Files.exists(file);
            Map<String, String> read = whole ? read(Files.readAllLines(file, StandardCharsets.UTF_8)) : Map.of();
            for (Line line : lines)
                if (line instanceof Value<?> value)
                    whole &= value.take(read.get(value.path()));
            if (!whole) {
                Files.createDirectories(file.getParent());
                Files.writeString(file, write(), StandardCharsets.UTF_8);
            }
        } catch (IOException | RuntimeException e) {
            CyberpunkMod.LOGGER.error("Could not read or write {}: what is not read yet has its default", file, e);
            for (Line line : lines)
                if (line instanceof Value<?> value && value.value == null)
                    value.take(null);
        }
    }

    /** Each {@code section.key} of a file, and its value's text. */
    private static Map<String, String> read(List<String> lines) {
        Map<String, String> read = new LinkedHashMap<>();
        String section = "";
        String begun = ""; // (a list may go on over several lines)
        for (String each : lines) {
            // (none of the names in a list has a # in it, so whatever follows one is a comment)
            int hash = each.indexOf('#');
            String line = (begun + (hash < 0 ? each : each.substring(0, hash))).strip();
            begun = line.contains("=") && line.contains("[") && !line.endsWith("]") ? line + " " : "";
            if (!begun.isEmpty())
                continue;
            int is = line.indexOf('=');
            if (line.startsWith("[") && line.endsWith("]"))
                section = line.substring(1, line.length() - 1).strip() + ".";
            else if (is > 0)
                read.put(section + line.substring(0, is).strip(), line.substring(is + 1).strip());
        }
        return read;
    }

    private String write() {
        StringBuilder out = new StringBuilder();
        for (Line line : lines) {
            String path = line instanceof Section section ? section.path : ((Value<?>) line).section;
            String indent = "\t".repeat(path.isEmpty() ? 0 : path.split("\\.").length - (line instanceof Section ? 1 : 0));
            if (line instanceof Section section) {
                if (!out.isEmpty())
                    out.append('\n');
                section.comment.forEach(said -> out.append(indent).append('#').append(said).append('\n'));
                out.append(indent).append('[').append(path).append("]\n");
            } else if (line instanceof Value<?> value) {
                value.comment.forEach(said -> out.append(indent).append('#').append(said).append('\n'));
                value.range().forEach(said -> out.append(indent).append('#').append(said).append('\n'));
                out.append(indent).append(value.key).append(" = ").append(value.written()).append('\n');
            }
        }
        return out.toString();
    }
}
