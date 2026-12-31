package dev.supernatural.lab;

import dev.supernatural.lab.asset.Asset;
import dev.supernatural.lab.asset.Assets;
import dev.supernatural.lab.model.Model;
import org.junit.jupiter.api.Assumptions;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

import java.io.IOException;
import java.nio.file.*;
import java.util.HashMap;

import static org.junit.jupiter.api.Assertions.*;

class AssetTest {
    @TempDir Path dir;

    private static final String PNG = "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAusB9Y9ZQmcAAAAASUVORK5CYII=";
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

    /** Optional: set LAB_MODELS to a models folder to check that every existing file still parses. */
    @Test
    void existingModelsLoad() throws IOException {
        String models = System.getenv("LAB_MODELS");
        Assumptions.assumeTrue(models != null);
        int files = 0, problems = 0;
        try (var walk = Files.walk(Path.of(models))) {
            for (Path p : walk.filter(f -> f.toString().endsWith(".bbmodel")).toList()) {
                Model m = Model.load(p);
                assertFalse(m.faces.isEmpty(), p.toString());
                files++;
                problems += m.problems.size();
                m.problems.forEach(x -> System.out.println(p.getFileName() + ": " + x));
            }
        }
        System.out.println("Loaded " + files + " files, " + problems + " problems");
    }
}
