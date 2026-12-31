package dev.supernatural.lab;

import dev.supernatural.lab.model.Model;
import org.joml.Matrix4f;
import org.joml.Vector3f;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;

import static org.junit.jupiter.api.Assertions.*;

class ModelParsingTest {
    private static final String PNG_BASE64 = "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAAC0lEQVR4XmP4DwQACfsD/YcUtbcAAAAASUVORK5CYII=";

    @TempDir Path dir;

    private static String texture(String name) {
        return "{\"name\":\"" + name + "\",\"source\":\"data:image/png;base64," + PNG_BASE64 + "\"}";
    }

    private static String cube(String uuid, String name, int texture) {
        return "{\"uuid\":\"" + uuid + "\",\"name\":\"" + name + "\",\"from\":[0,0,0],\"to\":[16,16,16],"
                + "\"faces\":{\"north\":{\"uv\":[0,0,16,16],\"texture\":" + texture + "}}}";
    }

    @Test
    void cubeRotationsPivotsAndMultipleCubesWork() throws IOException {
        String rotated = "{\"uuid\":\"r\",\"from\":[8,0,-2],\"to\":[10,4,2],\"origin\":[0,0,0],\"rotation\":[0,90,0],"
                + "\"faces\":{\"north\":{\"uv\":[0,0,16,16],\"texture\":0},\"south\":{\"uv\":[0,0,16,16],\"texture\":0}}}";
        Model m = Model.parse("{\"elements\":[" + cube("a", "first", 0) + "," + rotated + "],\"outliner\":["
                + "{\"name\":\"body\",\"origin\":[0,12,0],\"children\":[\"a\",\"r\"]}],"
                + "\"textures\":[" + texture("skin") + "]}");
        assertTrue(m.problems.isEmpty(), m.problems.toString());
        assertEquals(2, m.cubes);
        assertEquals(3, m.faces.size());
        // The rotated cube x=8..10, z=-2..2 turns 90 degrees around Y to z=-10..-8.
        assertEquals(-10, m.min.z, 0.001);
        assertEquals(16, m.max.x, 0.001);
        assertEquals(16, m.max.y, 0.001);
        assertEquals("body", m.nodes.get("body").id());
    }

    @Test
    void multipleTexturesAndPerFaceUVsAreKept() throws IOException {
        String element = "{\"uuid\":\"a\",\"from\":[0,0,0],\"to\":[16,16,16],\"faces\":{"
                + "\"north\":{\"uv\":[0,0,8,8],\"texture\":0},"
                + "\"south\":{\"uv\":[8,8,16,16],\"texture\":1,\"rotation\":90},"
                + "\"east\":{\"uv\":[0,0,4,4],\"texture\":null}}}";
        Model m = Model.parse("{\"elements\":[" + element + "],\"outliner\":[\"a\"],\"resolution\":{\"width\":32,\"height\":16},"
                + "\"textures\":[" + texture("first") + "," + texture("second") + "]}");
        assertTrue(m.problems.isEmpty(), m.problems.toString());
        assertEquals(2, m.textures.size());
        assertEquals(3, m.faces.size());
        var south = m.faces.stream().filter(f -> f.texture() == 1).findFirst().orElseThrow();
        assertEquals(0.5f, south.uv()[1][0], 0.001); // 16 / 32 after 90 degree rotation
        assertEquals(1, m.faces.stream().filter(f -> f.texture() == -1).count());
    }

    @Test
    void blockbenchMarkerColorDoesNotTintFaces() throws IOException {
        // Real .bbmodel cubes carry "color": 0 as Blockbench's outliner marker index. It must
        // not be treated as an opaque black face tint (legacy CHR files all do this).
        String marker = "{\"uuid\":\"a\",\"from\":[0,0,0],\"to\":[16,16,16],\"color\":0,"
                + "\"faces\":{\"north\":{\"uv\":[0,0,16,16],\"texture\":0}}}";
        Model plain = Model.parse("{\"elements\":[" + marker + "],\"outliner\":[\"a\"],"
                + "\"textures\":[" + texture("t") + "]}");
        assertTrue(plain.problems.isEmpty(), plain.problems.toString());
        assertEquals(-1, plain.faces.get(0).color(), "marker colour 0 must leave the face untinted");

        String markerAndTint = "{\"uuid\":\"b\",\"from\":[0,0,0],\"to\":[16,16,16],\"color\":3,"
                + "\"faces\":{\"north\":{\"uv\":[0,0,16,16],\"texture\":0,\"color\":1122867},"
                + "\"south\":{\"uv\":[0,0,16,16],\"texture\":0,\"color\":0}}}";
        Model tinted = Model.parse("{\"elements\":[" + markerAndTint + "],\"outliner\":[\"b\"],"
                + "\"textures\":[" + texture("t") + "]}");
        assertTrue(tinted.problems.isEmpty(), tinted.problems.toString());
        var north = tinted.faces.stream().filter(f -> f.normal().z < 0).findFirst().orElseThrow();
        var south = tinted.faces.stream().filter(f -> f.normal().z > 0).findFirst().orElseThrow();
        assertEquals(0xFF112233, north.color(), "explicit non-zero face colour is applied as a tint");
        assertEquals(-1, south.color(), "face colour 0 is unset, not black");
    }

    @Test
    void meshTrianglesQuadsNormalsAndRotationsWork() throws IOException {
        String mesh = "{\"uuid\":\"m\",\"type\":\"mesh\",\"origin\":[0,0,0],\"rotation\":[0,0,90],\"vertices\":{"
                + "\"a\":[0,0,0],\"b\":[16,0,0],\"c\":[16,0,16],\"d\":[0,0,16],\"e\":[8,0,8]},"
                + "\"faces\":{\"tri\":{\"texture\":0,\"vertices\":[\"a\",\"b\",\"e\"],\"uv\":{\"a\":[0,0],\"b\":[1,0],\"e\":[0.5,0.5]}},"
                + "\"quad\":{\"texture\":0,\"vertices\":[\"a\",\"c\",\"b\",\"d\"],\"uv\":{\"a\":[0,0],\"b\":[1,0],\"c\":[1,1],\"d\":[0,1]}}}}";
        Model m = Model.parse("{\"elements\":[" + mesh + "],\"outliner\":[\"m\"],\"textures\":[" + texture("t") + "]}");
        assertTrue(m.problems.isEmpty(), m.problems.toString());
        assertEquals(1, m.meshes);
        assertEquals(2, m.faces.size());
        assertTrue(m.faces.stream().anyMatch(f -> f.corners().length == 3));
        assertTrue(m.faces.stream().allMatch(f -> Math.abs(f.normal().length() - 1) < 1e-4));
        // Rotating a flat XY mesh 90 degrees around Z stands it up along Y.
        assertTrue(m.max.y > 0);
    }

    @Test
    void reportsMissingUuidsElementsFacesUvsAndBadGeometry() throws IOException {
        String missingUuid = "{\"name\":\"no_uuid\",\"from\":[0,0,0],\"to\":[1,1,1],\"faces\":{}}";
        String duplicateA = cube("dup", "a", 0);
        String duplicateB = cube("dup", "b", 0);
        String missingFromTo = "{\"uuid\":\"nofrom\",\"faces\":{}}";
        String badFace = "{\"uuid\":\"badface\",\"from\":[0,0,0],\"to\":[1,1,1],\"faces\":{\"middle\":{}}}";
        String badIndex = "{\"uuid\":\"badindex\",\"from\":[0,0,0],\"to\":[1,1,1],\"faces\":{\"north\":{\"uv\":[0,0,1,1],\"texture\":9}}}";
        String badUv = "{\"uuid\":\"baduv\",\"from\":[0,0,0],\"to\":[1,1,1],\"faces\":{\"north\":{\"uv\":[0,0,1],\"texture\":0}}}";
        String degenerate = "{\"uuid\":\"flat\",\"from\":[1,0,0],\"to\":[1,1,1],\"faces\":{\"north\":{\"uv\":[0,0,1,1],\"texture\":0}}}";
        Model m = Model.parse("{\"elements\":[" + missingUuid + "," + duplicateA + "," + duplicateB + ","
                + missingFromTo + "," + badFace + "," + badIndex + "," + badUv + "," + degenerate + "],"
                + "\"outliner\":[\"dup\",\"missing\"],\"textures\":[" + texture("t") + "]}");
        String problems = String.join("\n", m.problems);
        assertTrue(problems.contains("has no uuid"), problems);
        assertTrue(problems.contains("duplicate element uuid"), problems);
        assertTrue(problems.contains("missing from/to"), problems);
        assertTrue(problems.contains("unknown face"), problems);
        assertTrue(problems.contains("missing texture 9"), problems);
        assertTrue(problems.contains("UV must have four numbers"), problems);
        assertTrue(problems.contains("degenerate"), problems);
        assertTrue(problems.contains("outliner refers to missing element missing"), problems);
        // Missing element UUIDs and elements never referenced are reported as well.
        Model orphan = Model.parse("{\"elements\":[" + cube("orphan", "o", 0) + "],\"outliner\":[],\"textures\":[" + texture("t") + "]}");
        assertTrue(orphan.problems.stream().anyMatch(p -> p.contains("not in the outliner")), orphan.problems.toString());
    }

    @Test
    void reportsInvalidTexturesAndUnsupportedTypes() throws IOException {
        String cube = cube("a", "a", 0);
        Model badPng = Model.parse("{\"elements\":[" + cube + "],\"outliner\":[\"a\"],"
                + "\"textures\":[{\"name\":\"t\",\"source\":\"data:image/png;base64,AAAA\"}]}");
        assertTrue(badPng.problems.stream().anyMatch(p -> p.contains("not a valid PNG")), badPng.problems.toString());
        assertNull(badPng.textures.get(0).png());
        Model noSource = Model.parse("{\"elements\":[" + cube + "],\"outliner\":[\"a\"],\"textures\":[{\"name\":\"t\"}]}");
        assertTrue(noSource.problems.stream().anyMatch(p -> p.contains("has no source")), noSource.problems.toString());
        Model external = Model.parse("{\"elements\":[" + cube + "],\"outliner\":[\"a\"],"
                + "\"textures\":[{\"name\":\"t\",\"source\":\"../outside.png\"}]}");
        assertTrue(external.problems.stream().anyMatch(p -> p.contains("without a model folder")), external.problems.toString());
        Model unsupported = Model.parse("{\"elements\":[{\"uuid\":\"a\",\"type\":\"locator\"}],\"outliner\":[\"a\"],\"textures\":[]}");
        assertTrue(unsupported.problems.stream().anyMatch(p -> p.contains("unsupported element type locator")), unsupported.problems.toString());
        Model badVisibility = Model.parse("{\"elements\":[{\"uuid\":\"a\",\"from\":[0,0,0],\"to\":[16,16,16],"
                + "\"visibility\":\"no\",\"faces\":{\"north\":{\"uv\":[0,0,16,16],\"texture\":0}}}],"
                + "\"outliner\":[\"a\"],\"textures\":[" + texture("t") + "]}");
        assertTrue(badVisibility.problems.stream().anyMatch(p -> p.contains("visibility must be true or false")),
                badVisibility.problems.toString());
        assertEquals(1, badVisibility.faces.size(), "a malformed visibility flag does not discard the element");
        assertThrows(IOException.class, () -> Model.parse("[]"));
        assertThrows(IOException.class, () -> Model.parse("{"));
    }

    @Test
    void externalTexturesAreResolvedInsideAModelFolderOnly() throws IOException {
        Path folder = Files.createDirectories(dir.resolve("asset"));
        byte[] png = java.util.Base64.getDecoder().decode(PNG_BASE64);
        Files.write(folder.resolve("skin.png"), png);
        Model ok = Model.parse("{\"elements\":[" + cube("a", "a", 0) + "],\"outliner\":[\"a\"],"
                + "\"textures\":[{\"name\":\"t\",\"source\":\"skin.png\"}]}", folder);
        assertTrue(ok.problems.isEmpty(), ok.problems.toString());
        assertNotNull(ok.textures.get(0).png());
        Model escape = Model.parse("{\"elements\":[" + cube("a", "a", 0) + "],\"outliner\":[\"a\"],"
                + "\"textures\":[{\"name\":\"t\",\"source\":\"../secret.png\"}]}", folder);
        assertTrue(escape.problems.stream().anyMatch(p -> p.contains("file not found")), escape.problems.toString());
    }

    @Test
    void groupVisibilityIsParsedAndInvalidVisibilityIsReported() throws IOException {
        Model m = Model.parse("{\"elements\":[],\"outliner\":["
                + "{\"name\":\"visible_group\",\"children\":[]},"
                + "{\"name\":\"hidden_group\",\"visibility\":false,\"children\":[]},"
                + "{\"name\":\"bad_group\",\"visibility\":\"no\",\"children\":[]}],\"textures\":[]}");
        assertTrue(m.nodes.get("visible_group").visible());
        assertFalse(m.nodes.get("hidden_group").visible());
        assertTrue(m.nodes.get("bad_group").visible(), "invalid visibility keeps the component visible");
        assertTrue(m.problems.stream().anyMatch(p -> p.contains("visibility must be true or false")), m.problems.toString());
    }

    @Test
    void normalMatrixHandlesNonUniformScale() {
        var normal = Model.normalMatrix(new Matrix4f().scale(2, 1, 1));
        Vector3f transformed = normal.transform(new Vector3f(1, 1, 0));
        assertEquals(0.5f, transformed.x, 0.001);
        assertEquals(1f, transformed.y, 0.001);
        assertEquals(0f, transformed.z, 0.001);
    }

    @Test
    void brokenPngPixelDataIsReportedAtValidation() throws IOException {
        byte[] png = java.util.Base64.getDecoder().decode(PNG_BASE64);
        byte[] corrupt = png.clone();
        // Corrupt a compressed byte inside the IDAT chunk while keeping signature/IHDR intact.
        boolean corrupted = false;
        for (int i = 0; i + 8 < corrupt.length; i++) {
            if (corrupt[i] == 'I' && corrupt[i + 1] == 'D' && corrupt[i + 2] == 'A' && corrupt[i + 3] == 'T') {
                corrupt[i + 5] ^= 0xFF;
                corrupted = true;
                break;
            }
        }
        assertTrue(corrupted, "PNG fixture has no IDAT chunk");
        String encoded = java.util.Base64.getEncoder().encodeToString(corrupt);
        Model m = Model.parse("{\"elements\":[" + cube("a", "a", 0) + "],\"outliner\":[\"a\"],"
                + "\"textures\":[{\"name\":\"t\",\"source\":\"data:image/png;base64," + encoded + "\"}]}");
        assertTrue(m.problems.stream().anyMatch(p -> p.contains("could not be decoded as a PNG")), m.problems.toString());
        assertNull(m.textures.get(0).png());
    }

    @Test
    void roleAliasesCoverHumanoidExtensions() throws IOException {
        String outliner = "{\"name\":\"head\",\"children\":[{\"name\":\"neck\",\"children\":[]}]},"
                + "{\"name\":\"torso\",\"children\":[]},{\"name\":\"left_arm\",\"children\":[{\"name\":\"left_hand\",\"children\":[]}]},"
                + "{\"name\":\"right_arm\",\"children\":[{\"name\":\"right_hand\",\"children\":[]}]},"
                + "{\"name\":\"left_leg\",\"children\":[{\"name\":\"left_foot\",\"children\":[]}]},"
                + "{\"name\":\"right_leg\",\"children\":[{\"name\":\"right_foot\",\"children\":[]}]}";
        Model m = Model.parse("{\"elements\":[],\"outliner\":[" + outliner + "],\"textures\":[]}");
        assertEquals("head", m.nodes.get("head").role());
        assertEquals("neck", m.nodes.get("neck").role());
        assertEquals("body", m.nodes.get("torso").role());
        assertEquals("arm_left", m.nodes.get("left_arm").role());
        assertEquals("hand_right", m.nodes.get("right_hand").role());
        assertEquals("foot_left", m.nodes.get("left_foot").role());
        assertEquals("leg_right", m.nodes.get("right_leg").role());
    }
}
