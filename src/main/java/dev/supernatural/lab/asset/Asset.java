package dev.supernatural.lab.asset;

import com.google.gson.*;
import dev.supernatural.lab.animation.Animation;
import dev.supernatural.lab.model.Model;
import dev.supernatural.lab.model.material.Material;
import org.joml.Vector3f;

import java.io.IOException;
import java.nio.file.*;
import java.util.*;

/** One asset folder plus its optional asset.json metadata. */
public record Asset(String id, String category, String name, String description, String model, Path folder,
                    float unitsPerBlock, Vector3f scale3, Vector3f rotation, Vector3f offset,
                    AssetBounds explicitBounds, Map<String, Material> materials,
                    Map<String, ComponentSettings> components,
                    Map<String, Animation> animations,
                    Map<String, AssetAttachment> attachments,
                    JsonObject meta, List<String> problems) {
    public static final List<String> MATERIALS = List.of("cutout", "opaque", "translucent", "emissive");

    public static final Asset read(String id, Path folder) {
        List<String> problems = new ArrayList<>();
        JsonObject meta = new JsonObject();
        Path file = folder.resolve("asset.json");
        if (Files.exists(file)) {
            try {
                JsonElement parsed = JsonParser.parseString(Files.readString(file));
                if (!parsed.isJsonObject()) throw new IllegalArgumentException("root must be an object");
                meta = parsed.getAsJsonObject();
            } catch (IOException | RuntimeException e) {
                problems.add("asset.json: " + e.getMessage());
                meta = new JsonObject();
            }
        }
        String category = categoryFor(id);
        String name = id;
        if (meta.has("name")) {
            if (isString(meta.get("name"))) name = meta.get("name").getAsString();
            else problems.add("asset.json name must be a string");
        }
        String description = "";
        if (meta.has("description")) {
            if (isString(meta.get("description"))) description = meta.get("description").getAsString();
            else problems.add("asset.json description must be a string");
        }
        if (meta.has("category")) {
            if (!isString(meta.get("category"))) {
                problems.add("asset.json category must be a string");
            } else if (!meta.get("category").getAsString().equalsIgnoreCase(category)) {
                problems.add("asset.json category " + meta.get("category").getAsString()
                        + " does not match the ID prefix (" + category + ")");
            }
        }
        Vector3f scale = new Vector3f(1);
        if (meta.has("scale")) {
            JsonElement e = meta.get("scale");
            if (e.isJsonArray()) {
                JsonArray a = e.getAsJsonArray();
                if (a.size() != 3) problems.add("scale array must have three numbers");
                else {
                    float x = number(a.get(0), Float.NaN), y = number(a.get(1), Float.NaN), z = number(a.get(2), Float.NaN);
                    if (validScale(x) && validScale(y) && validScale(z)) scale.set(x, y, z);
                    else problems.add("scale axes must be above 0 and at most 64");
                }
            } else {
                float value = number(e, Float.NaN);
                if (validScale(value)) scale.set(value);
                else problems.add("scale must be above 0 and at most 64");
            }
        }
        float units = 16;
        if (meta.has("units_per_block")) {
            float value = number(meta.get("units_per_block"), Float.NaN);
            if (Float.isFinite(value) && value > 0 && value <= 4096) units = value;
            else problems.add("units_per_block must be above 0 and at most 4096");
        }
        Vector3f rotation = vec(meta, "rotation", new Vector3f(), problems, "rotation");
        Vector3f offset = vec(meta, "offset", new Vector3f(), problems, "offset");
        // "origin" is accepted as an additional placement offset so existing metadata habits carry over.
        if (meta.has("origin")) offset.add(vec(meta, "origin", new Vector3f(), problems, "origin"));
        AssetBounds explicit = parseBounds(meta, problems);
        String model = "";
        if (meta.has("model")) {
            if (!meta.get("model").isJsonPrimitive() || !meta.get("model").getAsJsonPrimitive().isString()) {
                problems.add("model must be a .bbmodel filename");
            } else {
                String value = meta.get("model").getAsString().trim();
                if (value.endsWith(".bbmodel")) value = value.substring(0, value.length() - ".bbmodel".length());
                if (!value.matches("[a-z0-9_]+")) {
                    problems.add("model filename must use lowercase letters, numbers and _ only: " + meta.get("model").getAsString());
                } else {
                    model = value;
                    if (!Files.isRegularFile(folder.resolve(model + ".bbmodel"))) {
                        problems.add("model file named by metadata not found: " + model + ".bbmodel");
                    }
                }
            }
        }

        Map<String, Material> materials = new LinkedHashMap<>();
        JsonObject materialSection = object(meta, "materials", problems);
        for (var entry : materialSection.entrySet()) {
            materials.put(entry.getKey(), Material.parse(entry.getKey(), entry.getValue(), problems));
        }

        Map<String, ComponentSettings> components = new LinkedHashMap<>();
        JsonObject componentSection = object(meta, "components", problems);
        for (var componentEntry : componentSection.entrySet()) {
            String component = componentEntry.getKey();
            if (!componentEntry.getValue().isJsonObject()) {
                problems.add("component " + component + " must be an object");
                continue;
            }
            JsonObject componentObject = componentEntry.getValue().getAsJsonObject();
            boolean visible = true;
            if (componentObject.has("visible")) {
                JsonElement element = componentObject.get("visible");
                if (element.isJsonPrimitive() && element.getAsJsonPrimitive().isBoolean()) {
                    visible = element.getAsBoolean();
                } else {
                    problems.add("component " + component + " visible must be true or false");
                }
            }
            String material = "";
            if (componentObject.has("material")) {
                JsonElement element = componentObject.get("material");
                if (isString(element)) {
                    material = element.getAsString().trim();
                    if (material.isEmpty()) problems.add("component " + component + " material must not be blank");
                } else {
                    problems.add("component " + component + " material must be a material name");
                }
            }
            Map<String, Model.Motion> map = new LinkedHashMap<>();
            if (componentObject.has("states")) {
                if (!componentObject.get("states").isJsonObject()) {
                    problems.add("component " + component + " states must be an object");
                } else {
                    for (var stateEntry : componentObject.getAsJsonObject("states").entrySet()) {
                        if (!stateEntry.getValue().isJsonObject()) {
                            problems.add("state " + component + "." + stateEntry.getKey() + " must be an object");
                            continue;
                        }
                        map.put(stateEntry.getKey(), parseMotion(stateEntry.getValue().getAsJsonObject(), problems,
                                "state " + component + "." + stateEntry.getKey()));
                    }
                }
            }
            components.put(component, new ComponentSettings(visible, material, map));
        }

        Map<String, Animation> animations = new LinkedHashMap<>();
        JsonObject animationSection = object(meta, "animations", problems);
        for (var animationEntry : animationSection.entrySet()) {
            try {
                if (!animationEntry.getValue().isJsonObject()) throw new IllegalArgumentException("must be an object");
                animations.put(animationEntry.getKey(), Animation.parse(animationEntry.getKey(),
                        animationEntry.getValue().getAsJsonObject()));
            } catch (IllegalArgumentException e) {
                problems.add("invalid animation " + animationEntry.getKey() + ": " + e.getMessage());
            }
        }

        Map<String, AssetAttachment> attachments = new LinkedHashMap<>();
        JsonObject attachmentSection = object(meta, "attachments", problems);
        for (var attachmentEntry : attachmentSection.entrySet()) {
            String point = attachmentEntry.getKey();
            if (!attachmentEntry.getValue().isJsonObject()) {
                problems.add("attachment " + point + " must be an object");
                continue;
            }
            JsonObject object = attachmentEntry.getValue().getAsJsonObject();
            if (!object.has("component") || !object.get("component").isJsonPrimitive()) {
                problems.add("attachment " + point + " is missing a component");
                continue;
            }
            String component = object.get("component").getAsString();
            Vector3f position = vec(object, "position", new Vector3f(), problems, "attachment " + point + " position");
            Vector3f rotationVec = vec(object, "rotation", new Vector3f(), problems, "attachment " + point + " rotation");
            Vector3f scaleVec = vec(object, "scale", new Vector3f(1), problems, "attachment " + point + " scale");
            if (scaleVec.x == 0 || scaleVec.y == 0 || scaleVec.z == 0) {
                problems.add("attachment " + point + " has a zero scale axis");
                scaleVec.set(1);
            }
            attachments.put(point, new AssetAttachment(component, position, rotationVec, scaleVec));
        }

        return new Asset(id, category, name, description, model, folder, units, scale, rotation, offset, explicit,
                Collections.unmodifiableMap(materials), Collections.unmodifiableMap(components),
                Collections.unmodifiableMap(animations), Collections.unmodifiableMap(attachments), meta,
                List.copyOf(problems));
    }

    public float scale() {
        return scale3.x;
    }

    public Vector3f scaleVector() {
        return new Vector3f(scale3);
    }

    public static String categoryFor(String id) {
        int dash = id.indexOf('-');
        String prefix = dash > 0 ? id.substring(0, dash).toUpperCase(Locale.ROOT) : "";
        return switch (prefix) {
            case "CHR" -> "characters";
            case "CRE" -> "creatures";
            case "VEH" -> "vehicles";
            case "WPN" -> "weapons";
            case "PROP" -> "props";
            case "FUR" -> "furniture";
            case "ENV" -> "environment";
            case "BLD" -> "buildings";
            default -> "unknown";
        };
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
        if (!model.isEmpty() && all.contains(model)) return model;
        return all.contains("default") ? "default" : all.get(0);
    }

    private JsonObject section(String key) {
        return meta.has(key) && meta.get(key).isJsonObject() ? meta.getAsJsonObject(key) : new JsonObject();
    }

    public Material materialDef(String texture) {
        Material material = materials.get(texture);
        return material == null ? Material.DEFAULT : material;
    }

    /** Backward-compatible material type lookup, keyed by texture name. */
    public String material(String texture) {
        return materialDef(texture).type();
    }

    /** All component states in the legacy nested-map shape, omitting components without states. */
    public Map<String, Map<String, Model.Motion>> states() {
        Map<String, Map<String, Model.Motion>> result = new LinkedHashMap<>();
        for (var entry : components.entrySet()) {
            if (!entry.getValue().states().isEmpty()) result.put(entry.getKey(), entry.getValue().states());
        }
        return Collections.unmodifiableMap(result);
    }

    public Set<String> states(String component) {
        ComponentSettings settings = components.get(component);
        return settings == null ? Set.of() : settings.states().keySet();
    }

    public boolean componentVisible(String component) {
        ComponentSettings settings = components.get(component);
        return settings == null || settings.visible();
    }

    /** Material key override from metadata, or an empty string when the component uses texture defaults. */
    public String componentMaterial(String component) {
        ComponentSettings settings = components.get(component);
        return settings == null ? "" : settings.material();
    }

    /** True when neither this component nor any ancestor is hidden by the model or metadata. */
    public boolean isComponentVisible(Model.Node node) {
        for (Model.Node current = node; current != null; current = current.parent()) {
            if (!current.visible() || !componentVisible(current.id())) return false;
        }
        return true;
    }

    /** Nearest material override on this component or an ancestor, or empty when none applies. */
    public String materialOverride(Model.Node node) {
        for (Model.Node current = node; current != null; current = current.parent()) {
            String material = componentMaterial(current.id());
            if (!material.isEmpty() && materials.containsKey(material)) return material;
        }
        return "";
    }

    public Set<String> animationNames() {
        return animations.keySet();
    }

    public Animation animation(String name) {
        return animations.get(name);
    }

    public Set<String> attachmentNames() {
        return attachments.keySet();
    }

    public AssetAttachment attachment(String name) {
        return attachments.get(name);
    }

    public Model.Motion state(String component, String state) {
        ComponentSettings settings = components.get(component);
        return settings == null ? null : settings.states().get(state);
    }

    /** Samples an animation for one component at the given playback time in seconds. */
    public Model.Motion animate(String animation, String component, float seconds) {
        Animation found = animations.get(animation);
        return found == null ? null : found.sample(component, seconds);
    }

    public AssetBounds bounds(Model model) {
        AssetBounds result = explicitBounds == null ? null : explicitBounds.translated(offset);
        if (model != null) {
            AssetBounds modelBounds = AssetBounds.of(model, scale3, unitsPerBlock, rotation, offset);
            result = result == null ? modelBounds : result.union(modelBounds);
        }
        return result == null ? AssetBounds.FALLBACK : result;
    }

    /** Checks metadata against a loaded model and exercises every state and animation once. */
    public List<String> validate(Model model) {
        List<String> found = new ArrayList<>(problems);
        if (model == null) {
            found.add("no model loaded");
            return found;
        }
        found.addAll(model.problems);
        if (model.faces.isEmpty()) found.add("model contains no faces");
        try {
            for (var component : components.entrySet()) {
                if (!model.nodes.containsKey(component.getKey())) {
                    found.add("metadata names missing component " + component.getKey());
                }
                String override = component.getValue().material();
                if (!override.isEmpty() && !materials.containsKey(override)) {
                    found.add("component " + component.getKey() + " material " + override
                            + " is not defined in materials");
                }
                for (var state : component.getValue().states().entrySet()) {
                    String where = "state " + component.getKey() + "." + state.getKey();
                    finite(state.getValue(), where, found);
                    Vector3f scale = state.getValue().scale();
                    if (scale != null && (scale.x == 0 || scale.y == 0 || scale.z == 0)) {
                        found.add(where + " has a zero scale axis");
                    }
                }
            }
            for (Animation animation : animations.values()) {
                for (String component : animation.tracks().keySet()) {
                    if (!model.nodes.containsKey(component)) {
                        found.add("animation " + animation.name() + " names missing component " + component);
                    }
                    animation.sample(component, 0);
                    animation.sample(component, animation.length() / 2);
                }
            }
            for (var entry : attachments.entrySet()) {
                AssetAttachment point = entry.getValue();
                if (!model.nodes.containsKey(point.component())) {
                    found.add("attachment " + entry.getKey() + " names missing component " + point.component());
                }
                if (!finite(point.position()) || !finite(point.rotation()) || !finite(point.scale())) {
                    found.add("attachment " + entry.getKey() + " has a non-finite transform");
                }
            }
            Set<String> textureNames = new HashSet<>();
            for (Model.Texture texture : model.textures) textureNames.add(texture.name());
            for (var entry : materials.entrySet()) {
                if (!Material.TYPES.contains(entry.getValue().type())) {
                    found.add("material " + entry.getKey() + " has unknown type " + entry.getValue().type());
                }
                if (!textureNames.contains(entry.getKey())) {
                    found.add("material " + entry.getKey() + " does not match a texture name in this model ("
                            + (textureNames.isEmpty() ? "no textures" : String.join(", ", textureNames)) + ")");
                }
            }
        } catch (RuntimeException e) {
            found.add("metadata could not be applied: " + e.getMessage());
        }
        return found;
    }

    private static void finite(Model.Motion motion, String where, List<String> found) {
        if (motion == null) return;
        if (!finite(motion.rotation()) || !finite(motion.position()) || !finite(motion.scale())) {
            found.add(where + " has a non-finite transform");
        }
    }

    private static boolean finite(Vector3f v) {
        return v != null && Float.isFinite(v.x) && Float.isFinite(v.y) && Float.isFinite(v.z);
    }

    private static Model.Motion parseMotion(JsonObject object, List<String> problems, String where) {
        Vector3f rotation = vec(object, "rotation", new Vector3f(), problems, where + " rotation");
        Vector3f position = vec(object, "position", new Vector3f(), problems, where + " position");
        Vector3f scale = vec(object, "scale", new Vector3f(1), problems, where + " scale");
        return new Model.Motion(rotation, position, scale);
    }

    private static AssetBounds parseBounds(JsonObject meta, List<String> problems) {
        AssetBounds dimensions = parseDimensions(meta, problems);
        if (!meta.has("bounds") || meta.get("bounds").isJsonNull()) return dimensions;
        JsonElement element = meta.get("bounds");
        if (element.isJsonObject() && element.getAsJsonObject().has("min")) {
            JsonObject o = element.getAsJsonObject();
            float[] min = triple(o.get("min"), "bounds.min", problems);
            float[] max = triple(o.get("max"), "bounds.max", problems);
            if (min == null || max == null) return dimensions;
            if (!(max[0] > min[0] && max[1] > min[1] && max[2] > min[2])) {
                problems.add("bounds max must be greater than min on every axis");
                return dimensions;
            }
            return new AssetBounds(min[0], min[1], min[2], max[0], max[1], max[2]);
        }
        // A plain bounds value without min/max is treated like dimensions.
        AssetBounds direct = parseDimensionsValue(element, "bounds", problems);
        return direct == null ? dimensions : direct;
    }

    private static AssetBounds parseDimensions(JsonObject meta, List<String> problems) {
        if (!meta.has("dimensions") || meta.get("dimensions").isJsonNull()) return null;
        return parseDimensionsValue(meta.get("dimensions"), "dimensions", problems);
    }

    private static AssetBounds parseDimensionsValue(JsonElement element, String field, List<String> problems) {
        float w, h, d;
        try {
            if (element.isJsonArray()) {
                JsonArray a = element.getAsJsonArray();
                if (a.size() != 3) throw new IllegalArgumentException();
                w = a.get(0).getAsFloat();
                h = a.get(1).getAsFloat();
                d = a.get(2).getAsFloat();
            } else if (element.isJsonObject()) {
                JsonObject o = element.getAsJsonObject();
                w = o.get("width").getAsFloat();
                h = o.get("height").getAsFloat();
                d = o.get("depth").getAsFloat();
            } else throw new IllegalArgumentException();
        } catch (RuntimeException e) {
            problems.add(field + " must be {width,height,depth} or [width,height,depth]");
            return null;
        }
        if (!(w > 0 && h > 0 && d > 0) || !Float.isFinite(w) || !Float.isFinite(h) || !Float.isFinite(d)) {
            problems.add(field + " must be positive finite blocks");
            return null;
        }
        return AssetBounds.dimensions(w, h, d);
    }

    private static float[] triple(JsonElement element, String where, List<String> problems) {
        if (element == null || !element.isJsonArray() || element.getAsJsonArray().size() != 3) {
            problems.add(where + " must be three finite numbers");
            return null;
        }
        JsonArray a = element.getAsJsonArray();
        float[] out = new float[3];
        for (int i = 0; i < 3; i++) {
            out[i] = number(a.get(i), Float.NaN);
            if (!Float.isFinite(out[i])) {
                problems.add(where + " must be three finite numbers");
                return null;
            }
        }
        return out;
    }

    private static JsonObject object(JsonObject parent, String key, List<String> problems) {
        if (!parent.has(key) || parent.get(key).isJsonNull()) return new JsonObject();
        if (!parent.get(key).isJsonObject()) {
            problems.add(key + " must be an object");
            return new JsonObject();
        }
        return parent.getAsJsonObject(key);
    }

    private static Vector3f vec(JsonObject o, String key, Vector3f fallback, List<String> problems, String where) {
        if (!o.has(key) || o.get(key).isJsonNull()) return new Vector3f(fallback);
        try {
            JsonArray a = o.get(key).getAsJsonArray();
            if (a.size() != 3) throw new IllegalArgumentException();
            float x = number(a.get(0), Float.NaN), y = number(a.get(1), Float.NaN), z = number(a.get(2), Float.NaN);
            if (!Float.isFinite(x) || !Float.isFinite(y) || !Float.isFinite(z)) throw new IllegalArgumentException();
            return new Vector3f(x, y, z);
        } catch (RuntimeException e) {
            problems.add(where + " must be three finite numbers");
            return new Vector3f(fallback);
        }
    }

    private static float number(JsonElement e, float fallback) {
        if (e == null || !e.isJsonPrimitive()) return fallback;
        try {
            float value = e.getAsFloat();
            return Float.isFinite(value) ? value : fallback;
        } catch (RuntimeException bad) {
            return fallback;
        }
    }

    private static boolean isString(JsonElement element) {
        return element != null && element.isJsonPrimitive() && element.getAsJsonPrimitive().isString();
    }

    private static boolean validScale(float value) {
        return Float.isFinite(value) && value > 0 && value <= 64;
    }
}
