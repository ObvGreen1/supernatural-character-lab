package dev.supernatural.lab.asset;

import com.google.gson.*;
import dev.supernatural.lab.model.Model;
import org.joml.Vector3f;

import java.io.IOException;
import java.nio.file.*;
import java.util.*;

/** One asset folder plus its optional asset.json. */
public record Asset(String id, String name, Path folder, float scale, JsonObject meta, List<String> problems) {
    public static final List<String> MATERIALS = List.of("cutout", "opaque", "translucent", "emissive");

    public static Asset read(String id, Path folder) {
        List<String> problems = new ArrayList<>();
        JsonObject meta = new JsonObject();
        Path file = folder.resolve("asset.json");
        String name = id;
        float scale = 1;
        if (Files.exists(file)) {
            try {
                meta = JsonParser.parseString(Files.readString(file)).getAsJsonObject();
                if (meta.has("name")) name = meta.get("name").getAsString();
                if (meta.has("scale")) scale = meta.get("scale").getAsFloat();
                if (!(scale > 0 && scale <= 64)) {
                    problems.add("scale must be above 0 and at most 64");
                    scale = 1;
                }
            } catch (IOException | RuntimeException e) {
                problems.add("asset.json: " + e.getMessage());
                meta = new JsonObject();
            }
        }
        return new Asset(id, name, folder, scale, meta, problems);
    }

    public List<String> variants() {
        try (var files = Files.list(folder)) {
            List<String> found = files.map(p -> p.getFileName().toString())
                    .filter(n -> n.matches("[a-z0-9_]+\\.bbmodel"))
                    .map(n -> n.substring(0, n.length() - ".bbmodel".length())).sorted().toList();
            return found.isEmpty() ? List.of("placeholder") : found;
        } catch (IOException e) {
            return List.of("placeholder");
        }
    }

    public String defaultVariant() {
        List<String> all = variants();
        return all.contains("default") ? "default" : all.get(0);
    }

    private JsonObject section(String key) {
        return meta.has(key) && meta.get(key).isJsonObject() ? meta.getAsJsonObject(key) : new JsonObject();
    }

    /** Materials are keyed by texture name. */
    public String material(String texture) {
        JsonElement e = section("materials").get(texture);
        String type = e == null ? "cutout" : e.getAsString();
        return MATERIALS.contains(type) ? type : "cutout";
    }

    private JsonObject stateMap(String component) {
        JsonElement e = section("components").get(component);
        JsonElement states = e == null ? null : e.getAsJsonObject().get("states");
        return states == null ? new JsonObject() : states.getAsJsonObject();
    }

    public Set<String> states(String component) {
        return stateMap(component).keySet();
    }

    public Set<String> animations() {
        return section("animations").keySet();
    }

    public Set<String> attachments() {
        return section("attachments").keySet();
    }

    public Model.Motion state(String component, String state) {
        if (!stateMap(component).has(state)) return null;
        JsonObject s = stateMap(component).getAsJsonObject(state);
        return new Model.Motion(vec(s.get("rotation"), 0), vec(s.get("position"), 0), vec(s.get("scale"), 1));
    }

    /** Linear keyframes: each key is [seconds, x, y, z]. */
    public Model.Motion animate(String animation, String component, float seconds) {
        JsonElement a = section("animations").get(animation);
        if (a == null) return null;
        JsonObject anim = a.getAsJsonObject();
        JsonObject tracks = anim.getAsJsonObject("tracks");
        if (tracks == null || !tracks.has(component)) return null;
        float length = anim.get("length").getAsFloat();
        boolean loop = !anim.has("loop") || anim.get("loop").getAsBoolean();
        float time = loop && length > 0 ? seconds % length : Math.min(seconds, length);
        JsonObject t = tracks.getAsJsonObject(component);
        return new Model.Motion(sample(t, "rotation", time, 0), sample(t, "position", time, 0), sample(t, "scale", time, 1));
    }

    private static Vector3f sample(JsonObject track, String channel, float time, float fallback) {
        if (!track.has(channel)) return new Vector3f(fallback);
        JsonArray keys = track.getAsJsonArray(channel);
        float[] before = null;
        for (JsonElement e : keys) {
            JsonArray k = e.getAsJsonArray();
            float[] key = {k.get(0).getAsFloat(), k.get(1).getAsFloat(), k.get(2).getAsFloat(), k.get(3).getAsFloat()};
            if (key[0] >= time) {
                if (before == null) return new Vector3f(key[1], key[2], key[3]);
                float f = (time - before[0]) / Math.max(1e-6f, key[0] - before[0]);
                return new Vector3f(before[1], before[2], before[3]).lerp(new Vector3f(key[1], key[2], key[3]), f);
            }
            before = key;
        }
        return before == null ? new Vector3f(fallback) : new Vector3f(before[1], before[2], before[3]);
    }

    private static Vector3f vec(JsonElement e, float fallback) {
        if (e == null) return new Vector3f(fallback);
        JsonArray a = e.getAsJsonArray();
        return new Vector3f(a.get(0).getAsFloat(), a.get(1).getAsFloat(), a.get(2).getAsFloat());
    }

    /** Checks metadata against a loaded model and exercises every state and animation once. */
    public List<String> validate(Model model) {
        List<String> found = new ArrayList<>(problems);
        found.addAll(model.problems);
        try {
            for (String component : section("components").keySet()) {
                if (!model.nodes.containsKey(component)) found.add("metadata names missing component " + component);
                for (String state : states(component)) state(component, state);
            }
            for (String animation : animations()) {
                for (String component : section("animations").getAsJsonObject(animation).getAsJsonObject("tracks").keySet()) {
                    if (!model.nodes.containsKey(component)) found.add("animation " + animation + " names missing component " + component);
                    animate(animation, component, 0.5f);
                }
            }
            for (String point : attachments()) {
                String node = section("attachments").getAsJsonObject(point).get("component").getAsString();
                if (!model.nodes.containsKey(node)) found.add("attachment " + point + " names missing component " + node);
            }
            for (var m : section("materials").entrySet()) {
                if (!MATERIALS.contains(m.getValue().getAsString())) found.add("unknown material type " + m.getValue());
            }
        } catch (RuntimeException e) {
            found.add("asset.json is malformed: " + e.getMessage());
        }
        return found;
    }
}

