package dev.supernatural.lab.client;

import dev.supernatural.lab.Lab;
import dev.supernatural.lab.client.render.RenderCache;
import net.fabricmc.api.ClientModInitializer;
import net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents;
import net.minecraft.client.renderer.entity.EntityRenderers;

public class LabClient implements ClientModInitializer {
    @Override
    public void onInitializeClient() {
        EntityRenderers.register(Lab.PREVIEW, PreviewRenderer::new);
        ClientTickEvents.END_CLIENT_TICK.register(client -> RenderCache.cleanupIfStale());
    }
}
