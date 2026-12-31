package dev.supernatural.lab.test;

import dev.supernatural.lab.asset.Assets;
import net.fabricmc.fabric.api.client.gametest.v1.FabricClientGameTest;
import net.fabricmc.fabric.api.client.gametest.v1.context.ClientGameTestContext;
import net.fabricmc.loader.api.FabricLoader;

import javax.imageio.ImageIO;
import java.awt.image.BufferedImage;
import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.nio.file.*;
import java.nio.file.StandardCopyOption;
import java.util.*;

/** Builds original demo assets, spawns them and saves screenshots. */
public class LabTest implements FabricClientGameTest {
    @Override
    public void runTest(ClientGameTestContext context) {
        Path configRoot = FabricLoader.getInstance().getConfigDir().resolve("supernatural_character_lab");
        try {
            writeDemos(configRoot.resolve("assets"));
            copyLegacyModels(configRoot.resolve("models"));
        } catch (IOException e) {
            throw new AssertionError(e);
        }
        Assets.reload();
        try (var world = context.worldBuilder().create()) {
            context.waitTicks(60);
            var server = world.getServer();
            String run = "execute as @p at @p rotated 0 0 run ";
            server.runCommand("gamemode spectator @p");
            server.runCommand("time set noon");
            server.runCommand("tp @p ~ ~2 ~ 0 15");

            server.runCommand(run + "spasset spawn VEH-900");
            server.runCommand(run + "spasset info VEH-900");
            server.runCommand(run + "spasset component list VEH-900");
            shot(context, "vehicle_closed");
            for (String part : new String[]{"door_left", "door_right", "hood"}) {
                server.runCommand(run + "spasset component set VEH-900 " + part + " open");
            }
            server.runCommand(run + "spasset animation VEH-900 roll");
            server.runCommand(run + "spasset animation speed VEH-900 2");
            shot(context, "vehicle_open");
            server.runCommand(run + "spasset animation pause VEH-900");
            shot(context, "vehicle_paused");
            server.runCommand(run + "spasset animation reset VEH-900");
            server.runCommand(run + "spasset animation resume VEH-900");
            server.runCommand(run + "spasset animation speed VEH-900 1");
            server.runCommand("tp @p ~7 ~ ~7 90 15");
            shot(context, "vehicle_side_a");
            context.waitTicks(7);
            context.takeScreenshot("vehicle_side_b");
            server.runCommand("time set midnight");
            shot(context, "vehicle_night");
            server.runCommand("time set noon");
            server.runCommand("tp @p ~-7 ~ ~-7 0 15");
            server.runCommand(run + "spasset remove all");

            server.runCommand(run + "spasset spawn PROP-900");
            server.runCommand(run + "spasset list props");
            server.runCommand(run + "spasset animation PROP-900 spin");
            server.runCommand(run + "spasset info PROP-900");
            server.runCommand(run + "spasset component list PROP-900");
            shot(context, "prop_frame_a");
            context.waitTicks(13);
            context.takeScreenshot("prop_frame_b");
            server.runCommand(run + "spasset animation stop PROP-900");
            shot(context, "prop_stopped");
            server.runCommand(run + "spasset animation PROP-900 spin");
            server.runCommand("time set midnight");
            shot(context, "prop_night");
            server.runCommand("time set noon");
            server.runCommand(run + "spasset remove all");

            server.runCommand(run + "spasset spawn BLD-900");
            server.runCommand(run + "spasset info BLD-900");
            shot(context, "building");
            // Look past the entity origin: large geometry must stay visible.
            server.runCommand("tp @p ~ ~ ~ 60 10");
            shot(context, "building_edge");
            server.runCommand("tp @p ~ ~ ~ 0 15");
            server.runCommand(run + "spasset remove all");

            server.runCommand(run + "spchar spawn CHR-001 3");
            server.runCommand(run + "spchar pose CHR-001 walk");
            shot(context, "mannequin_walk");
            server.runCommand(run + "spchar pose CHR-001 tpose");
            server.runCommand(run + "spchar reload");
            shot(context, "mannequin_tpose_after_reload");
            server.runCommand(run + "spchar remove");
        }
    }

    private static void shot(ClientGameTestContext context, String name) {
        context.waitTicks(30);
        context.takeScreenshot(name);
    }

    /**
     * Optional compatibility check: when LAB_MODELS points at a legacy models folder, copy its
     * .bbmodel files into this disposable run config so CHR-001 (and others) render for real.
     * The source folder is only read, never modified.
     */
    private static void copyLegacyModels(Path destination) throws IOException {
        String models = System.getenv("LAB_MODELS");
        if (models == null || models.isBlank()) return;
        Path source = Path.of(models);
        if (!Files.isDirectory(source)) return;
        try (var walk = Files.walk(source)) {
            for (Path file : walk.filter(p -> p.toString().endsWith(".bbmodel")).toList()) {
                Path relative = source.relativize(file);
                if (relative.getNameCount() != 2) continue;
                String folder = relative.getName(0).toString();
                if (!folder.matches("CHR-\\d{3}")) continue;
                Path target = destination.resolve(relative);
                Files.createDirectories(target.getParent());
                Files.copy(file, target, StandardCopyOption.REPLACE_EXISTING);
            }
        }
    }

    // ---- demo asset generation ----

    private static final int[] COLORS = {0xFFD9772B, 0xFF222222, 0x6699CCEE, 0xFFFFF3B0, 0xFF3C8D5A, 0xFF8A6A4A};
    private static final String[] NAMES = {"paint", "rubber", "glass", "lamp", "wall", "floor"};
    private static final int PAINT = 0, RUBBER = 1, GLASS = 2, LAMP = 3, WALL = 4, FLOOR = 5;

    private static final class Builder {
        final List<String> elements = new ArrayList<>();
        final Map<String, List<String>> groups = new LinkedHashMap<>();
        final Map<String, String> pivots = new HashMap<>();
        final Map<String, String> parents = new HashMap<>();

        void group(String name, String pivot) {
            group(name, pivot, null);
        }

        /** Registers a group below an existing parent group, exercising nested hierarchies. */
        void group(String name, String pivot, String parent) {
            groups.put(name, new ArrayList<>());
            pivots.put(name, pivot);
            if (parent != null) parents.put(name, parent);
        }

        void box(String group, int texture, int x1, int y1, int z1, int x2, int y2, int z2) {
            String id = "e" + elements.size();
            StringJoiner faces = new StringJoiner(",");
            for (String side : new String[]{"north", "south", "east", "west", "up", "down"}) {
                faces.add("\"" + side + "\":{\"uv\":[0,0,16,16],\"texture\":" + texture + "}");
            }
            elements.add("{\"uuid\":\"" + id + "\",\"from\":[" + x1 + "," + y1 + "," + z1 + "],\"to\":[" + x2 + "," + y2
                    + "," + z2 + "],\"faces\":{" + faces + "}}");
            groups.get(group).add(id);
        }

        /** A four-sided pyramid as a Blockbench mesh: triangles plus one quad. */
        void pyramid(String group, int texture, int half, int base, int height) {
            String id = "e" + elements.size();
            StringJoiner faces = new StringJoiner(",");
            String[][] sides = {{"a", "t", "b"}, {"b", "t", "c"}, {"c", "t", "d"}, {"d", "t", "a"}, {"a", "b", "c", "d"}};
            for (int i = 0; i < sides.length; i++) {
                StringJoiner keys = new StringJoiner(",");
                StringJoiner uv = new StringJoiner(",");
                for (String k : sides[i]) {
                    keys.add("\"" + k + "\"");
                    uv.add("\"" + k + "\":[8,8]");
                }
                faces.add("\"f" + i + "\":{\"texture\":" + texture + ",\"vertices\":[" + keys + "],\"uv\":{" + uv + "}}");
            }
            elements.add("{\"uuid\":\"" + id + "\",\"type\":\"mesh\",\"origin\":[0," + base + ",0],\"vertices\":{"
                    + "\"a\":[-" + half + ",0,-" + half + "],\"b\":[" + half + ",0,-" + half + "],\"c\":[" + half + ",0," + half
                    + "],\"d\":[-" + half + ",0," + half + "],\"t\":[0," + height + ",0]},\"faces\":{" + faces + "}}");
            groups.get(group).add(id);
        }

        private String groupJson(String name) {
            List<String> children = new ArrayList<>();
            for (String id : groups.get(name)) children.add("\"" + id + "\"");
            for (var entry : groups.entrySet()) {
                if (name.equals(parents.get(entry.getKey()))) children.add(groupJson(entry.getKey()));
            }
            return "{\"name\":\"" + name + "\",\"origin\":[" + pivots.get(name) + "],\"children\":["
                    + String.join(",", children) + "]}";
        }

        void save(Path folder, String metadata) throws IOException {
            Files.createDirectories(folder);
            StringJoiner outliner = new StringJoiner(",");
            for (String name : groups.keySet()) if (!parents.containsKey(name)) outliner.add(groupJson(name));
            StringJoiner textures = new StringJoiner(",");
            for (int i = 0; i < COLORS.length; i++) {
                var image = new BufferedImage(16, 16, BufferedImage.TYPE_INT_ARGB);
                for (int x = 0; x < 16; x++) for (int y = 0; y < 16; y++) image.setRGB(x, y, COLORS[i]);
                var png = new ByteArrayOutputStream();
                ImageIO.write(image, "png", png);
                textures.add("{\"name\":\"" + NAMES[i] + "\",\"source\":\"data:image/png;base64,"
                        + Base64.getEncoder().encodeToString(png.toByteArray()) + "\"}");
            }
            Files.writeString(folder.resolve("default.bbmodel"), "{\"resolution\":{\"width\":16,\"height\":16},\"elements\":["
                    + String.join(",", elements) + "],\"outliner\":[" + outliner + "],\"textures\":[" + textures + "]}");
            Files.writeString(folder.resolve("asset.json"), metadata);
        }
    }

    private static final String MATERIALS = "\"materials\":{"
            + "\"paint\":{\"type\":\"opaque\",\"roughness\":0.6,\"doubleSided\":true},"
            + "\"rubber\":{\"type\":\"cutout\"},"
            + "\"glass\":{\"type\":\"translucent\",\"color\":\"#99CCEE99\",\"doubleSided\":false},"
            + "\"lamp\":{\"type\":\"emissive\",\"color\":\"#FFF3B0\"},"
            + "\"wall\":\"opaque\",\"floor\":\"opaque\"}";

    private static void writeDemos(Path assets) throws IOException {
        Builder v = new Builder();
        v.group("body", "0,0,0");
        v.box("body", PAINT, -16, 8, -32, 16, 14, 32);
        v.box("body", PAINT, -16, 14, 10, 16, 24, 32);
        v.box("body", PAINT, -16, 30, -10, 16, 32, 10);
        v.box("body", GLASS, -15, 14, -11, 15, 30, -10);
        v.box("body", RUBBER, -6, 14, 0, 6, 24, 3);
        v.box("body", LAMP, -13, 9, -33, -8, 13, -32);
        v.box("body", LAMP, 8, 9, -33, 13, 13, -32);
        v.group("hood", "0,16,-10", "body");
        v.box("hood", PAINT, -15, 14, -32, 15, 16, -10);
        for (String side : new String[]{"left", "right"}) {
            int x = side.equals("right") ? 16 : -17;
            v.group("door_" + side, (x + (x > 0 ? 0 : 1)) + ",14,-10", "body");
            v.box("door_" + side, PAINT, x, 10, -10, x + 1, 20, 10);
            v.box("door_" + side, GLASS, x, 20, -10, x + 1, 30, 10);
        }
        int w = 0;
        for (int[] at : new int[][]{{-20, -22}, {16, -22}, {-20, 22}, {16, 22}}) {
            String name = "wheel_" + (++w);
            v.group(name, (at[0] + 2) + ",7," + at[1], "body");
            v.box(name, RUBBER, at[0], 0, at[1] - 7, at[0] + 4, 14, at[1] + 7);
            v.box(name, PAINT, at[0] - 1, 5, at[1] - 2, at[0] + 5, 9, at[1] + 2);
        }
        v.group("spare", "0,32,0", "body");
        v.box("spare", LAMP, -4, 32, -4, 4, 34, 4);
        StringJoiner roll = new StringJoiner(",");
        for (int i = 1; i <= 4; i++) roll.add("\"wheel_" + i + "\":{\"rotation\":[[0,0,0,0],[2,360,0,0]]}");
        v.save(assets.resolve("vehicles/VEH-900"), "{\"name\":\"Demo truck\"," + MATERIALS
                + ",\"animations\":{\"roll\":{\"length\":2,\"tracks\":{" + roll + "}}},\"components\":{"
                + "\"spare\":{\"visible\":false},"
                + "\"door_left\":{\"states\":{\"open\":{\"rotation\":[0,-65,0]}}},"
                + "\"door_right\":{\"states\":{\"open\":{\"rotation\":[0,65,0]}}},"
                + "\"hood\":{\"states\":{\"open\":{\"rotation\":[50,0,0]}}}},"
                + "\"attachments\":{\"vehicle_driver\":{\"component\":\"body\",\"position\":[0,14,0]},"
                + "\"vehicle_passenger\":{\"component\":\"body\",\"position\":[0,14,0],\"rotation\":[0,90,0]}}}");

        Builder p = new Builder();
        p.group("base", "0,0,0");
        p.box("base", FLOOR, -8, 0, -8, 8, 4, 8);
        p.group("case", "0,4,0", "base");
        p.box("case", GLASS, -6, 4, -6, 6, 20, 6);
        p.group("core", "0,12,0", "case");
        p.box("core", LAMP, -2, 10, -2, 2, 14, 2);
        p.box("core", PAINT, -5, 11, -1, 5, 13, 1);
        p.group("cap", "0,20,0", "base");
        p.pyramid("cap", PAINT, 8, 20, 8);
        p.group("band", "0,4,0", "base");
        p.box("band", PAINT, -7, 4, -7, 7, 6, 7);
        p.save(assets.resolve("props/PROP-900"), "{\"name\":\"Demo lamp\",\"scale\":1.5," + MATERIALS
                + ",\"components\":{\"band\":{\"material\":\"lamp\"}},"
                + "\"animations\":{\"spin\":{\"length\":2,\"tracks\":{\"core\":{\"rotation\":[[0,0,0,0],[2,0,360,0]]}}}}}");

        Builder b = new Builder();
        b.group("shell", "0,0,0");
        b.box("shell", FLOOR, -64, 0, -48, 64, 2, 48);
        b.box("shell", WALL, -64, 2, 46, 64, 64, 48);
        b.box("shell", WALL, -64, 2, -48, -62, 64, 48);
        b.box("shell", WALL, 62, 2, -48, 64, 64, 48);
        b.box("shell", GLASS, -40, 20, 45, -12, 48, 46);
        b.box("shell", LAMP, -4, 56, 44, 4, 60, 46);
        b.save(assets.resolve("buildings/BLD-900"), "{\"name\":\"Demo room\"," + MATERIALS + "}");
    }
}

