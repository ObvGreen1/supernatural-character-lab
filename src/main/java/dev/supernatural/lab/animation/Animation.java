package dev.supernatural.lab.animation;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonPrimitive;
import dev.supernatural.lab.model.Model;
import org.joml.Vector3f;

import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;

/** A named, sampled keyframe animation. Evaluation is pure and independent of rendering. */
public final class Animation {
    public static final List<String> CHANNELS = List.of("rotation", "position", "scale");

    public record Key(float time, Vector3f value, String interpolation) {}
    public static final class Track {
        private final Map<String, List<Key>> channels = new LinkedHashMap<>();

        public List<Key> channel(String name) {
            return channels.get(name);
        }

        public boolean hasChannel(String name) {
            return channels.containsKey(name);
        }
    }

    private final String name;
    private final float length;
    private final boolean loop;
    private final float speed;
    private final Map<String, Track> tracks;

    private Animation(String name, float length, boolean loop, float speed, Map<String, Track> tracks) {
        this.name = name;
        this.length = length;
        this.loop = loop;
        this.speed = speed;
        this.tracks = tracks;
    }

    public String name() {
        return name;
    }

    public float length() {
        return length;
    }

    public boolean loop() {
        return loop;
    }

    public float speed() {
        return speed;
    }

    public Map<String, Track> tracks() {
        return tracks;
    }

    /**
     * Parses the historical asset.json format ({@code [[seconds, x, y, z], ...]}) as well as
     * track objects ({@code {"interpolation":"step","keys":[...]}}) and keyframe objects
     * ({@code {"time":0,"value":[0,0,0],"interpolation":"linear"}}).
     */
    public static Animation parse(String name, JsonObject json) {
        if (json == null) throw new IllegalArgumentException("animation " + name + " must be an object");
        float length = json.has("length") ? finiteFloat(json.get("length"), "length", name) : -1;
        boolean loop = true;
        if (json.has("loop")) {
            JsonElement e = json.get("loop");
            if (e.isJsonPrimitive() && e.getAsJsonPrimitive().isBoolean()) loop = e.getAsBoolean();
            else if (e.isJsonPrimitive() && e.getAsJsonPrimitive().isString()) {
                String mode = e.getAsString().toLowerCase(Locale.ROOT);
                if (mode.equals("once") || mode.equals("hold") || mode.equals("false")) loop = false;
                else if (mode.equals("loop") || mode.equals("true")) loop = true;
                else throw new IllegalArgumentException("animation " + name + " has invalid loop mode " + mode);
            } else throw new IllegalArgumentException("animation " + name + " loop must be a boolean or mode");
        }
        float speed = json.has("speed") ? finiteFloat(json.get("speed"), "speed", name) : 1;
        if (!(speed > 0)) throw new IllegalArgumentException("animation " + name + " speed must be above 0");
        if (!json.has("tracks") || !json.get("tracks").isJsonObject()) {
            throw new IllegalArgumentException("animation " + name + " has no tracks object");
        }
        String defaultInterpolation = interpolation(json, "linear", name, "default");
        Map<String, Track> tracks = new LinkedHashMap<>();
        float maxTime = 0;
        for (var componentEntry : json.getAsJsonObject("tracks").entrySet()) {
            String component = componentEntry.getKey();
            if (!componentEntry.getValue().isJsonObject()) {
                throw new IllegalArgumentException("animation " + name + " track " + component + " must be an object");
            }
            Track track = new Track();
            for (var channelEntry : componentEntry.getValue().getAsJsonObject().entrySet()) {
                String channel = channelEntry.getKey();
                if (!CHANNELS.contains(channel)) {
                    throw new IllegalArgumentException("animation " + name + " track " + component
                            + " has unknown channel " + channel + " (expected rotation, position or scale)");
                }
                String trackInterpolation = defaultInterpolation;
                JsonArray keys;
                JsonElement value = channelEntry.getValue();
                if (value.isJsonObject()) {
                    JsonObject trackObject = value.getAsJsonObject();
                    trackInterpolation = interpolation(trackObject, "interpolation", name, component + "." + channel);
                    if (!trackObject.has("keys") || !trackObject.get("keys").isJsonArray()) {
                        throw new IllegalArgumentException("animation " + name + " channel " + component + "."
                                + channel + " has no keys array");
                    }
                    keys = trackObject.getAsJsonArray("keys");
                } else if (value.isJsonArray()) {
                    keys = value.getAsJsonArray();
                } else {
                    throw new IllegalArgumentException("animation " + name + " channel " + component + "."
                            + channel + " must be an array or object");
                }
                List<Key> parsed = new ArrayList<>();
                for (JsonElement keyElement : keys) {
                    Key key = parseKey(keyElement, trackInterpolation, channel, name + " " + component);
                    if (key.time() < 0) throw new IllegalArgumentException("animation " + name
                            + " track " + component + "." + channel + " has a negative key time");
                    maxTime = Math.max(maxTime, key.time());
                    parsed.add(key);
                }
                if (parsed.isEmpty()) {
                    throw new IllegalArgumentException("animation " + name + " channel " + component + "."
                            + channel + " has no keyframes");
                }
                parsed.sort((a, b) -> Float.compare(a.time(), b.time()));
                track.channels.put(channel, List.copyOf(parsed));
            }
            if (track.channels.isEmpty()) {
                throw new IllegalArgumentException("animation " + name + " track " + component + " has no channels");
            }
            tracks.put(component, track);
        }
        if (tracks.isEmpty()) throw new IllegalArgumentException("animation " + name + " has no tracks");
        if (length <= 0) length = maxTime;
        if (!(length > 0)) throw new IllegalArgumentException("animation " + name + " length must be above 0");
        return new Animation(name, length, loop, speed, Map.copyOf(tracks));
    }

    private static Key parseKey(JsonElement e, String fallbackInterpolation, String channel, String where) {
        if (e == null) throw new IllegalArgumentException("animation " + where + " has a null keyframe");
        float time;
        JsonElement value;
        String interpolation = fallbackInterpolation;
        try {
            if (e.isJsonArray()) {
                JsonArray a = e.getAsJsonArray();
                if (a.size() != 4) throw new IllegalArgumentException("keyframe array must be [time, x, y, z]");
                time = finiteFloat(a.get(0), "key time", where);
                value = a;
                return new Key(time, vec3(value, 1, where + " " + channel), interpolation);
            }
            if (e.isJsonObject()) {
                JsonObject o = e.getAsJsonObject();
                time = finiteFloat(o.get("time"), "key time", where);
                if (!o.has("value")) throw new IllegalArgumentException("missing value");
                value = o.get("value");
                if (o.has("interpolation")) interpolation = interpolation(o, "interpolation", null, where);
                return new Key(time, vec3(value, 0, where + " " + channel), interpolation);
            }
        } catch (IllegalArgumentException known) {
            throw known;
        } catch (RuntimeException bad) {
            throw new IllegalArgumentException("animation " + where + " has an invalid keyframe: " + bad.getMessage(), bad);
        }
        throw new IllegalArgumentException("animation " + where + " has an invalid keyframe");
    }

    private static Vector3f vec3(JsonElement e, int offset, String where) {
        if (!e.isJsonArray()) throw new IllegalArgumentException("animation " + where + " value must be [x, y, z]");
        JsonArray a = e.getAsJsonArray();
        if (a.size() < offset + 3) throw new IllegalArgumentException("animation " + where + " value must be [x, y, z]");
        float x = finiteFloat(a.get(offset), "x", where);
        float y = finiteFloat(a.get(offset + 1), "y", where);
        float z = finiteFloat(a.get(offset + 2), "z", where);
        return new Vector3f(x, y, z);
    }

    private static float finiteFloat(JsonElement e, String what, String where) {
        if (e == null) throw new IllegalArgumentException("animation " + where + " is missing " + what);
        float v;
        try {
            v = e.getAsFloat();
        } catch (RuntimeException bad) {
            throw new IllegalArgumentException("animation " + where + " " + what + " must be a number");
        }
        if (!Float.isFinite(v)) throw new IllegalArgumentException("animation " + where + " " + what + " must be finite");
        return v;
    }

    private static String interpolation(JsonObject o, String key, String animation, String where) {
        String value = "linear";
        if (o.has(key)) {
            JsonElement e = o.get(key);
            if (!e.isJsonPrimitive() || !e.getAsJsonPrimitive().isString()) {
                throw new IllegalArgumentException("animation " + (animation == null ? where : animation)
                        + " interpolation must be a string");
            }
            value = e.getAsString().toLowerCase(Locale.ROOT);
        }
        return normaliseInterpolation(value, animation == null ? where : animation);
    }

    public static String normaliseInterpolation(String value, String where) {
        return switch (value) {
            case "linear", "step", "smooth", "ease" -> value.equals("ease") ? "smooth" : value;
            default -> throw new IllegalArgumentException("animation " + where + " has unknown interpolation " + value
                    + " (expected linear, step or smooth)");
        };
    }

    /** Samples one component at the given playback time in seconds. Returns null if untracked. */
    public Model.Motion sample(String component, float seconds) {
        Track track = tracks.get(component);
        if (track == null) return null;
        float scaled = seconds * speed;
        float time = loop ? mod(scaled, length) : Math.max(0, Math.min(scaled, length));
        Vector3f rotation = sampleChannel(track.channel("rotation"), time, 0f);
        Vector3f position = sampleChannel(track.channel("position"), time, 0f);
        Vector3f scale = sampleChannel(track.channel("scale"), time, 1f);
        return new Model.Motion(rotation, position, scale);
    }

    private static float mod(float value, float length) {
        float mod = value % length;
        return mod < 0 ? mod + length : mod;
    }

    private static Vector3f sampleChannel(List<Key> keys, float time, float fallback) {
        if (keys == null || keys.isEmpty()) return new Vector3f(fallback);
        Key before = null;
        for (Key key : keys) {
            if (key.time() >= time) {
                if (before == null) return new Vector3f(key.value());
                float span = key.time() - before.time();
                float f = span <= 1e-6f ? 1f : (time - before.time()) / span;
                String mode = before.interpolation();
                if (mode.equals("step")) {
                    return new Vector3f(time >= key.time() - 1e-6f ? key.value() : before.value());
                }
                if (mode.equals("smooth")) f = f * f * (3 - 2 * f);
                return new Vector3f(before.value()).lerp(key.value(), f);
            }
            before = key;
        }
        return new Vector3f(before.value());
    }
}
