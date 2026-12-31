package dev.supernatural.lab.animation;

import dev.supernatural.lab.model.Model;

import java.util.function.Function;

/** Playback state for one preview entity. Has no Minecraft or rendering dependencies. */
public final class AnimationController {
    private String animation = "";
    private float time;
    private float speed = 1f;
    private boolean paused;

    public String animation() {
        return animation;
    }

    public float time() {
        return time;
    }

    public float speed() {
        return speed;
    }

    public boolean paused() {
        return paused;
    }

    public boolean playing() {
        return !animation.isEmpty();
    }

    public void start(String name) {
        animation = name == null ? "" : name;
        time = 0;
        paused = false;
    }

    public void stop() {
        animation = "";
        time = 0;
        paused = false;
    }

    /** Restarts the current animation from its first frame without changing playback speed. */
    public void reset() {
        time = 0;
        paused = false;
    }

    public void pause() {
        paused = true;
    }

    public void resume() {
        paused = false;
    }

    public void setSpeed(float value) {
        if (Float.isFinite(value) && value > 0) speed = Math.max(0.01f, Math.min(16f, value));
    }

    public void advance(float seconds) {
        if (!paused && !animation.isEmpty()) time += seconds * speed;
    }

    public Model.Motion sample(Function<String, Animation> lookup, String component) {
        if (animation.isEmpty()) return null;
        Animation found = lookup.apply(animation);
        return found == null ? null : found.sample(component, time);
    }
}
