package dev.supernatural.lab;

import com.google.gson.*;
import org.joml.Matrix4f;
import org.joml.Vector3f;

import java.io.IOException;
import java.nio.file.*;
import java.util.*;

/** Reads cube-based Blockbench projects (.bbmodel). Mesh elements are not supported. */
public final class Model {
    /** Corners are top-left, bottom-left, bottom-right, top-right, in pixels (16 = one block). */
    public record Quad(Vector3f[] corners, float[][] uv, Vector3f normal, int texture, int color, List<Bone> bones) {}
    /** Bone role is one of head, arm_right, arm_left, leg_right, leg_left, or "" for anything else. */
    public record Bone(String role, Vector3f origin, Vector3f rotation) {}

    public final List<Quad> quads = new ArrayList<>();
    public final List<byte[]> textures = new ArrayList<>();
    public final Set<String> roles = new TreeSet<>();
    public float scale = 1f;
    public int skipped;

    public static Model load(Path path) throws IOException {
        try {
            JsonObject root = JsonParser.parseString(Files.readString(path)).getAsJsonObject();
            Model model = new Model();
            List<float[]> uvSizes = new ArrayList<>();
            float resW = 16, resH = 16;
            if (root.has("resolution")) {
                resW = root.getAsJsonObject("resolution").get("width").getAsFloat();
                resH = root.getAsJsonObject("resolution").get("height").getAsFloat();
            }
            for (JsonElement e : array(root, "textures")) {
                JsonObject t = e.getAsJsonObject();
                String source = t.has("source") ? t.get("source").getAsString() : "";
                if (!source.startsWith("data:image/png;base64,")) throw new IOException("texture is not embedded PNG");
                model.textures.add(Base64.getDecoder().decode(source.substring(source.indexOf(',') + 1)));
                uvSizes.add(new float[]{
                        t.has("uv_width") ? t.get("uv_width").getAsFloat() : resW,
                        t.has("uv_height") ? t.get("uv_height").getAsFloat() : resH});
            }
            Map<String, JsonObject> elements = byUuid(array(root, "elements"));
            Map<String, JsonObject> groups = byUuid(array(root, "groups"));
            for (JsonElement e : array(root, "outliner")) model.walk(e, List.of(), elements, groups, uvSizes);
            return model;
        } catch (RuntimeException e) {
            throw new IOException("invalid bbmodel: " + e.getMessage(), e);
        }
    }

    private void walk(JsonElement node, List<Bone> parents, Map<String, JsonObject> elements,
                      Map<String, JsonObject> groups, List<float[]> uvSizes) {
        if (node.isJsonPrimitive()) {
            JsonObject element = elements.get(node.getAsString());
            if (element != null) cube(element, parents, uvSizes);
            return;
        }
        JsonObject inline = node.getAsJsonObject();
        JsonObject group = inline.has("uuid") && groups.containsKey(inline.get("uuid").getAsString())
                ? groups.get(inline.get("uuid").getAsString()) : inline;
        String role = role(group.has("name") ? group.get("name").getAsString() : "");
        if (!role.isEmpty()) roles.add(role);
        List<Bone> chain = new ArrayList<>(parents);
        chain.add(new Bone(role, vec(group, "origin"), vec(group, "rotation")));
        for (JsonElement child : array(inline, "children")) walk(child, chain, elements, groups, uvSizes);
    }

    static String role(String name) {
        return switch (name.toLowerCase(Locale.ROOT).replaceAll("[^a-z]", "")) {
            case "head" -> "head";
            case "rightarm", "armright", "rightupperarm", "upperarmright" -> "arm_right";
            case "leftarm", "armleft", "leftupperarm", "upperarmleft" -> "arm_left";
            case "rightleg", "legright", "rightupperleg", "upperlegright" -> "leg_right";
            case "leftleg", "legleft", "leftupperleg", "upperlegleft" -> "leg_left";
            default -> "";
        };
    }

    private void cube(JsonObject c, List<Bone> bones, List<float[]> uvSizes) {
        if (off(c, "visibility") || off(c, "export")) return;
        if (!c.has("from") || !c.has("to")) {
            skipped++;
            return;
        }
        float inflate = c.has("inflate") ? c.get("inflate").getAsFloat() : 0;
        Vector3f a = vec(c, "from").sub(inflate, inflate, inflate);
        Vector3f b = vec(c, "to").add(inflate, inflate, inflate);
        List<Bone> chain = new ArrayList<>(bones);
        chain.add(new Bone("", vec(c, "origin"), vec(c, "rotation")));
        for (var face : c.getAsJsonObject("faces").entrySet()) {
            JsonObject f = face.getValue().getAsJsonObject();
            if (!f.has("texture") || f.get("texture").isJsonNull()) continue;
            int texture = f.get("texture").getAsInt();
            if (texture < 0 || texture >= textures.size()) continue;
            JsonArray r = f.getAsJsonArray("uv");
            float w = uvSizes.get(texture)[0], h = uvSizes.get(texture)[1];
            float u1 = r.get(0).getAsFloat() / w, v1 = r.get(1).getAsFloat() / h;
            float u2 = r.get(2).getAsFloat() / w, v2 = r.get(3).getAsFloat() / h;
            float[][] uv = {{u1, v1}, {u1, v2}, {u2, v2}, {u2, v1}};
            int turns = f.has("rotation") ? Math.floorMod(f.get("rotation").getAsInt() / 90, 4) : 0;
            float[][] turned = new float[4][];
            for (int i = 0; i < 4; i++) turned[i] = uv[(i + turns) % 4];
            quads.add(face(face.getKey(), a, b, turned, texture, -1, chain));
        }
    }

    private static Quad face(String side, Vector3f a, Vector3f b, float[][] uv, int texture, int color, List<Bone> bones) {
        float x1 = a.x, y1 = a.y, z1 = a.z, x2 = b.x, y2 = b.y, z2 = b.z;
        float[][] p;
        Vector3f n;
        switch (side) {
            case "north" -> { p = new float[][]{{x2, y2, z1}, {x2, y1, z1}, {x1, y1, z1}, {x1, y2, z1}}; n = new Vector3f(0, 0, -1); }
            case "south" -> { p = new float[][]{{x1, y2, z2}, {x1, y1, z2}, {x2, y1, z2}, {x2, y2, z2}}; n = new Vector3f(0, 0, 1); }
            case "east" -> { p = new float[][]{{x2, y2, z2}, {x2, y1, z2}, {x2, y1, z1}, {x2, y2, z1}}; n = new Vector3f(1, 0, 0); }
            case "west" -> { p = new float[][]{{x1, y2, z1}, {x1, y1, z1}, {x1, y1, z2}, {x1, y2, z2}}; n = new Vector3f(-1, 0, 0); }
            case "up" -> { p = new float[][]{{x1, y2, z1}, {x1, y2, z2}, {x2, y2, z2}, {x2, y2, z1}}; n = new Vector3f(0, 1, 0); }
            default -> { p = new float[][]{{x1, y1, z2}, {x1, y1, z1}, {x2, y1, z1}, {x2, y1, z2}}; n = new Vector3f(0, -1, 0); }
        }
        Vector3f[] corners = new Vector3f[4];
        for (int i = 0; i < 4; i++) corners[i] = new Vector3f(p[i][0], p[i][1], p[i][2]);
        return new Quad(corners, uv, n, texture, color, bones);
    }

    /** Plain grey mannequin shown for empty slots. Texture -1 means untextured. */
    public static Model placeholder() {
        Model m = new Model();
        m.box("head", 0, 24, 0, -4, 24, -4, 4, 32, 4, 0xFFBDBDBD);
        m.box("", 0, 0, 0, -4, 12, -2, 4, 24, 2, 0xFF7A7A7A);
        m.box("arm_right", 5, 22, 0, 4, 12, -2, 7, 24, 2, 0xFF9E9E9E);
        m.box("arm_left", -5, 22, 0, -7, 12, -2, -4, 24, 2, 0xFF9E9E9E);
        m.box("leg_right", 2, 12, 0, 0, 0, -2, 4, 12, 2, 0xFF555555);
        m.box("leg_left", -2, 12, 0, -4, 0, -2, 0, 12, 2, 0xFF606060);
        return m;
    }

    private void box(String role, float ox, float oy, float oz, float x1, float y1, float z1,
                     float x2, float y2, float z2, int color) {
        if (!role.isEmpty()) roles.add(role);
        List<Bone> bones = List.of(new Bone(role, new Vector3f(ox, oy, oz), new Vector3f()));
        float[][] uv = {{0, 0}, {0, 1}, {1, 1}, {1, 0}};
        for (String side : new String[]{"north", "south", "east", "west", "up", "down"}) {
            quads.add(face(side, new Vector3f(x1, y1, z1), new Vector3f(x2, y2, z2), uv, -1, color, bones));
        }
    }

    /** Combined transform of a quad's bone chain; extra supplies pose rotation in degrees per role. */
    public static Matrix4f transform(List<Bone> bones, java.util.function.Function<String, Vector3f> extra) {
        Matrix4f m = new Matrix4f();
        for (Bone bone : bones) {
            Vector3f r = new Vector3f(bone.rotation()).add(extra.apply(bone.role()));
            Vector3f o = bone.origin();
            m.translate(o).rotateZYX((float) Math.toRadians(r.z), (float) Math.toRadians(r.y),
                    (float) Math.toRadians(r.x)).translate(-o.x, -o.y, -o.z);
        }
        return m;
    }

    private static boolean off(JsonObject o, String key) {
        return o.has(key) && !o.get(key).getAsBoolean();
    }

    private static JsonArray array(JsonObject o, String key) {
        return o.has(key) ? o.getAsJsonArray(key) : new JsonArray();
    }

    private static Map<String, JsonObject> byUuid(JsonArray array) {
        Map<String, JsonObject> map = new HashMap<>();
        for (JsonElement e : array) map.put(e.getAsJsonObject().get("uuid").getAsString(), e.getAsJsonObject());
        return map;
    }

    private static Vector3f vec(JsonObject o, String key) {
        if (!o.has(key)) return new Vector3f();
        JsonArray a = o.getAsJsonArray(key);
        return new Vector3f(a.get(0).getAsFloat(), a.get(1).getAsFloat(), a.get(2).getAsFloat());
    }
}
