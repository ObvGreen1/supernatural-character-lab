package dev.supernatural.lab.client;

import dev.supernatural.lab.Lab;
import net.fabricmc.api.ClientModInitializer;
import net.minecraft.client.renderer.entity.EntityRenderers;

public class LabClient implements ClientModInitializer {
    @Override
    public void onInitializeClient() {
        EntityRenderers.register(Lab.PREVIEW, PreviewRenderer::new);
    }
}
