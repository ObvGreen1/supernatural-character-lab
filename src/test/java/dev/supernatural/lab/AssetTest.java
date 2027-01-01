package dev.supernatural.lab;

import dev.supernatural.lab.animation.PoseLibrary;
import dev.supernatural.lab.asset.Asset;
import dev.supernatural.lab.asset.Assets;
import dev.supernatural.lab.model.Model;
import org.joml.Matrix4f;
import org.joml.Vector3f;
import org.junit.jupiter.api.Assumptions;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

import javax.imageio.ImageIO;
import java.awt.image.BufferedImage;
import java.io.ByteArrayInputStream;
import java.io.IOException;
import java.nio.file.*;
import java.util.*;

import static org.junit.jupiter.api.Assertions.*;

class AssetTest {
    @TempDir Path dir;

    private static final String PNG = "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAAC0lEQVR4XmP4DwQACfsD/YcUtbcAAAAASUVORK5CYII=";
    private static final String TEXTURE = "\"textures\":[{\"name\":\"t\",\"source\":\"data:image/png;base64," + PNG + "\"}]";

    private static String cube(String uuid, int texture) {
        return "{\"uuid\":\"" + uuid + "\",\"from\":[0,0,0],\"to\":[16,16,16],\"faces\":{\"north\":{\"uv\":[0,0,16,16],\"texture\":" + texture + "}}}";
    }

    @Test
    void nestedGroupsMoveTheirChildren() throws IOException {
        Model m = Model.parse("{\"elements\":[" + cube("a", 0) + "],\"outliner\":[{\"name\":\"door\",\"origin\":[0,0,0],"
                + "\"children\":[{\"name\":\"window\",\"children\":[\"a\"]}]}]," + TEXTURE + "}");
        assertEquals(2, m.nodes.size());
        var turned = Model.transform(m.nodes.get("window"), n -> n.id().equals("door")
                ? new Model.Motion(new org.joml.Vector3f(0, 90, 0), new org.joml.Vector3f(), new org.joml.Vector3f(1)) : null, new HashMap<>());
        var p = turned.transformPosition(new org.joml.Vector3f(16, 0, 0));
        assertEquals(-16, p.z, 0.001);
        assertEquals(16, m.max.x, 0.001);
    }

    @Test
    void readsMeshesAndUntanglesQuads() throws IOException {
        Model m = Model.parse("{\"elements\":[{\"uuid\":\"m\",\"type\":\"mesh\",\"origin\":[0,8,0],\"vertices\":{"
                + "\"a\":[0,0,0],\"b\":[16,0,0],\"c\":[16,16,0],\"d\":[0,16,0]},\"faces\":{\"f\":{\"texture\":0,"
                + "\"vertices\":[\"a\",\"c\",\"b\",\"d\"],\"uv\":{\"a\":[0,0],\"b\":[16,0],\"c\":[16,16],\"d\":[0,16]}}}}],"
                + "\"outliner\":[\"m\"]," + TEXTURE + "}");
        assertEquals(1, m.meshes);
        var v = m.faces.get(0).corners();
        // A correctly ordered square has opposite corners at the diagonal length.
        assertEquals(Math.sqrt(512), v[0].distance(v[2]), 0.001);
        assertEquals(Math.sqrt(512), v[1].distance(v[3]), 0.001);
        assertEquals(24, m.max.y, 0.001);
    }

    @Test
    void reportsProblemsInsteadOfSkippingSilently() throws IOException {
        Model m = Model.parse("{\"elements\":[" + cube("a", 5) + ",{\"uuid\":\"b\",\"type\":\"locator\"}],\"outliner\":[\"a\",\"b\",\"gone\"]," + TEXTURE + "}");
        assertEquals(3, m.problems.size(), m.problems.toString());
        assertThrows(IOException.class, () -> Model.parse("not json"));
    }

    @Test
    void metadataKeyframesAndRegistry() throws IOException {
        Path folder = Files.createDirectories(dir.resolve("assets/vehicles/VEH-900"));
        Files.writeString(folder.resolve("asset.json"), "{\"name\":\"Test\",\"scale\":2,\"materials\":{\"glass\":\"translucent\"},"
                + "\"animations\":{\"spin\":{\"length\":2,\"tracks\":{\"wheel\":{\"rotation\":[[0,0,0,0],[2,360,0,0]]}}}},"
                + "\"components\":{\"door\":{\"states\":{\"open\":{\"rotation\":[0,70,0]}}}}}");
        Asset a = Assets.scan(dir).get("VEH-900");
        assertEquals(2, a.scale());
        assertEquals("translucent", a.material("glass"));
        assertEquals("cutout", a.material("other"));
        assertEquals(180, a.animate("spin", "wheel", 1).rotation().x, 0.001);
        assertEquals(70, a.state("door", "open").rotation().y, 0.001);
        assertFalse(a.validate(Model.placeholder()).isEmpty(), "missing components should be reported");
    }

    @Test
    void oldCharacterSlotsStillRegister() throws IOException {
        Path old = Files.createDirectories(dir.resolve("models/CHR-002"));
        Files.writeString(old.resolve("default.bbmodel"), "{}");
        var found = Assets.scan(dir);
        assertEquals(25, found.size());
        assertEquals("default", found.get("CHR-002").defaultVariant());
    }

    /**
     * Optional compatibility audit: set LAB_MODELS to the legacy models folder containing
     * CHR-001..CHR-025. Every model is parsed, every embedded PNG is decoded, UVs, hierarchy,
     * proportions, side orientation, poses and multiple variants are checked for real.
     */
    @Test
    void existingModelsLoad() throws IOException {
        String models = System.getenv("LAB_MODELS");
        Assumptions.assumeTrue(models != null && !models.isBlank(), "LAB_MODELS not set");
        Path root = Path.of(models);
        Assumptions.assumeTrue(Files.isDirectory(root), "LAB_MODELS is not a directory: " + models);
        List<String> errors = new ArrayList<>();
        Map<String, List<String>> variants = new TreeMap<>();
        Set<String> requiredRoles = Set.of("head", "body", "arm_left", "arm_right", "leg_left", "leg_right");
        List<Path> paths;
        try (var walk = Files.walk(root)) {
            paths = walk.filter(p -> p.toString().endsWith(".bbmodel")).sorted().toList();
        }
        int files = 0, textures = 0, faces = 0;
        for (Path p : paths) {
            String folder = p.getParent().getFileName().toString();
            String variant = p.getFileName().toString().replaceFirst("\\.bbmodel$", "");
            if (folder.matches("CHR-\\d{3}")) {
                variants.computeIfAbsent(folder, key -> new ArrayList<>()).add(variant);
            }
            String where = folder + "/" + variant;
            try {
                Model m = Model.load(p);
                files++;
                if (!m.problems.isEmpty()) errors.add(where + " problems: " + String.join("; ", m.problems));
                if (m.faces.isEmpty()) errors.add(where + " has no faces");
                faces += m.faces.size();

                if (m.textures.isEmpty()) errors.add(where + " has no textures");
                for (Model.Texture texture : m.textures) {
                    if (texture.png() == null || texture.png().length == 0) {
                        errors.add(where + " texture " + texture.name() + " was not loaded");
                        continue;
                    }
                    try {
                        BufferedImage image = ImageIO.read(new ByteArrayInputStream(texture.png()));
                        if (image == null || image.getWidth() <= 0 || image.getHeight() <= 0) {
                            errors.add(where + " texture " + texture.name() + " did not decode");
                        } else {
                            textures++;
                        }
                    } catch (IOException | RuntimeException e) {
                        errors.add(where + " texture " + texture.name() + " decode failed: " + e.getMessage());
                    }
                }

                boolean anyUvRange = false;
                for (Model.Face face : m.faces) {
                    if (face.uv().length != face.corners().length) {
                        errors.add(where + " face UV count does not match corners");
                        break;
                    }
                    float minU = Float.MAX_VALUE, maxU = -Float.MAX_VALUE, minV = Float.MAX_VALUE, maxV = -Float.MAX_VALUE;
                    for (float[] uv : face.uv()) {
                        for (float c : uv) {
                            if (!Float.isFinite(c)) errors.add(where + " has a non-finite UV");
                        }
                        minU = Math.min(minU, uv[0]);
                        maxU = Math.max(maxU, uv[0]);
                        minV = Math.min(minV, uv[1]);
                        maxV = Math.max(maxV, uv[1]);
                    }
                    if (maxU - minU > 1e-5f || maxV - minV > 1e-5f) anyUvRange = true;
                }
                if (!anyUvRange) errors.add(where + " has no meaningful UV mapping");

                Set<String> roles = new HashSet<>();
                for (Model.Node node : m.nodes.values()) {
                    if (!node.role().isEmpty()) roles.add(node.role());
                }
                if (!roles.containsAll(requiredRoles)) {
                    Set<String> missing = new TreeSet<>(requiredRoles);
                    missing.removeAll(roles);
                    errors.add(where + " missing character roles: " + missing);
                }

                // Upright humanoid sanity: taller than wide/deep and standing near Y=0.
                float width = m.max.x - m.min.x, height = m.max.y - m.min.y, depth = m.max.z - m.min.z;
                if (!(height > width && height > depth)) {
                    errors.add(String.format(Locale.ROOT, "%s has unexpected proportions W=%.2f H=%.2f D=%.2f",
                            where, width, height, depth));
                }
                if (m.min.y < -0.01f || m.max.y < 12f) {
                    errors.add(String.format(Locale.ROOT, "%s has unexpected vertical placement minY=%.2f maxY=%.2f",
                            where, m.min.y, m.max.y));
                }
                Model.Node armRight = m.nodes.get("arm_right");
                Model.Node armLeft = m.nodes.get("arm_left");
                if (armRight == null || armLeft == null || !(armRight.origin().x > 0 && armLeft.origin().x < 0)) {
                    errors.add(where + " arm pivots are not on the expected left/right sides");
                }

                // Posing must move the actual head, arm and leg components.
                for (String[] check : new String[][]{{"head", "idle"}, {"arm_right", "tpose"}, {"leg_right", "walk"}}) {
                    Model.Node node = m.nodes.get(check[0]);
                    if (node == null) {
                        errors.add(where + " missing node " + check[0]);
                        continue;
                    }
                    Matrix4f rest = Model.transform(node, n -> null, new HashMap<>());
                    Matrix4f posed = Model.transform(node,
                            n -> PoseLibrary.sample(check[1], n.role(), 2), new HashMap<>());
                    Vector3f restPoint = rest.transformPosition(new Vector3f(16, 0, 0));
                    Vector3f posedPoint = posed.transformPosition(new Vector3f(16, 0, 0));
                    if (!Float.isFinite(posedPoint.x) || !Float.isFinite(posedPoint.y) || !Float.isFinite(posedPoint.z)) {
                        errors.add(where + " pose " + check[1] + " produced a non-finite transform for " + check[0]);
                    } else if (restPoint.distance(posedPoint) < 1e-4f) {
                        errors.add(where + " pose " + check[1] + " did not move " + check[0]);
                    }
                }
            } catch (IOException | RuntimeException e) {
                errors.add(where + " failed to load: " + e);
            }
        }
        for (int i = 1; i <= 25; i++) {
            String id = String.format("CHR-%03d", i);
            if (!variants.containsKey(id)) errors.add("missing legacy character folder/model " + id);
        }
        long multiVariant = variants.values().stream().filter(v -> v.size() > 1).count();
        if (multiVariant == 0) errors.add("no multi-variant character models were found");
        System.out.println("Legacy character audit: " + files + " files across " + variants.size()
                + " CHR IDs, " + faces + " faces, " + textures + " decoded textures, "
                + multiVariant + " multi-variant IDs");
        variants.forEach((id, list) -> {
            if (list.size() > 1) System.out.println("  " + id + " variants: " + String.join(", ", list));
        });
        assertTrue(errors.isEmpty(), "Legacy model compatibility failures:\n" + String.join("\n", errors));
    }
}
