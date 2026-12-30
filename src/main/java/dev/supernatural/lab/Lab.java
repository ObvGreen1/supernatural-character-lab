package dev.supernatural.lab;

import com.mojang.brigadier.arguments.IntegerArgumentType;
import com.mojang.brigadier.arguments.StringArgumentType;
import com.mojang.brigadier.builder.LiteralArgumentBuilder;
import com.mojang.brigadier.builder.RequiredArgumentBuilder;
import com.mojang.brigadier.context.CommandContext;
import dev.supernatural.lab.asset.Asset;
import dev.supernatural.lab.asset.Assets;
import net.fabricmc.api.ModInitializer;
import net.fabricmc.fabric.api.command.v2.CommandRegistrationCallback;
import net.fabricmc.loader.api.FabricLoader;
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

import java.util.*;

import static net.minecraft.commands.Commands.literal;

public class Lab implements ModInitializer {
    public static final String MOD_ID = "supernatural_character_lab";
    public static final Logger LOG = LoggerFactory.getLogger(MOD_ID);
    private static final int MAX_SPAWN = 20, MAX_SHOWCASE = 100;
    public static final List<String> POSES = List.of("idle", "tpose", "walk", "sit");
    public static EntityType<PreviewEntity> PREVIEW;

    @Override
    public void onInitialize() {
        ResourceKey<EntityType<?>> key = ResourceKey.create(Registries.ENTITY_TYPE,
                Identifier.fromNamespaceAndPath(MOD_ID, "preview"));
        PREVIEW = Registry.register(BuiltInRegistries.ENTITY_TYPE, key,
                EntityType.Builder.<PreviewEntity>of(PreviewEntity::new, MobCategory.MISC)
                        .sized(0.6f, 1.95f).noSave().noSummon().clientTrackingRange(16).build(key));
        Assets.init(FabricLoader.getInstance().getConfigDir().resolve(MOD_ID));
        CommandRegistrationCallback.EVENT.register((dispatcher, access, environment) -> {
            dispatcher.register(shared("spchar", true)
                    .then(literal("showcase").executes(c -> showcase(c, true))));
            dispatcher.register(shared("spasset", false)
                    .then(literal("showcase").executes(c -> showcase(c, false)))
                    .then(literal("animation")
                            .then(literal("stop").then(id(false).executes(c -> setAll(c, PreviewEntity.ANIMATION, ""))))
                            .then(literal("reset").then(id(false).executes(c -> setAll(c, PreviewEntity.ANIMATION, ""))))
                            .then(id(false).then(word("animation", c -> known(c).map(a -> a.animations()).orElse(Set.of()))
                                    .executes(this::animation))))
                    .then(literal("component")
                            .then(literal("list").then(id(false).executes(this::components)))
                            .then(literal("set").then(id(false)
                                    .then(word("component", c -> known(c)
                                            .map(a -> Assets.model(a.id(), a.defaultVariant()).model().nodes.keySet()).orElse(Set.of()))
                                            .then(word("state", c -> known(c).map(a -> {
                                                Set<String> s = new TreeSet<>(a.states(StringArgumentType.getString(c, "component")));
                                                s.add("rest");
                                                return s;
                                            }).orElse(Set.of())).executes(this::component)))))));
        });
    }

    private LiteralArgumentBuilder<CommandSourceStack> shared(String name, boolean characters) {
        LiteralArgumentBuilder<CommandSourceStack> list = literal("list").executes(c -> list(c, characters ? "CHR" : ""));
        if (!characters) {
            Assets.CATEGORIES.forEach((prefix, category) -> list.then(literal(category).executes(c -> list(c, prefix))));
        }
        return literal(name).requires(Commands.hasPermission(Commands.LEVEL_GAMEMASTERS))
                .then(list)
                .then(literal("spawn").then(id(characters)
                        .executes(c -> spawn(c, "", 1))
                        .then(word("variant", c -> known(c).map(a -> a.variants()).orElse(List.of()))
                                .executes(c -> {
                                    String extra = StringArgumentType.getString(c, "variant");
                                    boolean number = extra.matches("\\d{1,3}");
                                    return spawn(c, number ? "" : extra, number ? Integer.parseInt(extra) : 1);
                                })
                                .then(Commands.argument("count", IntegerArgumentType.integer(1, MAX_SPAWN))
                                        .executes(c -> spawn(c, StringArgumentType.getString(c, "variant"),
                                                IntegerArgumentType.getInteger(c, "count")))))))
                .then(literal("info").then(id(characters).executes(this::info)))
                .then(literal("pose").then(id(characters).then(word("pose", c -> POSES).executes(this::pose))))
                .then(literal("remove").executes(c -> remove(c, false)).then(literal("all").executes(c -> remove(c, true))))
                .then(literal("reload").executes(c -> {
                    Assets.reload();
                    previews(c.getSource().getLevel()).forEach(PreviewEntity::refreshDimensions);
                    return say(c, "Reloaded " + Assets.all().size() + " assets.");
                }));
    }

    private interface Options {
        Iterable<String> get(CommandContext<CommandSourceStack> c);
    }

    private static RequiredArgumentBuilder<CommandSourceStack, String> word(String name, Options options) {
        return Commands.argument(name, StringArgumentType.word())
                .suggests((c, b) -> SharedSuggestionProvider.suggest(options.get(c), b));
    }

    private static RequiredArgumentBuilder<CommandSourceStack, String> id(boolean characters) {
        return word("id", c -> Assets.all().keySet().stream().filter(i -> !characters || i.startsWith("CHR")).toList());
    }

    private static Optional<Asset> known(CommandContext<CommandSourceStack> c) {
        return Optional.ofNullable(Assets.all().get(StringArgumentType.getString(c, "id").toUpperCase(Locale.ROOT)));
    }

    private static Asset checked(CommandContext<CommandSourceStack> c) {
        return known(c).orElseGet(() -> {
            fail(c, "Unknown asset ID. Use list to see what is registered.");
            return null;
        });
    }

    private static int say(CommandContext<CommandSourceStack> c, String text) {
        LOG.info(text);
        c.getSource().sendSuccess(() -> Component.literal(text), false);
        return 1;
    }

    private static int fail(CommandContext<CommandSourceStack> c, String text) {
        LOG.warn(text);
        c.getSource().sendFailure(Component.literal(text));
        return 0;
    }

    private int list(CommandContext<CommandSourceStack> c, String prefix) {
        int n = 0;
        for (Asset a : Assets.all().values()) {
            if (!a.id().startsWith(prefix)) continue;
            say(c, a.id() + " " + (a.name().equals(a.id()) ? "" : a.name() + " ") + String.join(", ", a.variants()));
            n++;
        }
        return n == 0 ? say(c, "No assets in this category.") : n;
    }

    private static void place(ServerLevel level, String id, String variant, Vec3 pos, float yaw) {
        PreviewEntity e = new PreviewEntity(PREVIEW, level);
        e.getEntityData().set(PreviewEntity.ASSET, id);
        e.getEntityData().set(PreviewEntity.VARIANT, variant);
        e.snapTo(pos.x, pos.y, pos.z, yaw, 0);
        level.addFreshEntity(e);
    }

    /** A point ahead of and to the side of the command source, level with it. */
    private static Vec3 offset(CommandSourceStack s, double ahead, double side) {
        double yaw = Math.toRadians(s.getRotation().y);
        return s.getPosition().add(-Math.sin(yaw) * ahead - Math.cos(yaw) * side, 0,
                Math.cos(yaw) * ahead - Math.sin(yaw) * side);
    }

    private static float width(Asset a, String variant) {
        var m = Assets.model(a.id(), variant).model();
        return Math.max(m.max.x - m.min.x, m.max.z - m.min.z) * a.scale() / 16;
    }

    private int spawn(CommandContext<CommandSourceStack> c, String variant, int count) {
        Asset a = checked(c);
        if (a == null) return 0;
        if (variant.isEmpty()) variant = a.defaultVariant();
        if (!a.variants().contains(variant)) return fail(c, "Unknown variant. Available: " + String.join(", ", a.variants()));
        if (count < 1 || count > MAX_SPAWN) return fail(c, "Count must be 1 to " + MAX_SPAWN + ".");
        CommandSourceStack s = c.getSource();
        float width = width(a, variant);
        for (int i = 0; i < count; i++) {
            place(s.getLevel(), a.id(), variant,
                    offset(s, 3 + width, (i - (count - 1) / 2.0) * (width + 0.75)), s.getRotation().y + 180);
        }
        return say(c, "Spawned " + count + " x " + a.id() + " (" + variant + ")");
    }

    private static List<PreviewEntity> previews(ServerLevel level) {
        List<PreviewEntity> found = new ArrayList<>();
        for (Entity e : level.getAllEntities()) if (e instanceof PreviewEntity p) found.add(p);
        return found;
    }

    private static List<PreviewEntity> previews(CommandContext<CommandSourceStack> c, Asset a) {
        return previews(c.getSource().getLevel()).stream().filter(p -> p.get(PreviewEntity.ASSET).equals(a.id())).toList();
    }

    private int remove(CommandContext<CommandSourceStack> c, boolean all) {
        int n = 0;
        for (ServerLevel level : c.getSource().getServer().getAllLevels()) {
            if (!all && level != c.getSource().getLevel()) continue;
            for (PreviewEntity e : previews(level)) {
                if (all || e.position().distanceTo(c.getSource().getPosition()) <= 32) {
                    e.discard();
                    n++;
                }
            }
        }
        return say(c, "Removed " + n + " preview entities.");
    }

    private int info(CommandContext<CommandSourceStack> c) {
        Asset a = checked(c);
        if (a == null) return 0;
        for (String variant : a.variants()) {
            var loaded = Assets.model(a.id(), variant);
            var m = loaded.model();
            float unit = a.scale() / 16;
            say(c, String.format(Locale.ROOT,
                    "%s %s / %s%n  folder: %s%n  format: %s, scale: %s%n  size (blocks, W x H x D): %.2f x %.2f x %.2f%n"
                            + "  faces: %d, cubes: %d, meshes: %d, textures: %d%n  components: %d%n  animations: %s%n"
                            + "  attachments: %s%n  validation: %s",
                    a.id(), a.name(), variant, a.folder(), loaded.placeholder() ? "placeholder mannequin" : "bbmodel", a.scale(),
                    (m.max.x - m.min.x) * unit, (m.max.y - m.min.y) * unit, (m.max.z - m.min.z) * unit,
                    m.faces.size(), m.cubes, m.meshes, m.textures.size(), m.nodes.size(),
                    a.animations(), a.attachments(),
                    loaded.problems().isEmpty() ? "no problems found" : String.join("; ", loaded.problems())));
        }
        return 1;
    }

    private int showcase(CommandContext<CommandSourceStack> c, boolean characters) {
        CommandSourceStack s = c.getSource();
        previews(s.getLevel()).forEach(Entity::discard);
        int n = 0;
        double side = -12, ahead = 6, rowDepth = 0;
        for (Asset a : Assets.all().values()) {
            if (characters && !a.id().startsWith("CHR")) continue;
            for (String variant : a.variants()) {
                if (n == MAX_SHOWCASE) return say(c, "Showcase stopped at " + n + " models.");
                double width = Math.max(1, width(a, variant)) + 0.6;
                if (side + width > 12) {
                    side = -12;
                    ahead += rowDepth + 1;
                    rowDepth = 0;
                }
                place(s.getLevel(), a.id(), variant, offset(s, ahead + width / 2, side + width / 2), s.getRotation().y + 180);
                side += width;
                rowDepth = Math.max(rowDepth, width);
                n++;
            }
        }
        return say(c, "Showcase: " + n + " models.");
    }

    private int setAll(CommandContext<CommandSourceStack> c,
                       net.minecraft.network.syncher.EntityDataAccessor<String> key, String value) {
        Asset a = checked(c);
        if (a == null) return 0;
        List<PreviewEntity> targets = previews(c, a);
        targets.forEach(p -> p.getEntityData().set(key, value));
        return targets.isEmpty() ? fail(c, "No " + a.id() + " previews are spawned.")
                : say(c, "Updated " + targets.size() + " preview(s) of " + a.id() + ".");
    }

    private int pose(CommandContext<CommandSourceStack> c) {
        String pose = StringArgumentType.getString(c, "pose");
        if (!POSES.contains(pose)) return fail(c, "Unknown pose. Available: " + String.join(", ", POSES));
        return setAll(c, PreviewEntity.POSE_NAME, pose);
    }

    private int animation(CommandContext<CommandSourceStack> c) {
        Asset a = checked(c);
        if (a == null) return 0;
        String name = StringArgumentType.getString(c, "animation");
        if (!a.animations().contains(name)) return fail(c, "Unknown animation. Available: " + a.animations());
        return setAll(c, PreviewEntity.ANIMATION, name);
    }

    private int components(CommandContext<CommandSourceStack> c) {
        Asset a = checked(c);
        if (a == null) return 0;
        for (var node : Assets.model(a.id(), a.defaultVariant()).model().nodes.values()) {
            say(c, node.id() + (node.parent() == null ? "" : " (in " + node.parent().id() + ")")
                    + " states: " + a.states(node.id()));
        }
        return 1;
    }

    private int component(CommandContext<CommandSourceStack> c) {
        Asset a = checked(c);
        if (a == null) return 0;
        String part = StringArgumentType.getString(c, "component"), state = StringArgumentType.getString(c, "state");
        if (!state.equals("rest") && !a.states(part).contains(state)) {
            return fail(c, "Component " + part + " has no state " + state + ".");
        }
        List<PreviewEntity> targets = previews(c, a);
        for (PreviewEntity p : targets) {
            Map<String, String> states = states(p.get(PreviewEntity.STATES));
            if (state.equals("rest")) states.remove(part);
            else states.put(part, state);
            StringBuilder text = new StringBuilder();
            states.forEach((k, v) -> text.append(k).append('=').append(v).append(';'));
            p.getEntityData().set(PreviewEntity.STATES, text.toString());
        }
        return targets.isEmpty() ? fail(c, "No " + a.id() + " previews are spawned.")
                : say(c, part + " set to " + state + " on " + targets.size() + " preview(s).");
    }

    public static Map<String, String> states(String text) {
        Map<String, String> map = new TreeMap<>();
        for (String pair : text.split(";")) {
            String[] p = pair.split("=");
            if (p.length == 2) map.put(p[0], p[1]);
        }
        return map;
    }
}
