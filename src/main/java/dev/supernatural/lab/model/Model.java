package dev.supernatural.lab.model;

import com.google.gson.*;
import org.joml.Matrix3f;
import org.joml.Matrix4f;
import org.joml.Vector3f;

import javax.imageio.ImageIO;
import java.awt.image.BufferedImage;
import java.io.ByteArrayInputStream;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.*;

/**
 * Common internal model representation. Geometry is stored in Blockbench pixel units (16 = one
 * block), Y up, models facing north (-Z), attached to a parent-child tree of nodes.
 */
public final class Model {
    /**
     * A named component. Its id is the sanitised Blockbench group name. Blockbench uses origin as
     * the rotation pivot; translation and scale are available for formats with full TRS nodes.
     */
    public record Node(String id, String role, Node parent, Vector3f origin, Vector3f rotation,
                       Vector3f translation, Vector3f scale, boolean visible) {
        public Node(String id, String role, Node parent, Vector3f origin, Vector3f rotation,
                    Vector3f translation, Vector3f scale) {
            this(id, role, parent, origin, rotation, translation, scale, true);
        }

        public Node(String id, String role, Node parent, Vector3f origin, Vector3f rotation) {
            this(id, role, parent, origin, rotation, new Vector3f(), new Vector3f(1), true);
        }
    }

    /** Three or four corners, counter-clockwise seen from outside. Element rotation is already applied. */
    public record Face(Vector3f[] corners, float[][] uv, Vector3f normal, int texture, int color, Node node) {}
    public record Texture(String name, byte[] png) {}
    public record Motion(Vector3f rotation, Vector3f position, Vector3f scale) {
        public static final Motion NONE = new Motion(new Vector3f(), new Vector3f(), new Vector3f(1));
    }

    public final List<Face> faces = new ArrayList<>();
    public final List<Texture> textures = new ArrayList<>();
    public final Map<String, Node> nodes = new LinkedHashMap<>();
    public final List<String> problems = new ArrayList<>();
    public final Vector3f min = new Vector3f(), max = new Vector3f();
    public int cubes, meshes;

    public static Model load(Path path) throws IOException {
        return parse(Files.readString(path), path.toAbsolutePath().getParent());
    }

    public static Model parse(String text) throws IOException {
        return parse(text, null);
    }

    public static Model parse(String text, Path baseDir) throws IOException {
        JsonElement parsed;
        try {
            parsed = JsonParser.parseString(text);
        } catch (RuntimeException e) {
            throw new IOException("invalid bbmodel JSON: " + e.getMessage(), e);
        }
        if (!parsed.isJsonObject()) throw new IOException("invalid bbmodel: root must be a JSON object");
        try {
            JsonObject root = parsed.getAsJsonObject();
            Model model = new Model();
            float resW = 16, resH = 16;
            if (root.has("resolution")) {
                JsonElement resolution = root.get("resolution");
                if (resolution.isJsonObject()) {
                    float w = floatOr(resolution.getAsJsonObject(), "width", 16, model.problems, "resolution width");
                    float h = floatOr(resolution.getAsJsonObject(), "height", 16, model.problems, "resolution height");
                    if (w > 0 && h > 0) {
                        resW = w;
                        resH = h;
                    } else {
                        model.problems.add("resolution must be above 0");
                    }
                } else {
                    model.problems.add("resolution must be an object");
                }
            }
            List<float[]> uvSizes = new ArrayList<>();
            JsonArray textureArray = arrayOrProblem(root, "textures", model.problems, true);
            for (JsonElement e : textureArray) {
                if (!e.isJsonObject()) {
                    model.problems.add("texture entry must be an object");
                    model.textures.add(new Texture("texture" + model.textures.size(), null));
                    uvSizes.add(new float[]{resW, resH});
                    continue;
                }
                JsonObject t = e.getAsJsonObject();
                String source = t.has("source") && t.get("source").isJsonPrimitive()
                        ? t.get("source").getAsString() : "";
                String name = t.has("name") && t.get("name").isJsonPrimitive()
                        ? t.get("name").getAsString() : "texture" + model.textures.size();
                byte[] png = null;
                if (source.startsWith("data:image/png;base64,")) {
                    try {
                        png = Base64.getDecoder().decode(source.substring(source.indexOf(',') + 1));
                    } catch (IllegalArgumentException bad) {
                        model.problems.add("texture " + name + " has invalid PNG base64");
                    }
                } else if (!source.isBlank()) {
                    if (baseDir == null) {
                        model.problems.add("texture " + name + " references external file " + source
                                + " without a model folder");
                    } else {
                        try {
                            Path base = baseDir.toAbsolutePath().normalize();
                            Path file = base.resolve(source).normalize();
                            if (!file.startsWith(base) || !Files.isRegularFile(file)) {
                                model.problems.add("texture " + name + " file not found: " + source);
                            } else {
                                png = Files.readAllBytes(file);
                            }
                        } catch (IOException | RuntimeException bad) {
                            model.problems.add("texture " + name + " could not be read: " + bad.getMessage());
                        }
                    }
                } else {
                    model.problems.add("texture " + name + " has no source");
                }
                if (png != null && png.length == 0) {
                    model.problems.add("texture " + name + " is empty");
                    png = null;
                } else if (png != null && !validPng(png)) {
                    model.problems.add("texture " + name + " is not a valid PNG image");
                    png = null;
                } else if (png != null && !decodablePng(png)) {
                    model.problems.add("texture " + name + " could not be decoded as a PNG image");
                    png = null;
                }
                model.textures.add(new Texture(name, png));
                float uvW = t.has("uv_width") ? floatOr(t, "uv_width", resW, model.problems, "texture " + name + " uv_width") : resW;
                float uvH = t.has("uv_height") ? floatOr(t, "uv_height", resH, model.problems, "texture " + name + " uv_height") : resH;
                if (!(uvW > 0) || !(uvH > 0)) {
                    model.problems.add("texture " + name + " UV size must be above 0");
                    uvW = resW;
                    uvH = resH;
                }
                uvSizes.add(new float[]{uvW, uvH});
            }
            Map<String, JsonObject> elements = byUuid(arrayOrProblem(root, "elements", model.problems, true), "element", model.problems);
            Map<String, JsonObject> groups = byUuid(arrayOrProblem(root, "groups", model.problems, false), "group", model.problems);
            Set<String> seen = new HashSet<>();
            for (JsonElement e : arrayOrProblem(root, "outliner", model.problems, true)) {
                model.walk(e, null, elements, groups, uvSizes, seen);
            }
            for (var entry : elements.entrySet()) {
                if (seen.add(entry.getKey())) {
                    model.problems.add("element " + nameOf(entry.getValue(), "element") + " is not in the outliner");
                    model.element(entry.getValue(), null, uvSizes);
                }
            }
            model.measure();
            return model;
        } catch (RuntimeException e) {
            throw new IOException("invalid bbmodel: " + e.getMessage(), e);
        }
    }

    private void walk(JsonElement entry, Node parent, Map<String, JsonObject> elements,
                      Map<String, JsonObject> groups, List<float[]> uvSizes, Set<String> seen) {
        if (entry == null || entry.isJsonNull()) {
            problems.add("outliner contains a null entry");
            return;
        }
        if (entry.isJsonPrimitive()) {
            String uuid = entry.getAsString();
            JsonObject element = elements.get(uuid);
            if (element == null) problems.add("outliner refers to missing element " + uuid);
            else if (seen.add(uuid)) element(element, parent, uvSizes);
            else problems.add("outliner refers to element " + uuid + " more than once");
            return;
        }
        if (!entry.isJsonObject()) {
            problems.add("outliner entry must be a group object or element UUID");
            return;
        }
        JsonObject inline = entry.getAsJsonObject();
        JsonObject group = inline.has("uuid") && inline.get("uuid").isJsonPrimitive()
                && groups.containsKey(inline.get("uuid").getAsString())
                ? groups.get(inline.get("uuid").getAsString()) : inline;
        String name = nameOf(group, "group");
        String base = name.toLowerCase(Locale.ROOT).replaceAll("[^a-z0-9_]+", "_");
        if (base.isEmpty()) base = "group";
        String id = base;
        for (int i = 2; nodes.containsKey(id); i++) id = base + "_" + i;
        if (!id.equals(base)) problems.add("duplicate component name " + base + ", renamed to " + id);
        Vector3f origin = vecSafe(group, "origin", new Vector3f(), problems, "component " + id + " origin");
        Vector3f rotation = vecSafe(group, "rotation", new Vector3f(), problems, "component " + id + " rotation");
        Vector3f translation = vecSafe(group, "translation", new Vector3f(), problems, "component " + id + " translation");
        Vector3f scale = vecSafe(group, "scale", new Vector3f(1), problems, "component " + id + " scale");
        if (scale.x == 0 || scale.y == 0 || scale.z == 0) {
            problems.add("component " + id + " has a zero scale axis");
            scale.set(1);
        }
        boolean visible = true;
        if (group.has("visibility")) {
            JsonElement visibility = group.get("visibility");
            if (visibility.isJsonPrimitive() && visibility.getAsJsonPrimitive().isBoolean()) {
                visible = visibility.getAsBoolean();
            } else {
                problems.add("component " + id + " visibility must be true or false");
            }
        }
        Node node = new Node(id, role(name), parent, origin, rotation, translation, scale, visible);
        nodes.put(id, node);
        JsonObject childrenSource = inline.has("children") ? inline : group;
        for (JsonElement child : arrayOrProblem(childrenSource, "children", problems, false)) {
            walk(child, node, elements, groups, uvSizes, seen);
        }
    }

    public static String role(String name) {
        return switch (name.toLowerCase(Locale.ROOT).replaceAll("[^a-z]", "")) {
            case "head" -> "head";
            case "body", "torso" -> "body";
            case "neck" -> "neck";
            case "rightarm", "armright", "rightupperarm", "upperarmright", "rightarmupper" -> "arm_right";
            case "leftarm", "armleft", "leftupperarm", "upperarmleft", "leftarmupper" -> "arm_left";
            case "righthand", "handright" -> "hand_right";
            case "lefthand", "handleft" -> "hand_left";
            case "rightleg", "legright", "rightupperleg", "upperlegright", "rightlegupper" -> "leg_right";
            case "leftleg", "legleft", "leftupperleg", "upperlegleft", "leftlegupper" -> "leg_left";
            case "rightfoot", "footright" -> "foot_right";
            case "leftfoot", "footleft" -> "foot_left";
            default -> "";
        };
    }

    private void element(JsonObject e, Node node, List<float[]> uvSizes) {
        String name = nameOf(e, "element");
        if (off(e, "visibility", problems, "element " + name)
                || off(e, "export", problems, "element " + name)) return;
        String type = e.has("type") && e.get("type").isJsonPrimitive() ? e.get("type").getAsString() : "cube";
        switch (type) {
            case "cube" -> {
                if (!e.has("from") || !e.has("to")) {
                    problems.add("cube " + name + " is missing from/to");
                    return;
                }
                cube(e, node, uvSizes, name);
            }
            case "mesh" -> mesh(e, node, uvSizes, name);
            default -> problems.add("unsupported element type " + type + " (" + name + ")");
        }
    }

    private void cube(JsonObject c, Node node, List<float[]> uvSizes, String name) {
        cubes++;
        float inflate = c.has("inflate") ? floatOr(c, "inflate", 0, problems, "cube " + name + " inflate") : 0;
        Vector3f from = vecSafe(c, "from", null, problems, "cube " + name + " from");
        Vector3f to = vecSafe(c, "to", null, problems, "cube " + name + " to");
        if (from == null || to == null) return;
        Vector3f a = from.sub(inflate, inflate, inflate);
        Vector3f b = to.add(inflate, inflate, inflate);
        Vector3f o = vecSafe(c, "origin", new Vector3f(), problems, "cube " + name + " origin");
        Vector3f rotation = vecSafe(c, "rotation", new Vector3f(), problems, "cube " + name + " rotation");
        Matrix4f m = new Matrix4f().translate(o);
        rotate(m, rotation);
        m.translate(-o.x, -o.y, -o.z);
        if (!c.has("faces") || !c.get("faces").isJsonObject()) {
            problems.add("cube " + name + " has no faces object");
            return;
        }
        // Blockbench's element-level "color" is an outliner marker index (0 = none), not a tint.
        for (var entry : c.getAsJsonObject("faces").entrySet()) {
            String side = entry.getKey().toLowerCase(Locale.ROOT);
            if (!List.of("north", "south", "east", "west", "up", "down").contains(side)) {
                problems.add("cube " + name + " has unknown face " + entry.getKey());
                continue;
            }
            if (!entry.getValue().isJsonObject()) {
                problems.add("cube " + name + " face " + side + " must be an object");
                continue;
            }
            JsonObject f = entry.getValue().getAsJsonObject();
            int texture = texture(f, name + " face " + side);
            if (texture == -2) continue; // reported invalid index
            int faceColor = colorOf(f, -1);
            float[] rect = uvRect(f, name + " face " + side);
            if (rect == null) continue;
            float w = (texture < 0 ? 1 : uvSizes.get(texture)[0]), h = (texture < 0 ? 1 : uvSizes.get(texture)[1]);
            float[][] uv = {{rect[0] / w, rect[1] / h}, {rect[0] / w, rect[3] / h},
                    {rect[2] / w, rect[3] / h}, {rect[2] / w, rect[1] / h}};
            int turns = f.has("rotation") ? Math.floorMod(intOr(f, "rotation", 0, problems, "cube " + name + " UV rotation") / 90, 4) : 0;
            if (turns != 0) {
                float[][] turned = new float[4][];
                for (int i = 0; i < 4; i++) turned[i] = uv[(i + turns) % 4];
                uv = turned;
            }
            Vector3f[] corners = box(side, a, b);
            for (Vector3f corner : corners) m.transformPosition(corner);
            add(corners, uv, texture, faceColor, node, "cube " + name + " face " + side);
        }
    }

    private void mesh(JsonObject e, Node node, List<float[]> uvSizes, String name) {
        meshes++;
        if (!e.has("vertices") || !e.get("vertices").isJsonObject()) {
            problems.add("mesh " + name + " has no vertices object");
            return;
        }
        if (!e.has("faces") || !e.get("faces").isJsonObject()) {
            problems.add("mesh " + name + " has no faces object");
            return;
        }
        Vector3f origin = vecSafe(e, "origin", new Vector3f(), problems, "mesh " + name + " origin");
        Vector3f rotation = vecSafe(e, "rotation", new Vector3f(), problems, "mesh " + name + " rotation");
        Matrix4f m = new Matrix4f().translate(origin);
        rotate(m, rotation);
        Map<String, Vector3f> vertices = new HashMap<>();
        for (var v : e.getAsJsonObject("vertices").entrySet()) {
            if (!v.getValue().isJsonArray()) {
                problems.add("mesh " + name + " vertex " + v.getKey() + " must be an array");
                continue;
            }
            Vector3f parsed = vectorOrNull(v.getValue().getAsJsonArray());
            if (parsed == null) problems.add("mesh " + name + " vertex " + v.getKey() + " is not finite 3D coordinates");
            else vertices.put(v.getKey(), m.transformPosition(parsed));
        }
        // Element-level "color" is an outliner marker, not a tint; only per-face colors apply.
        for (var entry : e.getAsJsonObject("faces").entrySet()) {
            if (!entry.getValue().isJsonObject()) {
                problems.add("mesh " + name + " face " + entry.getKey() + " must be an object");
                continue;
            }
            JsonObject f = entry.getValue().getAsJsonObject();
            String faceName = "mesh " + name + " face " + entry.getKey();
            int texture = texture(f, faceName);
            if (texture == -2) continue;
            if (!f.has("vertices") || !f.get("vertices").isJsonArray()) {
                problems.add(faceName + " has no vertex list");
                continue;
            }
            List<String> keys = new ArrayList<>();
            for (JsonElement k : f.getAsJsonArray("vertices")) {
                if (!k.isJsonPrimitive()) {
                    problems.add(faceName + " has a non-string vertex reference");
                    continue;
                }
                keys.add(k.getAsString());
            }
            if (keys.size() < 3) {
                problems.add(faceName + " has fewer than three vertices");
                continue;
            }
            if (keys.size() > 4) {
                problems.add(faceName + " has an unsupported " + keys.size() + "-vertex polygon (only triangles and quads)");
                continue;
            }
            if (!vertices.keySet().containsAll(keys)) {
                problems.add(faceName + " refers to a missing vertex");
                continue;
            }
            if (keys.size() == 4) keys = untangle(keys, vertices);
            Vector3f[] corners = new Vector3f[keys.size()];
            float[][] uv = new float[keys.size()][];
            JsonObject uvs = f.has("uv") && f.get("uv").isJsonObject() ? f.getAsJsonObject("uv") : new JsonObject();
            boolean uvOk = true;
            for (int i = 0; i < keys.size(); i++) {
                corners[i] = new Vector3f(vertices.get(keys.get(i)));
                JsonElement p = uvs.get(keys.get(i));
                if (p == null || !p.isJsonArray() || p.getAsJsonArray().size() < 2) {
                    problems.add(faceName + " lacks UV for a vertex");
                    uvOk = false;
                    uv[i] = new float[]{0, 0};
                    continue;
                }
                float u = floatValue(p.getAsJsonArray().get(0), Float.NaN);
                float v = floatValue(p.getAsJsonArray().get(1), Float.NaN);
                if (!Float.isFinite(u) || !Float.isFinite(v)) {
                    problems.add(faceName + " has non-finite UV coordinates");
                    uvOk = false;
                    uv[i] = new float[]{0, 0};
                    continue;
                }
                float w = texture < 0 ? 1 : uvSizes.get(texture)[0];
                float h = texture < 0 ? 1 : uvSizes.get(texture)[1];
                uv[i] = new float[]{u / w, v / h};
            }
            if (!uvOk && texture >= 0) {
                // keep the face with zero UVs as a visible fallback, but the problem is reported above
            }
            add(corners, uv, texture, colorOf(f, -1), node, faceName);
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

    private int texture(JsonObject face, String where) {
        if (!face.has("texture") || face.get("texture").isJsonNull()) return -1;
        if (!face.get("texture").isJsonPrimitive()) {
            problems.add(where + " texture must be an index or null");
            return -2;
        }
        try {
            int index = face.get("texture").getAsInt();
            if (index < 0 || index >= textures.size()) {
                problems.add(where + " refers to missing texture " + index);
                return -2;
            }
            return index;
        } catch (RuntimeException bad) {
            problems.add(where + " texture index is not a number");
            return -2;
        }
    }

    private float[] uvRect(JsonObject face, String where) {
        if (!face.has("uv") || !face.get("uv").isJsonArray()) {
            problems.add(where + " lacks UV coordinates");
            return null;
        }
        JsonArray r = face.getAsJsonArray("uv");
        if (r.size() < 4) {
            problems.add(where + " UV must have four numbers");
            return null;
        }
        float[] out = new float[4];
        for (int i = 0; i < 4; i++) {
            out[i] = floatValue(r.get(i), Float.NaN);
            if (!Float.isFinite(out[i])) {
                problems.add(where + " has invalid UV coordinates");
                return null;
            }
        }
        return out;
    }

    private int colorOf(JsonObject o, int fallback) {
        if (!o.has("color")) return fallback;
        JsonElement e = o.get("color");
        if (!e.isJsonPrimitive()) return fallback;
        try {
            int value = e.getAsInt();
            // 0 is Blockbench's unset/default value (including cube marker colour); it must not
            // become opaque black. Any non-zero face colour is treated as an ARGB tint.
            if (value == 0) return fallback;
            if ((value & 0xFF000000) == 0) value |= 0xFF000000;
            return value;
        } catch (RuntimeException bad) {
            problems.add("element has a non-numeric colour");
            return fallback;
        }
    }

    private void add(Vector3f[] p, float[][] uv, int texture, int color, Node node, String where) {
        Vector3f normal = new Vector3f(p[1]).sub(p[0]).cross(new Vector3f(p[2]).sub(p[0]));
        if (!(normal.lengthSquared() > 1e-9f)) {
            problems.add(where + " is degenerate (zero area)");
            return;
        }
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

    private static final Model PLACEHOLDER = placeholderModel();

    /** Plain grey mannequin shown when an asset has no usable model. Shared and immutable after build. */
    public static Model placeholder() {
        return PLACEHOLDER;
    }

    private static Model placeholderModel() {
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
            add(box(side, new Vector3f(x1, y1, z1), new Vector3f(x2, y2, z2)), uv, -1, color, node, name);
        }
    }

    /** Rest-pose bounds, including group rotations, translations and scales. */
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

    public static Matrix4f transform(Node node, java.util.function.Function<Node, Motion> motion, Map<Node, Matrix4f> cache) {
        if (node == null) return new Matrix4f();
        Matrix4f known = cache.get(node);
        if (known != null) return known;
        Matrix4f m = new Matrix4f(transform(node.parent(), motion, cache));
        Motion extra = motion == null ? null : motion.apply(node);
        Vector3f o = node.origin();
        Vector3f translation = new Vector3f(node.translation());
        Vector3f rotation = new Vector3f(node.rotation());
        Vector3f scale = new Vector3f(node.scale());
        if (extra != null && extra.position() != null && extra.rotation() != null && extra.scale() != null) {
            translation.add(extra.position());
            rotation.add(extra.rotation());
            scale.mul(extra.scale());
        }
        m.translate(o);
        m.translate(translation);
        rotate(m, rotation);
        m.scale(scale);
        m.translate(-o.x, -o.y, -o.z);
        cache.put(node, m);
        return m;
    }

    /** Local translation * rotation * scale matrix, matching {@link #transform}. */
    public static Matrix4f local(Vector3f position, Vector3f rotationDegrees, Vector3f scale) {
        Matrix4f m = new Matrix4f().translate(position == null ? 0 : position.x,
                position == null ? 0 : position.y, position == null ? 0 : position.z);
        rotate(m, rotationDegrees == null ? new Vector3f() : rotationDegrees);
        return m.scale(scale == null ? 1 : scale.x, scale == null ? 1 : scale.y, scale == null ? 1 : scale.z);
    }

    public static Matrix4f rotate(Matrix4f m, Vector3f degrees) {
        return m.rotateZYX((float) Math.toRadians(degrees.z), (float) Math.toRadians(degrees.y),
                (float) Math.toRadians(degrees.x));
    }

    /** Inverse-transpose of a transform's upper-left 3x3, for normals under non-uniform scale. */
    public static Matrix3f normalMatrix(Matrix4f transform) {
        Matrix3f normal = new Matrix3f(transform);
        if (Math.abs(normal.determinant()) > 1e-12f) normal.invert().transpose();
        else normal.identity();
        return normal;
    }

    /** Checks the PNG signature and IHDR header, then actually decodes the pixel data. */
    private static boolean validPng(byte[] data) {
        if (data.length < 24) return false;
        byte[] signature = {(byte) 0x89, 0x50, 0x4E, 0x47, 0x0D, 0x0A, 0x1A, 0x0A};
        for (int i = 0; i < signature.length; i++) if (data[i] != signature[i]) return false;
        if (data[12] != 'I' || data[13] != 'H' || data[14] != 'D' || data[15] != 'R') return false;
        int width = ((data[16] & 255) << 24) | ((data[17] & 255) << 16) | ((data[18] & 255) << 8) | (data[19] & 255);
        int height = ((data[20] & 255) << 24) | ((data[21] & 255) << 16) | ((data[22] & 255) << 8) | (data[23] & 255);
        return width > 0 && height > 0;
    }

    private static boolean decodablePng(byte[] data) {
        try {
            BufferedImage image = ImageIO.read(new ByteArrayInputStream(data));
            return image != null && image.getWidth() > 0 && image.getHeight() > 0;
        } catch (IOException | RuntimeException e) {
            return false;
        }
    }

    private static boolean off(JsonObject o, String key, List<String> problems, String where) {
        if (!o.has(key)) return false;
        JsonElement e = o.get(key);
        if (!e.isJsonPrimitive() || !e.getAsJsonPrimitive().isBoolean()) {
            problems.add(where + " " + key + " must be true or false");
            return false;
        }
        return !e.getAsBoolean();
    }

    private static JsonArray arrayOrProblem(JsonObject o, String key, List<String> problems, boolean required) {
        if (!o.has(key) || o.get(key).isJsonNull()) {
            if (required) problems.add("missing " + key + " array");
            return new JsonArray();
        }
        if (!o.get(key).isJsonArray()) {
            problems.add(key + " must be an array");
            return new JsonArray();
        }
        return o.getAsJsonArray(key);
    }

    private static Map<String, JsonObject> byUuid(JsonArray array, String kind, List<String> problems) {
        Map<String, JsonObject> map = new LinkedHashMap<>();
        int index = 0;
        for (JsonElement e : array) {
            index++;
            if (!e.isJsonObject()) {
                problems.add(kind + " entry " + index + " must be an object");
                continue;
            }
            JsonObject o = e.getAsJsonObject();
            if (!o.has("uuid") || !o.get("uuid").isJsonPrimitive()) {
                problems.add(kind + " " + nameOf(o, String.valueOf(index)) + " has no uuid");
                continue;
            }
            String uuid = o.get("uuid").getAsString();
            if (map.putIfAbsent(uuid, o) != null) {
                problems.add("duplicate " + kind + " uuid " + uuid);
            }
        }
        return map;
    }

    private static String nameOf(JsonObject o, String fallback) {
        return o.has("name") && o.get("name").isJsonPrimitive() ? o.get("name").getAsString() : fallback;
    }

    private static Vector3f vecSafe(JsonObject o, String key, Vector3f fallback, List<String> problems, String where) {
        if (!o.has(key) || o.get(key).isJsonNull()) return fallback == null ? null : new Vector3f(fallback);
        if (!o.get(key).isJsonArray()) {
            problems.add(where + " must be three numbers");
            return fallback == null ? null : new Vector3f(fallback);
        }
        Vector3f parsed = vectorOrNull(o.getAsJsonArray(key));
        if (parsed == null) {
            problems.add(where + " must be three finite numbers");
            return fallback == null ? null : new Vector3f(fallback);
        }
        return parsed;
    }

    private static Vector3f vectorOrNull(JsonArray a) {
        if (a.size() < 3) return null;
        float x = floatValue(a.get(0), Float.NaN);
        float y = floatValue(a.get(1), Float.NaN);
        float z = floatValue(a.get(2), Float.NaN);
        if (!Float.isFinite(x) || !Float.isFinite(y) || !Float.isFinite(z)) return null;
        return new Vector3f(x, y, z);
    }

    private static float floatOr(JsonObject o, String key, float fallback, List<String> problems, String where) {
        if (!o.has(key)) return fallback;
        float value = floatValue(o.get(key), Float.NaN);
        if (!Float.isFinite(value)) {
            problems.add(where + " must be a finite number");
            return fallback;
        }
        return value;
    }

    private static int intOr(JsonObject o, String key, int fallback, List<String> problems, String where) {
        if (!o.has(key)) return fallback;
        try {
            return o.get(key).getAsInt();
        } catch (RuntimeException bad) {
            problems.add(where + " must be an integer");
            return fallback;
        }
    }

    private static float floatValue(JsonElement e, float fallback) {
        if (e == null || !e.isJsonPrimitive()) return fallback;
        try {
            return e.getAsFloat();
        } catch (RuntimeException bad) {
            return fallback;
        }
    }
}
