package dev.supernatural.lab.model;

import com.google.gson.*;
import org.joml.Matrix4f;
import org.joml.Vector3f;

import java.io.IOException;
import java.nio.file.*;
import java.util.*;

/** A parsed .bbmodel: faces in pixel units (16 = one block) attached to a tree of components. */
public final class Model {
    /** A Blockbench group. Its id is the sanitised group name. */
    public record Node(String id, String role, Node parent, Vector3f origin, Vector3f rotation) {}
    /** Three or four corners, counter-clockwise seen from outside. Element rotation is already applied. */
    public record Face(Vector3f[] corners, float[][] uv, Vector3f normal, int texture, int color, Node node) {}
    public record Texture(String name, byte[] png) {}

    public final List<Face> faces = new ArrayList<>();
    public final List<Texture> textures = new ArrayList<>();
    public final Map<String, Node> nodes = new LinkedHashMap<>();
    public final List<String> problems = new ArrayList<>();
    public final Vector3f min = new Vector3f(), max = new Vector3f();
    public int cubes, meshes;

    public static Model load(Path path) throws IOException {
        return parse(Files.readString(path));
    }

    public static Model parse(String text) throws IOException {
        try {
            JsonObject root = JsonParser.parseString(text).getAsJsonObject();
            Model model = new Model();
            float resW = 16, resH = 16;
            if (root.has("resolution")) {
                resW = root.getAsJsonObject("resolution").get("width").getAsFloat();
                resH = root.getAsJsonObject("resolution").get("height").getAsFloat();
            }
            List<float[]> uvSizes = new ArrayList<>();
            for (JsonElement e : array(root, "textures")) {
                JsonObject t = e.getAsJsonObject();
                String source = t.has("source") ? t.get("source").getAsString() : "";
                String name = t.has("name") ? t.get("name").getAsString() : "texture" + model.textures.size();
                byte[] png = null;
                if (source.startsWith("data:image/png;base64,")) {
                    png = Base64.getDecoder().decode(source.substring(source.indexOf(',') + 1));
                } else {
                    model.problems.add("texture " + name + " has no embedded PNG");
                }
                model.textures.add(new Texture(name, png));
                uvSizes.add(new float[]{
                        t.has("uv_width") ? t.get("uv_width").getAsFloat() : resW,
                        t.has("uv_height") ? t.get("uv_height").getAsFloat() : resH});
            }
            Map<String, JsonObject> elements = byUuid(array(root, "elements"));
            Map<String, JsonObject> groups = byUuid(array(root, "groups"));
            for (JsonElement e : array(root, "outliner")) model.walk(e, null, elements, groups, uvSizes);
            model.measure();
            return model;
        } catch (RuntimeException e) {
            throw new IOException("invalid bbmodel: " + e.getMessage(), e);
        }
    }

    private void walk(JsonElement entry, Node parent, Map<String, JsonObject> elements,
                      Map<String, JsonObject> groups, List<float[]> uvSizes) {
        if (entry.isJsonPrimitive()) {
            JsonObject element = elements.get(entry.getAsString());
            if (element == null) problems.add("outliner refers to missing element " + entry.getAsString());
            else element(element, parent, uvSizes);
            return;
        }
        JsonObject inline = entry.getAsJsonObject();
        JsonObject group = inline.has("uuid") && groups.containsKey(inline.get("uuid").getAsString())
                ? groups.get(inline.get("uuid").getAsString()) : inline;
        String name = group.has("name") ? group.get("name").getAsString() : "group";
        String base = name.toLowerCase(Locale.ROOT).replaceAll("[^a-z0-9_]+", "_"), id = base;
        for (int i = 2; nodes.containsKey(id); i++) id = base + "_" + i;
        if (!id.equals(base)) problems.add("duplicate component name " + base + ", renamed to " + id);
        Node node = new Node(id, role(name), parent, vec(group, "origin"), vec(group, "rotation"));
        nodes.put(id, node);
        for (JsonElement child : array(inline, "children")) walk(child, node, elements, groups, uvSizes);
    }

    public static String role(String name) {
        return switch (name.toLowerCase(Locale.ROOT).replaceAll("[^a-z]", "")) {
            case "head" -> "head";
            case "rightarm", "armright", "rightupperarm", "upperarmright" -> "arm_right";
            case "leftarm", "armleft", "leftupperarm", "upperarmleft" -> "arm_left";
            case "rightleg", "legright", "rightupperleg", "upperlegright" -> "leg_right";
            case "leftleg", "legleft", "leftupperleg", "upperlegleft" -> "leg_left";
            default -> "";
        };
    }

    private void element(JsonObject e, Node node, List<float[]> uvSizes) {
        if (off(e, "visibility") || off(e, "export")) return;
        String name = e.has("name") ? e.get("name").getAsString() : "element";
        String type = e.has("type") ? e.get("type").getAsString() : "cube";
        if (type.equals("cube") && e.has("from") && e.has("to")) cube(e, node, uvSizes);
        else if (type.equals("mesh")) mesh(e, node, uvSizes, name);
        else problems.add("unsupported element type " + type + " (" + name + ")");
    }

    private void cube(JsonObject c, Node node, List<float[]> uvSizes) {
        cubes++;
        float inflate = c.has("inflate") ? c.get("inflate").getAsFloat() : 0;
        Vector3f a = vec(c, "from").sub(inflate, inflate, inflate);
        Vector3f b = vec(c, "to").add(inflate, inflate, inflate);
        Vector3f o = vec(c, "origin");
        Matrix4f m = rotate(new Matrix4f().translate(o), vec(c, "rotation")).translate(-o.x, -o.y, -o.z);
        for (var entry : c.getAsJsonObject("faces").entrySet()) {
            JsonObject f = entry.getValue().getAsJsonObject();
            int texture = texture(f);
            if (texture < 0) continue;
            JsonArray r = f.getAsJsonArray("uv");
            float w = uvSizes.get(texture)[0], h = uvSizes.get(texture)[1];
            float u1 = r.get(0).getAsFloat() / w, v1 = r.get(1).getAsFloat() / h;
            float u2 = r.get(2).getAsFloat() / w, v2 = r.get(3).getAsFloat() / h;
            float[][] uv = {{u1, v1}, {u1, v2}, {u2, v2}, {u2, v1}};
            int turns = f.has("rotation") ? Math.floorMod(f.get("rotation").getAsInt() / 90, 4) : 0;
            float[][] turned = new float[4][];
            for (int i = 0; i < 4; i++) turned[i] = uv[(i + turns) % 4];
            Vector3f[] corners = box(entry.getKey(), a, b);
            for (Vector3f corner : corners) m.transformPosition(corner);
            add(corners, turned, texture, -1, node);
        }
    }

    private void mesh(JsonObject e, Node node, List<float[]> uvSizes, String name) {
        meshes++;
        Matrix4f m = rotate(new Matrix4f().translate(vec(e, "origin")), vec(e, "rotation"));
        Map<String, Vector3f> vertices = new HashMap<>();
        for (var v : e.getAsJsonObject("vertices").entrySet()) {
            vertices.put(v.getKey(), m.transformPosition(vector(v.getValue().getAsJsonArray())));
        }
        for (var entry : e.getAsJsonObject("faces").entrySet()) {
            JsonObject f = entry.getValue().getAsJsonObject();
            int texture = texture(f);
            if (texture < 0) continue;
            List<String> keys = new ArrayList<>();
            for (JsonElement k : array(f, "vertices")) keys.add(k.getAsString());
            if (keys.size() < 3) continue;
            if (keys.size() > 4 || !vertices.keySet().containsAll(keys)) {
                problems.add("mesh " + name + " has an unsupported or broken face " + entry.getKey());
                continue;
            }
            if (keys.size() == 4) keys = untangle(keys, vertices);
            Vector3f[] corners = new Vector3f[keys.size()];
            float[][] uv = new float[keys.size()][];
            JsonObject uvs = f.has("uv") ? f.getAsJsonObject("uv") : new JsonObject();
            for (int i = 0; i < keys.size(); i++) {
                corners[i] = new Vector3f(vertices.get(keys.get(i)));
                JsonArray p = uvs.has(keys.get(i)) ? uvs.getAsJsonArray(keys.get(i)) : null;
                if (p == null) problems.add("mesh " + name + " lacks UV for a vertex");
                uv[i] = p == null ? new float[]{0, 0} : new float[]{
                        p.get(0).getAsFloat() / uvSizes.get(texture)[0], p.get(1).getAsFloat() / uvSizes.get(texture)[1]};
            }
            add(corners, uv, texture, -1, node);
        }
    }

    /** Blockbench may store a quad's corners out of order; this mirrors its re-sorting. */
    private static List<String> untangle(List<String> k, Map<String, Vector3f> v) {
        Vector3f a = v.get(k.get(0)), b = v.get(k.get(1)), c = v.get(k.get(2)), d = v.get(k.get(3));
        if (separates(b, c, a, d)) return List.of(k.get(2), k.get(0), k.get(1), k.get(3));
        if (separates(a, b, c, d)) return List.of(k.get(0), k.get(2), k.get(1), k.get(3));
        return k;
    }

    /** True if p and q lie on opposite sides of the line through the edge. */
    private static boolean separates(Vector3f start, Vector3f end, Vector3f p, Vector3f q) {
        Vector3f edge = new Vector3f(end).sub(start);
        Vector3f one = new Vector3f(edge).cross(new Vector3f(p).sub(start));
        Vector3f two = new Vector3f(edge).cross(new Vector3f(q).sub(start));
        return one.dot(two) < 0;
    }

    private int texture(JsonObject face) {
        if (!face.has("texture") || face.get("texture").isJsonNull()) return -1;
        int index = face.get("texture").getAsInt();
        if (index < 0 || index >= textures.size()) {
            problems.add("face refers to missing texture " + index);
            return -1;
        }
        return index;
    }

    private void add(Vector3f[] p, float[][] uv, int texture, int color, Node node) {
        Vector3f normal = new Vector3f(p[1]).sub(p[0]).cross(new Vector3f(p[2]).sub(p[0]));
        if (!(normal.lengthSquared() > 1e-9f)) return;
        faces.add(new Face(p, uv, normal.normalize(), texture, color, node));
    }

    private static Vector3f[] box(String side, Vector3f a, Vector3f b) {
        float x1 = a.x, y1 = a.y, z1 = a.z, x2 = b.x, y2 = b.y, z2 = b.z;
        float[][] p = switch (side) {
            case "north" -> new float[][]{{x2, y2, z1}, {x2, y1, z1}, {x1, y1, z1}, {x1, y2, z1}};
            case "south" -> new float[][]{{x1, y2, z2}, {x1, y1, z2}, {x2, y1, z2}, {x2, y2, z2}};
            case "east" -> new float[][]{{x2, y2, z2}, {x2, y1, z2}, {x2, y1, z1}, {x2, y2, z1}};
            case "west" -> new float[][]{{x1, y2, z1}, {x1, y1, z1}, {x1, y1, z2}, {x1, y2, z2}};
            case "up" -> new float[][]{{x1, y2, z1}, {x1, y2, z2}, {x2, y2, z2}, {x2, y2, z1}};
            default -> new float[][]{{x1, y1, z2}, {x1, y1, z1}, {x2, y1, z1}, {x2, y1, z2}};
        };
        Vector3f[] corners = new Vector3f[4];
        for (int i = 0; i < 4; i++) corners[i] = new Vector3f(p[i][0], p[i][1], p[i][2]);
        return corners;
    }

    /** Plain grey mannequin shown when an asset has no usable model. */
    public static Model placeholder() {
        Model m = new Model();
        m.part("head", 0, 24, -4, 24, -4, 4, 32, 4, 0xFFBDBDBD);
        m.part("body", 0, 12, -4, 12, -2, 4, 24, 2, 0xFF7A7A7A);
        m.part("right_arm", 5, 22, 4, 12, -2, 7, 24, 2, 0xFF9E9E9E);
        m.part("left_arm", -5, 22, -7, 12, -2, -4, 24, 2, 0xFF9E9E9E);
        m.part("right_leg", 2, 12, 0, 0, -2, 4, 12, 2, 0xFF555555);
        m.part("left_leg", -2, 12, -4, 0, -2, 0, 12, 2, 0xFF606060);
        m.measure();
        return m;
    }

    private void part(String name, float ox, float oy, float x1, float y1, float z1,
                      float x2, float y2, float z2, int color) {
        Node node = new Node(name, role(name), null, new Vector3f(ox, oy, 0), new Vector3f());
        nodes.put(name, node);
        float[][] uv = {{0, 0}, {0, 1}, {1, 1}, {1, 0}};
        for (String side : new String[]{"north", "south", "east", "west", "up", "down"}) {
            add(box(side, new Vector3f(x1, y1, z1), new Vector3f(x2, y2, z2)), uv, -1, color, node);
        }
    }

    /** Rest-pose bounds, including group rotations. */
    private void measure() {
        if (faces.isEmpty()) return;
        min.set(Float.MAX_VALUE);
        max.set(-Float.MAX_VALUE);
        Map<Node, Matrix4f> cache = new HashMap<>();
        Vector3f p = new Vector3f();
        for (Face face : faces) {
            Matrix4f m = transform(face.node(), n -> null, cache);
            for (Vector3f corner : face.corners()) {
                m.transformPosition(corner, p);
                min.min(p);
                max.max(p);
            }
        }
    }

    /** Extra movement of one component: degrees, pixels and scale factors. */
    public record Motion(Vector3f rotation, Vector3f position, Vector3f scale) {}

    public static Matrix4f transform(Node node, java.util.function.Function<Node, Motion> motion, Map<Node, Matrix4f> cache) {
        if (node == null) return new Matrix4f();
        Matrix4f known = cache.get(node);
        if (known != null) return known;
        Matrix4f m = new Matrix4f(transform(node.parent(), motion, cache));
        Motion extra = motion.apply(node);
        Vector3f o = node.origin(), r = new Vector3f(node.rotation());
        m.translate(o);
        if (extra != null) {
            m.translate(extra.position());
            r.add(extra.rotation());
        }
        rotate(m, r);
        if (extra != null) m.scale(extra.scale());
        m.translate(-o.x, -o.y, -o.z);
        cache.put(node, m);
        return m;
    }

    private static Matrix4f rotate(Matrix4f m, Vector3f degrees) {
        return m.rotateZYX((float) Math.toRadians(degrees.z), (float) Math.toRadians(degrees.y),
                (float) Math.toRadians(degrees.x));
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
        return o.has(key) ? vector(o.getAsJsonArray(key)) : new Vector3f();
    }

    private static Vector3f vector(JsonArray a) {
        Vector3f v = new Vector3f(a.get(0).getAsFloat(), a.get(1).getAsFloat(), a.get(2).getAsFloat());
        if (!v.isFinite()) throw new IllegalArgumentException("non-finite coordinate");
        return v;
    }
}
