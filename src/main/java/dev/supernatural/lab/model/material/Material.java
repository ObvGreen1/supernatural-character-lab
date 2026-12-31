package dev.supernatural.lab.model.material;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonPrimitive;

import java.util.List;
import java.util.Locale;
import java.util.Set;

/**
 * A Minecraft-friendly material approximation. Roughness and metallic are parsed, validated and
 * stored for future use, but Minecraft's entity vertex pipeline does not provide an input for them.
 */
public record Material(String type, int color, boolean doubleSided, float roughness, float metallic,
                       boolean emissive, int emissiveColor) {
    public static final Set<String> TYPES = Set.of("opaque", "cutout", "translucent", "emissive");
    // Double-sided by default preserves the original lab's no-cull cutout behaviour.
    public static final Material DEFAULT = new Material("cutout", 0xFFFFFFFF, true, 1f, 0f, false, 0xFFFFFFFF);

    public static Material parse(String name, JsonElement element, List<String> problems) {
        if (element == null || element.isJsonNull()) return DEFAULT;
        if (element.isJsonPrimitive() && element.getAsJsonPrimitive().isString()) {
            String type = normaliseType(element.getAsString());
            if (type == null) {
                problems.add("material " + name + " has unknown type " + element.getAsString());
                return DEFAULT;
            }
            return new Material(type, 0xFFFFFFFF, true, 1f, 0f, type.equals("emissive"), 0xFFFFFFFF);
        }
        if (!element.isJsonObject()) {
            problems.add("material " + name + " must be a type name or an object");
            return DEFAULT;
        }
        JsonObject o = element.getAsJsonObject();
        String type = "cutout";
        if (o.has("type")) {
            JsonElement typeElement = o.get("type");
            if (!typeElement.isJsonPrimitive() || !typeElement.getAsJsonPrimitive().isString()) {
                problems.add("material " + name + " type must be a string");
            } else {
                type = normaliseType(typeElement.getAsString());
                if (type == null) {
                    problems.add("material " + name + " has unknown type " + typeElement.getAsString());
                    type = "cutout";
                }
            }
        }
        int color = 0xFFFFFFFF;
        if (o.has("color")) {
            Integer parsed = parseColor(o.get("color"), problems, "material " + name + " color");
            if (parsed != null) color = parsed;
        }
        if (o.has("alpha")) {
            float alpha = number(o.get("alpha"), Float.NaN, problems, "material " + name + " alpha");
            if (Float.isFinite(alpha)) {
                if (alpha < 0 || alpha > 1) problems.add("material " + name + " alpha must be 0 to 1");
                else color = withAlpha(color, Math.round(((color >>> 24) / 255f) * alpha * 255f));
            }
        }
        boolean doubleSided = bool(o, "doubleSided", true, problems, "material " + name);
        float roughness = numberOr(o, "roughness", 1f, problems, "material " + name + " roughness");
        float metallic = numberOr(o, "metallic", 0f, problems, "material " + name + " metallic");
        if (roughness < 0 || roughness > 1) {
            problems.add("material " + name + " roughness must be 0 to 1");
            roughness = 1f;
        }
        if (metallic < 0 || metallic > 1) {
            problems.add("material " + name + " metallic must be 0 to 1");
            metallic = 0f;
        }
        boolean emissive = type.equals("emissive");
        int emissiveColor = 0xFFFFFFFF;
        JsonElement emissiveElement = o.has("emissive") ? o.get("emissive") : o.get("emissive_color");
        if (emissiveElement != null && !emissiveElement.isJsonNull()) {
            if (emissiveElement.isJsonPrimitive() && emissiveElement.getAsJsonPrimitive().isBoolean()) {
                emissive = emissive || emissiveElement.getAsBoolean();
            } else {
                Integer parsed = parseColor(emissiveElement, problems, "material " + name + " emissive");
                if (parsed != null) {
                    emissive = true;
                    emissiveColor = parsed;
                }
            }
        }
        return new Material(type, color, doubleSided, roughness, metallic, emissive, emissiveColor);
    }

    private static String normaliseType(String raw) {
        String type = raw.toLowerCase(Locale.ROOT);
        if (type.equals("transparent")) type = "translucent";
        return TYPES.contains(type) ? type : null;
    }

    public boolean transparent() {
        return type.equals("translucent") || (color >>> 24) < 255;
    }

    public boolean lit() {
        return emissive || type.equals("emissive");
    }

    /** Multiplies the material base colour with an optional per-face tint. */
    public int tint(int faceColor) {
        if (faceColor == -1) return color;
        int a = channel(color, 24, faceColor, 24);
        int r = channel(color, 16, faceColor, 16);
        int g = channel(color, 8, faceColor, 8);
        int b = channel(color, 0, faceColor, 0);
        return (a << 24) | (r << 16) | (g << 8) | b;
    }

    private static int channel(int first, int shift, int second, int secondShift) {
        int a = (first >>> shift) & 255, b = (second >>> secondShift) & 255;
        return (a * b + 127) / 255;
    }

    private static int withAlpha(int argb, int alpha) {
        return (Math.max(0, Math.min(255, alpha)) << 24) | (argb & 0xFFFFFF);
    }

    private static boolean bool(JsonObject o, String key, boolean fallback, List<String> problems, String where) {
        if (!o.has(key)) return fallback;
        JsonElement e = o.get(key);
        if (!e.isJsonPrimitive() || !e.getAsJsonPrimitive().isBoolean()) {
            problems.add(where + " " + key + " must be true or false");
            return fallback;
        }
        return e.getAsBoolean();
    }

    private static float numberOr(JsonObject o, String key, float fallback, List<String> problems, String where) {
        if (!o.has(key)) return fallback;
        return number(o.get(key), fallback, problems, where);
    }

    private static float number(JsonElement e, float fallback, List<String> problems, String where) {
        try {
            float value = e.getAsFloat();
            if (Float.isFinite(value)) return value;
        } catch (RuntimeException ignored) {
        }
        problems.add(where + " must be a number");
        return fallback;
    }

    /** Parses "#RRGGBB", "#AARRGGBB" or an array of three/four 0..1 (or 0..255) channels. */
    public static Integer parseColor(JsonElement e, List<String> problems, String where) {
        if (e == null || e.isJsonNull()) return null;
        try {
            if (e.isJsonPrimitive() && e.getAsJsonPrimitive().isString()) {
                String text = e.getAsString().trim();
                if (text.startsWith("#")) text = text.substring(1);
                if (text.length() == 6) return 0xFF000000 | Integer.parseInt(text, 16);
                if (text.length() == 8) return (int) Long.parseLong(text, 16);
                problems.add(where + " must be #RRGGBB or #AARRGGBB");
                return null;
            }
            if (e.isJsonArray()) {
                JsonArray a = e.getAsJsonArray();
                if (a.size() != 3 && a.size() != 4) {
                    problems.add(where + " array must have three or four channels");
                    return null;
                }
                float[] values = new float[4];
                float max = 0;
                for (int i = 0; i < a.size(); i++) {
                    values[i] = a.get(i).getAsFloat();
                    if (!Float.isFinite(values[i])) throw new IllegalArgumentException();
                    max = Math.max(max, values[i]);
                }
                float divisor = max > 1.0001f ? 255f : 1f;
                int r = Math.max(0, Math.min(255, Math.round(values[0] / divisor * 255f)));
                int g = Math.max(0, Math.min(255, Math.round(values[1] / divisor * 255f)));
                int b = Math.max(0, Math.min(255, Math.round(values[2] / divisor * 255f)));
                int alpha = a.size() == 4 ? Math.max(0, Math.min(255, Math.round(values[3] / divisor * 255f))) : 255;
                return (alpha << 24) | (r << 16) | (g << 8) | b;
            }
        } catch (RuntimeException ignored) {
        }
        problems.add(where + " must be a hex colour or an array of channels");
        return null;
    }
}
