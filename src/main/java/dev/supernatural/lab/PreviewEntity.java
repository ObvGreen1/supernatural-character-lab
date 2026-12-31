package dev.supernatural.lab;

import dev.supernatural.lab.animation.AnimationController;
import dev.supernatural.lab.asset.Asset;
import dev.supernatural.lab.asset.AssetBounds;
import dev.supernatural.lab.asset.Assets;
import net.minecraft.network.syncher.*;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.*;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.storage.ValueInput;
import net.minecraft.world.level.storage.ValueOutput;

/** Static preview: no AI, no physics, never saved to disk. Works for every asset category. */
public class PreviewEntity extends Entity {
    public static final EntityDataAccessor<String> ASSET = SynchedEntityData.defineId(PreviewEntity.class, EntityDataSerializers.STRING);
    public static final EntityDataAccessor<String> VARIANT = SynchedEntityData.defineId(PreviewEntity.class, EntityDataSerializers.STRING);
    public static final EntityDataAccessor<String> POSE_NAME = SynchedEntityData.defineId(PreviewEntity.class, EntityDataSerializers.STRING);
    public static final EntityDataAccessor<String> ANIMATION = SynchedEntityData.defineId(PreviewEntity.class, EntityDataSerializers.STRING);
    public static final EntityDataAccessor<Integer> ANIMATION_EPOCH = SynchedEntityData.defineId(PreviewEntity.class, EntityDataSerializers.INT);
    public static final EntityDataAccessor<Float> ANIMATION_SPEED = SynchedEntityData.defineId(PreviewEntity.class, EntityDataSerializers.FLOAT);
    public static final EntityDataAccessor<Boolean> ANIMATION_PAUSED = SynchedEntityData.defineId(PreviewEntity.class, EntityDataSerializers.BOOLEAN);
    /** "component=state" pairs separated by semicolons. */
    public static final EntityDataAccessor<String> STATES = SynchedEntityData.defineId(PreviewEntity.class, EntityDataSerializers.STRING);

    private final AnimationController animation = new AnimationController();
    private int seenAnimationEpoch = -1;

    public PreviewEntity(EntityType<? extends PreviewEntity> type, Level level) {
        super(type, level);
    }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        builder.define(ASSET, "CHR-001");
        builder.define(VARIANT, "placeholder");
        builder.define(POSE_NAME, "idle");
        builder.define(ANIMATION, "");
        builder.define(ANIMATION_EPOCH, 0);
        builder.define(ANIMATION_SPEED, 1f);
        builder.define(ANIMATION_PAUSED, false);
        builder.define(STATES, "");
    }

    public String get(EntityDataAccessor<String> key) {
        return getEntityData().get(key);
    }

    public AnimationController animationController() {
        return animation;
    }

    @Override
    public void tick() {
        super.tick();
        if (!level().isClientSide()) return;
        int epoch = getEntityData().get(ANIMATION_EPOCH);
        boolean restarted = false;
        if (epoch != seenAnimationEpoch) {
            seenAnimationEpoch = epoch;
            String name = get(ANIMATION);
            if (name.isEmpty()) animation.stop();
            else animation.start(name);
            restarted = true;
        }
        animation.setSpeed(getEntityData().get(ANIMATION_SPEED));
        if (getEntityData().get(ANIMATION_PAUSED)) animation.pause();
        else animation.resume();
        // The command/reload tick that starts or resets an animation renders frame 0 first.
        if (!restarted) animation.advance(1f / 20f);
    }

    @Override
    public void onSyncedDataUpdated(EntityDataAccessor<?> key) {
        super.onSyncedDataUpdated(key);
        if (ASSET.equals(key) || VARIANT.equals(key)) refreshDimensions();
    }

    @Override
    public EntityDimensions getDimensions(Pose pose) {
        Asset asset = Assets.all().get(get(ASSET));
        if (asset == null) return super.getDimensions(pose);
        Assets.Loaded loaded = Assets.peek(asset.id(), get(VARIANT));
        AssetBounds bounds = loaded == null ? AssetBounds.FALLBACK : loaded.bounds();
        return EntityDimensions.scalable(Math.max(0.1f, bounds.horizontalSize()), Math.max(0.1f, bounds.height()));
    }

    @Override
    public boolean hurtServer(ServerLevel level, DamageSource source, float amount) {
        return false;
    }

    @Override
    protected void readAdditionalSaveData(ValueInput input) {}

    @Override
    protected void addAdditionalSaveData(ValueOutput output) {}
}
