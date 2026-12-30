package dev.supernatural.lab;

import com.mojang.brigadier.arguments.StringArgumentType;
import com.mojang.brigadier.context.CommandContext;
import net.fabricmc.api.ModInitializer;
import net.fabricmc.fabric.api.command.v2.CommandRegistrationCallback;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.commands.SharedSuggestionProvider;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.MobCategory;
import net.minecraft.world.phys.Vec3;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

import java.io.IOException;
import java.nio.file.Files;
import java.util.*;

import static net.minecraft.commands.Commands.argument;
import static net.minecraft.commands.Commands.literal;

public class Lab implements ModInitializer {
    public static final String MOD_ID = "supernatural_character_lab";
    public static final Logger LOG = LoggerFactory.getLogger(MOD_ID);
    public static final int MAX_SPAWN = 20;
    public static final int MAX_SHOWCASE = 100;
    private static final List<String> POSES = List.of("idle", "tpose");
    public static EntityType<PreviewEntity> PREVIEW;

    @Override
    public void onInitialize() {
        ResourceKey<EntityType<?>> key = ResourceKey.create(Registries.ENTITY_TYPE,
                Identifier.fromNamespaceAndPath(MOD_ID, "preview"));
        PREVIEW = Registry.register(BuiltInRegistries.ENTITY_TYPE, key,
                EntityType.Builder.<PreviewEntity>of(PreviewEntity::new, MobCategory.MISC)
                        .sized(0.6f, 1.95f).noSave().noSummon().clientTrackingRange(8).build(key));
        Slots.createFolders();
        registerCommands();
    }

    private void registerCommands() {
        CommandRegistrationCallback.EVENT.register((dispatcher, access, environment) -> dispatcher.register(
                literal("spchar").requires(Commands.hasPermission(Commands.LEVEL_GAMEMASTERS))
                        .then(literal("list").executes(this::list))
                        .then(literal("spawn").then(id()
                                .executes(c -> spawn(c, ""))
                                .then(argument("count_or_variant", StringArgumentType.word())
                                        .suggests((c, b) -> SharedSuggestionProvider.suggest(
                                                Slots.variants(normalise(StringArgumentType.getString(c, "id"))), b))
                                        .executes(c -> spawn(c, StringArgumentType.getString(c, "count_or_variant"))))))
                        .then(literal("remove")
                                .executes(c -> remove(c, false))
                                .then(literal("all").executes(c -> remove(c, true))))
                        .then(literal("info").then(id().executes(this::info)))
                        .then(literal("showcase").executes(this::showcase))
                        .then(literal("reload").executes(c -> {
                            Slots.generation++;
                            return say(c, "Model cache cleared. Files are read again on the next frame.");
                        }))
                        .then(literal("pose").then(id().then(argument("pose", StringArgumentType.word())
                                .suggests((c, b) -> SharedSuggestionProvider.suggest(POSES, b))
                                .executes(this::pose))))));
    }

    private static com.mojang.brigadier.builder.RequiredArgumentBuilder<CommandSourceStack, String> id() {
        return argument("id", StringArgumentType.word())
                .suggests((c, b) -> SharedSuggestionProvider.suggest(Slots.ids(), b));
    }

    private static String normalise(String id) {
        return id.toUpperCase(Locale.ROOT);
    }

    private static int say(CommandContext<CommandSourceStack> c, String text) {
        c.getSource().sendSuccess(() -> Component.literal(text), false);
        return 1;
    }

    private static int fail(CommandContext<CommandSourceStack> c, String text) {
        c.getSource().sendFailure(Component.literal(text));
        return 0;
    }

    private static String checkedId(CommandContext<CommandSourceStack> c) {
        String id = normalise(StringArgumentType.getString(c, "id"));
        if (Slots.ids().contains(id)) return id;
        fail(c, "Unknown ID " + id + ". Use CHR-001 to CHR-025.");
        return null;
    }

    private int list(CommandContext<CommandSourceStack> c) {
        for (String id : Slots.ids()) say(c, id + ": " + String.join(", ", Slots.variants(id)));
        return Slots.COUNT;
    }

    private static void place(ServerLevel level, String id, String variant, Vec3 pos, float yaw) {
        PreviewEntity e = new PreviewEntity(PREVIEW, level);
        e.getEntityData().set(PreviewEntity.ASSET, id);
        e.getEntityData().set(PreviewEntity.VARIANT, variant);
        e.snapTo(pos.x, pos.y, pos.z, yaw, 0);
        level.addFreshEntity(e);
    }

    /** A point the given distance ahead of and to the side of the command source, level with it. */
    private static Vec3 offset(CommandSourceStack s, double ahead, double side) {
        double yaw = Math.toRadians(s.getRotation().y);
        return s.getPosition().add(-Math.sin(yaw) * ahead - Math.cos(yaw) * side, 0,
                Math.cos(yaw) * ahead - Math.sin(yaw) * side);
    }

    private int spawn(CommandContext<CommandSourceStack> c, String extra) {
        String id = checkedId(c);
        if (id == null) return 0;
        List<String> variants = Slots.variants(id);
        int count = 1;
        String variant = variants.contains("default") ? "default" : variants.get(0);
        if (extra.matches("\\d+")) {
            if (extra.length() > 3 || (count = Integer.parseInt(extra)) < 1 || count > MAX_SPAWN)
                return fail(c, "Count must be 1 to " + MAX_SPAWN + ".");
        } else if (!extra.isEmpty()) {
            if (!variants.contains(extra)) return fail(c, "Unknown variant. Available: " + String.join(", ", variants));
            variant = extra;
        }
        CommandSourceStack s = c.getSource();
        for (int i = 0; i < count; i++) {
            place(s.getLevel(), id, variant, offset(s, 3, (i - (count - 1) / 2.0) * 1.5), s.getRotation().y + 180);
        }
        return say(c, "Spawned " + count + " x " + id + " (" + variant + ")");
    }

    private static List<PreviewEntity> previews(ServerLevel level) {
        List<PreviewEntity> found = new ArrayList<>();
        for (Entity e : level.getAllEntities()) if (e instanceof PreviewEntity p) found.add(p);
        return found;
    }

    private int remove(CommandContext<CommandSourceStack> c, boolean all) {
        int n = 0;
        Vec3 here = c.getSource().getPosition();
        for (ServerLevel level : c.getSource().getServer().getAllLevels()) {
            if (!all && level != c.getSource().getLevel()) continue;
            for (PreviewEntity e : previews(level)) {
                if (all || e.position().distanceTo(here) <= 32) {
                    e.discard();
                    n++;
                }
            }
        }
        return say(c, "Removed " + n + " preview entities.");
    }

    private int info(CommandContext<CommandSourceStack> c) {
        String id = checkedId(c);
        if (id == null) return 0;
        for (String variant : Slots.variants(id)) {
            var file = Slots.file(id, variant);
            try {
                boolean real = Files.exists(file);
                Model m = real ? Model.load(file) : Model.placeholder();
                say(c, id + " / " + variant
                        + "\n  file: " + (real ? file : "none (built-in mannequin)")
                        + "\n  faces: " + m.quads.size() + ", embedded textures: " + m.textures.size()
                        + ", unsupported elements: " + m.skipped + ", scale: " + m.scale
                        + "\n  posable parts: " + (m.roles.isEmpty() ? "none detected" : String.join(", ", m.roles))
                        + "\n  status: " + (real ? "loads, awaiting your review" : "not started"));
            } catch (IOException e) {
                fail(c, id + " / " + variant + ": " + e.getMessage());
            }
        }
        return 1;
    }

    private int showcase(CommandContext<CommandSourceStack> c) {
        CommandSourceStack s = c.getSource();
        previews(s.getLevel()).forEach(Entity::discard);
        int n = 0;
        for (String id : Slots.ids()) {
            for (String variant : Slots.variants(id)) {
                if (n == MAX_SHOWCASE) return say(c, "Showcase stopped at " + n + " models.");
                place(s.getLevel(), id, variant, offset(s, 6 + (n / 9) * 3, (n % 9 - 4) * 1.6), s.getRotation().y + 180);
                n++;
            }
        }
        return say(c, "Showcase: " + n + " models.");
    }

    private int pose(CommandContext<CommandSourceStack> c) {
        String id = checkedId(c);
        if (id == null) return 0;
        String pose = StringArgumentType.getString(c, "pose").toLowerCase(Locale.ROOT);
        if (!POSES.contains(pose)) return fail(c, "Unknown pose. Available: " + String.join(", ", POSES));
        int n = 0;
        for (PreviewEntity e : previews(c.getSource().getLevel())) {
            if (e.getEntityData().get(PreviewEntity.ASSET).equals(id)) {
                e.getEntityData().set(PreviewEntity.POSE_NAME, pose);
                n++;
            }
        }
        return n == 0 ? fail(c, "No " + id + " previews are spawned.") : say(c, "Set " + pose + " on " + n + " preview(s).");
    }
}
