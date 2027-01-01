package dev.supernatural.lab.animation;

import dev.supernatural.lab.model.Model;
import org.joml.Vector3f;

import java.util.List;

/** Built-in character poses. Kept out of the renderer so pose and keyframe animation share one path. */
public final class PoseLibrary {
    public static final List<String> POSES = List.of("idle", "tpose", "walk", "sit");

    private PoseLibrary() {}

    public static boolean exists(String pose) {
        return POSES.contains(pose);
    }

    /**
     * @param role the canonical node role (head, body, arm_right, leg_left, ...)
     * @param ticks entity age in ticks, matching the original lab's idle and walk timing
     */
    public static Model.Motion sample(String pose, String role, float ticks) {
        float side = role.equals("arm_right") ? 1 : role.equals("arm_left") ? -1 : 0;
        float leg = role.equals("leg_right") ? 1 : role.equals("leg_left") ? -1 : 0;
        float swing = 35 * (float) Math.sin(ticks * 0.25);
        Vector3f rotation = switch (pose) {
            case "tpose" -> new Vector3f(0, 0, side * 90);
            case "walk" -> new Vector3f((leg - side) * swing, 0, 0);
            case "sit" -> new Vector3f(Math.abs(leg) * 90 + Math.abs(side) * 25, 0, 0);
            case "idle" -> role.equals("head")
                    ? new Vector3f(0, 6 * (float) Math.sin(ticks * 0.04), 0)
                    : role.equals("neck")
                    ? new Vector3f(0, 3 * (float) Math.sin(ticks * 0.04), 0)
                    : new Vector3f(0, 0, side * (3 + 2 * (float) Math.sin(ticks * 0.08)));
            default -> new Vector3f();
        };
        return new Model.Motion(rotation, new Vector3f(), new Vector3f(1));
    }
}
