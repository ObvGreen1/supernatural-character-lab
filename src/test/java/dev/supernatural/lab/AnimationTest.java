package dev.supernatural.lab;

import com.google.gson.JsonParser;
import dev.supernatural.lab.animation.Animation;
import dev.supernatural.lab.animation.AnimationController;
import dev.supernatural.lab.animation.PoseLibrary;
import org.junit.jupiter.api.Test;

import java.util.Map;

import static org.junit.jupiter.api.Assertions.*;

class AnimationTest {
    private static Animation parse(String json) {
        return Animation.parse("test", JsonParser.parseString(json).getAsJsonObject());
    }

    @Test
    void linearStepSmoothAndOncePlaybackWork() {
        Animation linear = parse("{\"length\":2,\"loop\":true,\"tracks\":{\"wheel\":{\"rotation\":[[0,0,0,0],[2,360,0,0]]}}}");
        assertEquals(180, linear.sample("wheel", 1).rotation().x, 0.001);
        assertEquals(90, linear.sample("wheel", 2.5f).rotation().x, 0.001);
        assertEquals(270, linear.sample("wheel", -0.5f).rotation().x, 0.001);
        assertNull(linear.sample("missing", 1));

        Animation stepped = parse("{\"loop\":true,\"tracks\":{\"door\":{\"rotation\":{\"interpolation\":\"step\","
                + "\"keys\":[[0,0,0,0],[1,90,0,0],[2,90,0,0]]}}}}");
        assertEquals(0, stepped.sample("door", 0.9f).rotation().x, 0.001);
        assertEquals(90, stepped.sample("door", 1.0f).rotation().x, 0.001);

        Animation smooth = parse("{\"loop\":false,\"tracks\":{\"door\":{\"rotation\":{\"interpolation\":\"smooth\","
                + "\"keys\":[{\"time\":0,\"value\":[0,0,0]},{\"time\":1,\"value\":[10,0,0]}]}}}}");
        assertEquals(5, smooth.sample("door", 0.5f).rotation().x, 0.001);
        assertEquals(10, smooth.sample("door", 9f).rotation().x, 0.001);
    }

    @Test
    void positionScaleAndSpeedAreSupported() {
        Animation a = parse("{\"length\":2,\"speed\":2,\"tracks\":{\"part\":{"
                + "\"position\":[[0,0,0,0],[2,0,8,0]],\"scale\":[[0,1,1,1],[2,2,2,2]]}}}");
        var motion = a.sample("part", 0.5f); // internal time 1 second at animation speed 2
        assertEquals(4, motion.position().y, 0.001);
        assertEquals(1.5, motion.scale().x, 0.001);
    }

    @Test
    void invalidAnimationsAreRejectedWithUsefulMessages() {
        assertTrue(assertThrows(IllegalArgumentException.class, () -> parse("{\"tracks\":{}}")).getMessage().contains("no tracks"));
        assertTrue(assertThrows(IllegalArgumentException.class,
                () -> parse("{\"tracks\":{\"part\":{\"skew\":[[0,0,0,0]]}}}")).getMessage().contains("unknown channel"));
        assertTrue(assertThrows(IllegalArgumentException.class,
                () -> parse("{\"tracks\":{\"part\":{\"rotation\":[[0,0,0,0,0]]}}}")).getMessage().contains("keyframe"));
        assertTrue(assertThrows(IllegalArgumentException.class,
                () -> parse("{\"length\":-1,\"loop\":false,\"tracks\":{\"part\":{\"rotation\":[[0,0,0,0]]}}}")).getMessage().contains("length"));
        assertTrue(assertThrows(IllegalArgumentException.class,
                () -> parse("{\"tracks\":{\"part\":{\"rotation\":{\"interpolation\":\"bogus\",\"keys\":[[0,0,0,0]]}}}}")).getMessage().contains("interpolation"));
        assertTrue(assertThrows(IllegalArgumentException.class,
                () -> parse("{\"tracks\":{\"part\":{\"rotation\":[]}}}")).getMessage().contains("no keyframes"));
        assertTrue(assertThrows(IllegalArgumentException.class,
                () -> parse("{\"tracks\":{\"part\":{\"rotation\":[[0,0,0,0]]}},\"loop\":\"sometimes\"}")).getMessage().contains("loop"));
    }

    @Test
    void controllerHandlesStartPauseResumeResetStopAndSpeed() {
        Animation anim = parse("{\"length\":10,\"tracks\":{\"part\":{\"position\":[[0,0,0,0],[10,0,10,0]]}}}");
        AnimationController controller = new AnimationController();
        assertFalse(controller.playing());
        controller.start("walk");
        assertTrue(controller.playing());
        controller.setSpeed(2);
        controller.advance(1);
        assertEquals(2, controller.time(), 0.001);
        assertEquals(2, controller.sample(this::lookup, "part").position().y, 0.001);
        controller.pause();
        controller.advance(5);
        assertEquals(2, controller.time(), 0.001);
        controller.resume();
        controller.advance(1);
        assertEquals(4, controller.time(), 0.001);
        controller.reset();
        assertEquals(0, controller.time(), 0.001);
        assertFalse(controller.paused());
        assertTrue(controller.playing(), "reset keeps the animation active");
        assertEquals("walk", controller.animation());
        assertEquals(2, controller.speed(), 0.001, "reset keeps the configured speed");
        assertEquals(0, controller.sample(this::lookup, "part").position().y, 0.001,
                "reset samples the first frame");
        controller.pause();
        controller.reset();
        assertFalse(controller.paused(), "reset clears a paused state");
        controller.start("walk");
        assertEquals(0, controller.time(), 0.001, "starting an animation always begins at frame 0");
        controller.stop();
        assertFalse(controller.playing());
        assertNull(controller.sample(this::lookup, "part"));
        controller.setSpeed(0);
        controller.setSpeed(Float.NaN);
        assertEquals(2, controller.speed(), 0.001, "invalid speeds are ignored");
    }

    private Animation lookup(String name) {
        return name.equals("walk")
                ? parse("{\"length\":10,\"tracks\":{\"part\":{\"position\":[[0,0,0,0],[10,0,10,0]]}}}")
                : null;
    }

    @Test
    void poseLibraryCoversBodyGroupsAndLegs() {
        assertTrue(PoseLibrary.exists("walk"));
        assertFalse(PoseLibrary.exists("cartwheel"));
        assertNotEquals(0, PoseLibrary.sample("walk", "leg_left", 2).rotation().x(), 0.001);
        assertNotEquals(0, PoseLibrary.sample("tpose", "arm_right", 0).rotation().z(), 0.001);
        assertEquals(-PoseLibrary.sample("tpose", "arm_right", 0).rotation().z(),
                PoseLibrary.sample("tpose", "arm_left", 0).rotation().z(), 0.001);
        assertNotEquals(0, PoseLibrary.sample("idle", "neck", 10).rotation().y(), 0.001);
        assertEquals(0, PoseLibrary.sample("idle", "wheel_1", 10).rotation().length(), 0.001);
    }
}
