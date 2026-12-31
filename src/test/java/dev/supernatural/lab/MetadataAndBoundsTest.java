package dev.supernatural.lab;

import com.google.gson.JsonParser;
import dev.supernatural.lab.asset.Asset;
import dev.supernatural.lab.asset.AssetAttachment;
import dev.supernatural.lab.asset.AssetBounds;
import dev.supernatural.lab.asset.AssetPlacement;
import dev.supernatural.lab.asset.Assets;
import dev.supernatural.lab.model.Model;
import dev.supernatural.lab.model.material.Material;
import org.joml.Matrix4f;
import org.joml.Vector3f;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;

import static org.junit.jupiter.api.Assertions.*;

class MetadataAndBoundsTest {
    private static final String PNG_BASE64 = "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAAC0lEQVR4XmP4DwQACfsD/YcUtbcAAAAASUVORK5CYII=";
    @TempDir Path dir;

    private static String cube(String uuid, int texture) {
        return "{\"uuid\":\"" + uuid + "\",\"from\":[0,0,0],\"to\":[16,16,16],"
                + "\"faces\":{\"north\":{\"uv\":[0,0,16,16],\"texture\":" + texture + "}}}";
    }

    private String writeModel(Path folder, String name) throws IOException {
        Files.createDirectories(folder);
        String json = "{\"elements\":[" + cube("a", 0) + "],\"outliner\":[{\"name\":\"door\",\"origin\":[0,0,0],"
                + "\"children\":[\"a\"]}],\"textures\":[{\"name\":\"paint\",\"source\":\"data:image/png;base64,"
                + PNG_BASE64 + "\"},{\"name\":\"glass\",\"source\":\"data:image/png;base64," + PNG_BASE64
                + "\"},{\"name\":\"lamp\",\"source\":\"data:image/png;base64," + PNG_BASE64 + "\"}]}";
        Files.writeString(folder.resolve(name), json);
        return json;
    }

    @Test
    void fullMetadataIsParsedAndValidated() throws IOException {
        Path folder = Files.createDirectories(dir.resolve("assets/vehicles/VEH-901"));
        writeModel(folder, "hero.bbmodel");
        Files.writeString(folder.resolve("asset.json"), """
                {
                  "name": "Test car",
                  "description": "A multi-part test vehicle",
                  "model": "hero.bbmodel",
                  "scale": [1, 2, 1],
                  "units_per_block": 16,
                  "rotation": [1, 2, 3],
                  "offset": [0.5, 0, -0.25],
                  "origin": [0, 0.1, 0],
                  "bounds": {"min": [-1, 0, -2], "max": [1, 2, 2]},
                  "materials": {
                    "paint": {"type": "opaque", "color": "#FF8040", "alpha": 0.5, "doubleSided": false,
                               "roughness": 0.25, "metallic": 0.8, "emissive": "#FFFFFF00"},
                    "glass": {"type": "translucent", "color": [0.5, 0.75, 1, 0.4]},
                    "lamp": "emissive"
                  },
                  "components": {"door": {"states": {"open": {"rotation": [0, 70, 0], "position": [0, 0, 2]}}}},
                  "animations": {"swing": {"length": 1, "tracks": {"door": {"rotation": [[0, 0, 0, 0], [1, 70, 0, 0]]}}}},
                  "attachments": {"handle": {"component": "door", "position": [1, 2, 3], "rotation": [0, 10, 0],
                                              "scale": [1, 1, 1]}}
                }""");
        Asset a = Assets.scan(dir).get("VEH-901");
        assertNotNull(a);
        assertEquals("Test car", a.name());
        assertEquals("A multi-part test vehicle", a.description());
        assertEquals("vehicles", a.category());
        assertEquals("hero", a.model());
        assertEquals("hero", a.defaultVariant());
        assertEquals(1, a.scaleVector().x, 0.001);
        assertEquals(2, a.scaleVector().y, 0.001);
        assertEquals(16, a.unitsPerBlock(), 0.001);
        assertEquals(0.5, a.offset().x, 0.001);
        assertEquals(0.1, a.offset().y, 0.001);
        assertEquals(-0.25, a.offset().z, 0.001);
        assertNotNull(a.explicitBounds());
        assertEquals(2, a.explicitBounds().width(), 0.001);

        Material paint = a.materialDef("paint");
        assertEquals("opaque", paint.type());
        assertEquals(0x80FF8040, paint.color());
        assertFalse(paint.doubleSided());
        assertEquals(0.25f, paint.roughness(), 0.001);
        assertEquals(0.8f, paint.metallic(), 0.001);
        assertTrue(paint.lit());
        assertEquals("translucent", a.material("glass"));
        assertTrue(a.material("lamp").equals("emissive"));

        var loaded = Assets.load(a, "hero");
        assertFalse(loaded.placeholder());
        assertTrue(loaded.problems().isEmpty(), loaded.problems().toString());
        Model model = loaded.model();
        assertTrue(model.nodes.containsKey("door"));

        AssetAttachment handle = a.attachment("handle");
        assertNotNull(handle);
        assertEquals("door", handle.component());
        var transformed = handle.restTransform(model).transformPosition(new Vector3f(1, 2, 3));
        assertTrue(Float.isFinite(transformed.x) && Float.isFinite(transformed.y) && Float.isFinite(transformed.z));
    }

    @Test
    void boundsFollowScaleRotationOffsetAndExplicitDimensions() {
        AssetBounds plain = AssetBounds.of(Model.placeholder(), new Vector3f(1), 16, new Vector3f(), new Vector3f());
        assertEquals(2, plain.height(), 0.001);
        assertEquals(14f / 16f, plain.width(), 0.001);
        assertEquals(8f / 16f, plain.depth(), 0.001);
        AssetBounds scaled = AssetBounds.of(Model.placeholder(), new Vector3f(2), 16, new Vector3f(), new Vector3f());
        assertEquals(4, scaled.height(), 0.001);
        assertEquals(28f / 16f, scaled.width(), 0.001);
        AssetBounds units = AssetBounds.of(Model.placeholder(), new Vector3f(1), 32, new Vector3f(), new Vector3f());
        assertEquals(1, units.height(), 0.001);
        AssetBounds moved = AssetBounds.of(Model.placeholder(), new Vector3f(1), 16, new Vector3f(),
                new Vector3f(1, 2, 3));
        assertEquals(2, moved.minY(), 0.001);
        assertEquals(plain.minX() + 1, moved.minX(), 0.001);
        assertEquals(2, moved.height(), 0.001);
        AssetBounds turned = AssetBounds.of(Model.placeholder(), new Vector3f(1), 16, new Vector3f(0, 90, 0), new Vector3f());
        assertEquals(plain.width(), turned.depth(), 0.01);
        assertEquals(plain.depth(), turned.width(), 0.01);
        AssetBounds shifted = AssetBounds.dimensions(2, 3, 4).translated(new Vector3f(1, 2, 3));
        assertEquals(0, shifted.minX(), 0.001);
        assertEquals(5, shifted.maxY(), 0.001);
    }

    @Test
    void componentHierarchyPivotsAndAttachmentsPropagate() throws IOException {
        Model m = Model.parse("{\"elements\":[{\"uuid\":\"a\",\"from\":[8,0,0],\"to\":[16,16,16],\"faces\":{\"north\":{\"uv\":[0,0,16,16],\"texture\":0}}}],"
                + "\"outliner\":[{\"name\":\"body\",\"origin\":[0,0,0],\"rotation\":[0,90,0],\"children\":["
                + "{\"name\":\"door\",\"origin\":[0,8,0],\"rotation\":[0,0,45],\"children\":[\"a\"]}]}],"
                + "\"textures\":[{\"name\":\"t\",\"source\":\"data:image/png;base64," + PNG_BASE64 + "\"}]}");
        assertTrue(m.problems.isEmpty(), m.problems.toString());
        var door = m.nodes.get("door");
        var body = m.nodes.get("body");
        assertEquals(body, door.parent());
        var pivot = Model.transform(door, n -> null, new HashMap<>()).transformPosition(new Vector3f(0, 8, 0));
        // Rotating a child door around its own origin leaves its pivot fixed in the parent's space.
        var bodyOnly = Model.transform(body, n -> null, new HashMap<>()).transformPosition(new Vector3f(0, 8, 0));
        assertEquals(bodyOnly.x, pivot.x, 0.001);
        assertEquals(bodyOnly.y, pivot.y, 0.001);
        assertEquals(bodyOnly.z, pivot.z, 0.001);

        var moving = Model.transform(door, n -> n.id().equals("body")
                ? new Model.Motion(new Vector3f(0, 90, 0), new Vector3f(0, 0, 0), new Vector3f(1)) : null,
                new HashMap<>()).transformPosition(new Vector3f(0, 8, 0));
        // Body's 90 degree turn around Y rotates the door pivot from +Y to +Y unaffected, but its local offset changes.
        assertTrue(Float.isFinite(moving.x));
    }

    @Test
    void attachmentTransformIncludesComponentPoseAndLocalTransform() throws IOException {
        Model m = Model.parse("{\"elements\":[],\"outliner\":[{\"name\":\"hand\",\"origin\":[0,0,0],\"children\":[]}],\"textures\":[]}");
        AssetAttachment attachment = new AssetAttachment("hand", new Vector3f(1, 0, 0), new Vector3f(0, 90, 0), new Vector3f(1));
        var rest = attachment.restTransform(m).transformPosition(new Vector3f());
        assertEquals(1, rest.x, 0.001);
        assertEquals(0, rest.z, 0.001);
        var offsetPoint = attachment.restTransform(m).transformPosition(new Vector3f(1, 0, 0));
        assertEquals(1, offsetPoint.x, 0.001);
        assertEquals(-1, offsetPoint.z, 0.001);
        var withMotion = attachment.transform(m, node -> node.id().equals("hand")
                ? new Model.Motion(new Vector3f(), new Vector3f(2, 0, 0), new Vector3f(1)) : null)
                .transformPosition(new Vector3f());
        assertEquals(3, withMotion.x, 0.001);
        var missing = attachment.transform(Model.placeholder(), n -> null).transformPosition(new Vector3f());
        assertEquals(1, missing.x, 0.001);
    }

    @Test
    void boundsCenteringHandlesModelsAboveBelowAndAroundOrigin() throws IOException {
        // Model entirely below its origin, entirely above it, and straddling it.
        Model below = Model.parse(cubeModel(-16, -16, 0, 16, 0, 16));
        Model above = Model.parse(cubeModel(0, 16, 0, 16, 32, 16));
        Model around = Model.parse(cubeModel(-8, -8, 0, 8, 24, 16));
        AssetBounds bb = AssetBounds.of(below, new Vector3f(1), 16, new Vector3f(), new Vector3f());
        AssetBounds ba = AssetBounds.of(above, new Vector3f(1), 16, new Vector3f(), new Vector3f());
        AssetBounds br = AssetBounds.of(around, new Vector3f(1), 16, new Vector3f(), new Vector3f());
        assertEquals(-1, bb.minY(), 0.001);
        assertEquals(0, bb.maxY(), 0.001);
        assertEquals(1, ba.minY(), 0.001);
        assertEquals(2, ba.maxY(), 0.001);
        assertEquals(-0.5, br.minY(), 0.001);
        assertEquals(1.5, br.maxY(), 0.001);
        for (AssetBounds raw : new AssetBounds[]{bb, ba, br}) {
            AssetBounds centered = raw.centered();
            assertEquals(0, centered.minY(), 0.001, "base at entity origin");
            assertEquals(raw.height(), centered.height(), 0.001, "full height preserved");
            assertEquals(raw.width(), centered.width(), 0.001, "full width preserved");
            assertEquals(raw.depth(), centered.depth(), 0.001, "full depth preserved");
            assertEquals(-centered.width() / 2, centered.minX(), 0.001);
            assertEquals(centered.width() / 2, centered.maxX(), 0.001);
            assertEquals(-centered.depth() / 2, centered.minZ(), 0.001);
            assertEquals(centered.depth() / 2, centered.maxZ(), 0.001);
        }
    }

    private static String cubeModel(float x1, float y1, float z1, float x2, float y2, float z2) {
        return "{\"elements\":[{\"uuid\":\"a\",\"from\":[" + x1 + "," + y1 + "," + z1 + "],\"to\":["
                + x2 + "," + y2 + "," + z2 + "],\"faces\":{\"north\":{\"uv\":[0,0,16,16],\"texture\":0}}}],"
                + "\"outliner\":[\"a\"],\"textures\":[{\"name\":\"paint\",\"source\":\"data:image/png;base64,"
                + PNG_BASE64 + "\"}]}";
    }

    @Test
    void boundsCenteringAndWorldAttachmentTransformsAgree() throws IOException {
        // Bounds with negative/non-zero extents shift to [0,height] and centre on X/Z.
        AssetBounds bounds = new AssetBounds(-3, -2, -1, 1, 2, 5);
        assertEquals(1, bounds.centeringShift().x, 0.001);
        assertEquals(2, bounds.centeringShift().y, 0.001);
        assertEquals(-2, bounds.centeringShift().z, 0.001);
        AssetBounds centered = bounds.centered();
        assertEquals(0, centered.minY(), 0.001);
        assertEquals(4, centered.maxY(), 0.001);
        assertEquals(-centered.width() / 2, centered.minX(), 0.001);
        assertEquals(centered.width() / 2, centered.maxX(), 0.001);
        assertEquals(-centered.depth() / 2, centered.minZ(), 0.001);
        assertEquals(centered.depth() / 2, centered.maxZ(), 0.001);
        assertEquals(bounds.height(), centered.height(), 0.001);

        // Small test object: root rotates 90 degrees about Y, child "arm" holds the attachment.
        Model model = Model.parse("{\"elements\":[],\"outliner\":[{\"name\":\"root\",\"origin\":[0,0,0],"
                + "\"rotation\":[0,90,0],\"children\":[{\"name\":\"arm\",\"origin\":[8,0,0],\"children\":[]}]}],"
                + "\"textures\":[]}");
        AssetAttachment grip = new AssetAttachment("arm", new Vector3f(), new Vector3f(), new Vector3f(1));
        Path folder = Files.createDirectories(dir.resolve("assets/props/PROP-905"));
        Files.writeString(folder.resolve("asset.json"),
                "{\"scale\":0.5,\"units_per_block\":16,\"rotation\":[0,0,0],\"offset\":[1,2,3]}");
        Asset asset = Assets.scan(dir).get("PROP-905");
        AssetPlacement placement = AssetPlacement.of(asset, bounds, new Vector3f(10, 20, 30), 0);
        Matrix4f world = grip.worldTransform(model, node -> null, placement);
        Vector3f point = world.transformPosition(new Vector3f(16, 0, 0));
        assertEquals(8, point.x, 0.001);
        assertEquals(24, point.y, 0.001);
        assertEquals(29.5, point.z, 0.001);

        // Component motion is included in the world-space attachment transform.
        Vector3f moved = grip.worldTransform(model,
                node -> node.id().equals("root")
                        ? new Model.Motion(new Vector3f(0, 90, 0), new Vector3f(), new Vector3f(1)) : null,
                placement).transformPosition(new Vector3f(16, 0, 0));
        // The extra 90 degree root turn maps the point to the other horizontal axis.
        assertEquals(8.5, moved.x, 0.001);
        assertEquals(24, moved.y, 0.001);
        assertEquals(29, moved.z, 0.001);
    }

    @Test
    void invalidMetadataProducesProblemsInsteadOfCrashing() throws IOException {
        Path folder = Files.createDirectories(dir.resolve("assets/props/PROP-901"));
        writeModel(folder, "only.bbmodel");
        Files.writeString(folder.resolve("asset.json"), """
                {
                  "category": "vehicles",
                  "model": "missing.bbmodel",
                  "scale": [-1, 0, 2],
                  "dimensions": [1, 0, 2],
                  "bounds": {"min": [1, 1, 1], "max": [0, 0, 0]},
                  "materials": {"paint": {"type": "glowing", "roughness": 4}},
                  "components": {"ghost": {"states": {"open": {"rotation": [0, 0, 0], "scale": [0, 1, 1]}}}},
                  "animations": {"bad": {"tracks": {"ghost": {"squash": [[0, 0, 0, 0]]}}}},
                  "attachments": {"grip": {"position": [0, 0, 0]}},
                  "description": 5
                }""");
        Asset a = Assets.scan(dir).get("PROP-901");
        String problems = String.join("\n", a.validate(Assets.load(a, "only").model()));
        assertTrue(problems.contains("category"), problems);
        assertTrue(problems.contains("missing.bbmodel"), problems);
        assertTrue(problems.contains("scale axes"), problems);
        assertTrue(problems.contains("dimensions"), problems);
        assertTrue(problems.contains("bounds"), problems);
        assertTrue(problems.contains("unknown type"), problems);
        assertTrue(problems.contains("roughness"), problems);
        assertTrue(problems.contains("invalid animation bad"), problems);
        assertTrue(problems.contains("missing a component"), problems);
        assertTrue(problems.contains("description must be a string"), problems);
        assertEquals(1, a.scaleVector().x, 0.001, "invalid scale falls back to 1");
        assertTrue(a.materials().containsKey("paint"));
    }

    @Test
    void variantsAndModelPrecedenceAreDeterministic() throws IOException {
        Path folder = Files.createDirectories(dir.resolve("assets/vehicles/VEH-902"));
        writeModel(folder, "zeta.bbmodel");
        writeModel(folder, "alpha.bbmodel");
        Files.writeString(folder.resolve("asset.json"), "{\"model\":\"zeta.bbmodel\",\"name\":\"Precedence\"}");
        Asset a = Assets.scan(dir).get("VEH-902");
        assertEquals(List.of("alpha", "zeta"), a.variants());
        assertEquals("zeta", a.defaultVariant());
        Path old = Files.createDirectories(dir.resolve("models/CHR-003"));
        Files.writeString(old.resolve("default.bbmodel"), "{}");
        Path modern = Files.createDirectories(dir.resolve("assets/characters/CHR-003"));
        writeModel(modern, "default.bbmodel");
        var found = Assets.scan(dir);
        assertEquals("VEH-902", found.get("VEH-902").id());
        assertFalse(found.get("CHR-003").defaultVariant().equals("placeholder"), "new-style folder with a model replaces the legacy slot");
    }

    @Test
    void scanHandlesManyAssetsAndLargeMeshes() throws IOException {
        Path root = Files.createDirectories(dir.resolve("bulk"));
        List<String> expected = new ArrayList<>();
        for (String category : new String[]{"weapons", "props", "furniture", "environment", "buildings"}) {
            String prefix = switch (category) {
                case "weapons" -> "WPN";
                case "props" -> "PROP";
                case "furniture" -> "FUR";
                case "environment" -> "ENV";
                default -> "BLD";
            };
            for (int i = 1; i <= 10; i++) {
                String id = String.format("%s-%03d", prefix, i);
                Path folder = Files.createDirectories(root.resolve("assets/" + category + "/" + id));
                StringBuilder vertices = new StringBuilder();
                int side = 20;
                for (int y = 0; y < side; y++) for (int x = 0; x < side; x++) {
                    if (!vertices.isEmpty()) vertices.append(',');
                    vertices.append("\"v").append(x).append('_').append(y).append("\":[").append(x * 16).append(",0,")
                            .append(y * 16).append(']');
                }
                String json = "{\"elements\":[{\"uuid\":\"m\",\"type\":\"mesh\",\"vertices\":{" + vertices + "},"
                        + "\"faces\":{\"f\":{\"texture\":0,\"vertices\":[\"v0_0\",\"v1_0\",\"v1_1\"],"
                        + "\"uv\":{\"v0_0\":[0,0],\"v1_0\":[1,0],\"v1_1\":[1,1]}}}}],\"outliner\":[\"m\"],"
                        + "\"textures\":[{\"name\":\"t\",\"source\":\"data:image/png;base64," + PNG_BASE64 + "\"}]}";
                Files.writeString(folder.resolve("default.bbmodel"), json);
                expected.add(id);
            }
        }
        var scanned = Assets.scan(root);
        for (String id : expected) {
            Asset asset = scanned.get(id);
            assertNotNull(asset, id);
            Assets.Loaded loaded = Assets.load(asset, "default");
            assertFalse(loaded.placeholder(), id);
            assertFalse(loaded.model().faces.isEmpty(), id);
        }
    }

    @Test
    void componentVisibilityAndMaterialOverridesParseAndValidate() throws IOException {
        Path folder = Files.createDirectories(dir.resolve("assets/props/PROP-903"));
        String model = "{\"elements\":[{\"uuid\":\"a\",\"from\":[0,0,0],\"to\":[16,16,16],"
                + "\"faces\":{\"north\":{\"uv\":[0,0,16,16],\"texture\":0}}}],"
                + "\"outliner\":[{\"name\":\"body\",\"children\":[{\"name\":\"door\",\"children\":["
                + "{\"name\":\"handle\",\"children\":[\"a\"]}]}]}],"
                + "\"textures\":[{\"name\":\"paint\",\"source\":\"data:image/png;base64," + PNG_BASE64
                + "\"},{\"name\":\"lamp\",\"source\":\"data:image/png;base64," + PNG_BASE64 + "\"}]}";
        Files.writeString(folder.resolve("default.bbmodel"), model);
        Files.writeString(folder.resolve("asset.json"), """
                {
                  "materials": {"paint": "opaque", "lamp": "emissive"},
                  "components": {
                    "body": {"visible": false},
                    "door": {"material": "lamp", "states": {"open": {"rotation": [0, 30, 0]}}},
                    "missing": {"visible": true}
                  }
                }""");
        Asset a = Assets.scan(dir).get("PROP-903");
        assertFalse(a.componentVisible("body"));
        assertEquals("lamp", a.componentMaterial("door"));
        assertTrue(a.componentVisible("unknown"));
        assertTrue(a.states().containsKey("door"));
        var loaded = Assets.load(a, "default");
        assertTrue(loaded.problems().stream().anyMatch(p -> p.contains("missing component missing")), loaded.problems().toString());
        assertFalse(loaded.problems().stream().anyMatch(p -> p.contains("is not defined in materials")), loaded.problems().toString());
        assertFalse(a.isComponentVisible(loaded.model().nodes.get("body")));
        assertFalse(a.isComponentVisible(loaded.model().nodes.get("handle")), "hidden ancestors hide descendants");
        assertEquals("lamp", a.materialOverride(loaded.model().nodes.get("handle")), "material overrides inherit");
        assertEquals("", a.materialOverride(loaded.model().nodes.get("other")));

        Path badFolder = Files.createDirectories(dir.resolve("assets/props/PROP-904"));
        Files.writeString(badFolder.resolve("default.bbmodel"), model);
        Files.writeString(badFolder.resolve("asset.json"), """
                {
                  "materials": {"paint": "opaque"},
                  "components": {
                    "body": {"visible": "no", "material": "unknown"},
                    "door": {"states": {"open": {"rotation": [0, 0, 0], "scale": [1, 0, 1]}}}
                  }
                }""");
        Asset bad = Assets.scan(dir).get("PROP-904");
        String problems = String.join("\n", bad.validate(Assets.load(bad, "default").model()));
        assertTrue(problems.contains("visible must be true or false"), problems);
        assertTrue(problems.contains("not defined in materials"), problems);
        assertTrue(problems.contains("zero scale axis"), problems);
    }

    @Test
    void materialParsingHandlesColoursAndDefaults() {
        List<String> problems = new ArrayList<>();
        Material plain = Material.parse("m", JsonParser.parseString("\"cutout\""), problems);
        assertEquals("cutout", plain.type());
        assertTrue(plain.doubleSided());
        assertTrue(problems.isEmpty(), problems.toString());
        Material rich = Material.parse("m", JsonParser.parseString("""
                {"type":"emissive","color":"#112233","doubleSided":false,"alpha":0.5,
                 "emissive_color":"#AABBCC","roughness":0.4,"metallic":0.3}
                """), problems);
        assertTrue(problems.isEmpty(), problems.toString());
        assertEquals("emissive", rich.type());
        assertEquals(0x80112233, rich.color());
        assertFalse(rich.doubleSided());
        assertEquals(0xFFAABBCC, rich.emissiveColor());
        assertEquals(0.4f, rich.roughness(), 0.001);
        assertEquals(0.3f, rich.metallic(), 0.001);
        int tinted = rich.tint(0x80402010);
        assertEquals(0x40040403, tinted);
        Material bad = Material.parse("m", JsonParser.parseString("{\"alpha\":2,\"roughness\":-1,\"doubleSided\":\"yes\"}"), problems);
        assertEquals(3, problems.size(), problems.toString());
        Material invalidColor = Material.parse("m", JsonParser.parseString("{\"color\":\"red\"}"), problems);
        assertNotNull(invalidColor);
        assertTrue(problems.stream().anyMatch(p -> p.contains("#RRGGBB")), problems.toString());
        Material badType = Material.parse("m", JsonParser.parseString("{\"type\":{}}"), problems);
        assertEquals("cutout", badType.type());
        assertTrue(problems.stream().anyMatch(p -> p.contains("type must be a string")), problems.toString());
    }
}
