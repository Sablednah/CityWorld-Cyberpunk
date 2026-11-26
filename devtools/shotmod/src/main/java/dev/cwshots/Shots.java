package dev.cwshots;

import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;

import net.minecraft.client.Minecraft;
import net.minecraft.client.Screenshot;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.fml.common.Mod;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.common.NeoForge;

/** Dev-only: runs run/shots.txt once a world is joined (cmd ..., wait n, shot name, quit). Never shipped. */
@Mod(value = "cwshots", dist = Dist.CLIENT)
public class Shots {

    private final List<String> script = new ArrayList<>();
    private int line, wait = 100;
    private boolean done, asked;

    public Shots() {
        try {
            Path file = Path.of("shots.txt");
            if (Files.exists(file))
                script.addAll(Files.readAllLines(file));
        } catch (Exception e) {
            e.printStackTrace();
        }
        NeoForge.EVENT_BUS.addListener(ClientTickEvent.Post.class, event -> tick());
    }

    private void tick() {
        Minecraft mc = Minecraft.getInstance();
        // "experimental settings: back up?" on the way into a world: go on without one
        if (mc.level == null && mc.screen instanceof net.minecraft.client.gui.screens.BackupConfirmScreen confirm && !asked) {
            asked = true;
            try {
                var f = net.minecraft.client.gui.screens.BackupConfirmScreen.class.getDeclaredField("onProceed");
                f.setAccessible(true);
                ((net.minecraft.client.gui.screens.BackupConfirmScreen.Listener) f.get(confirm)).proceed(false, false);
            } catch (Exception e) {
                e.printStackTrace();
            }
            return;
        }
        if (done || script.isEmpty() || mc.player == null || mc.level == null || mc.getSingleplayerServer() == null)
            return;
        if (mc.screen != null)
            mc.setScreen(null);
        mc.options.hideGui = true;
        if (wait-- > 0)
            return;
        while (line < script.size()) {
            String s = script.get(line++).trim();
            if (s.isEmpty() || s.startsWith("#"))
                continue;
            System.out.println("CWSHOTS: " + s);
            if (s.startsWith("cmd ")) {
                var server = mc.getSingleplayerServer();
                String command = s.substring(4);
                server.execute(() -> server.getCommands().performPrefixedCommand(
                        server.createCommandSourceStack().withSuppressedOutput(), command));
            } else if (s.startsWith("wait ")) {
                wait = Integer.parseInt(s.substring(5).trim());
                return;
            } else if (s.startsWith("shot ")) {
                Screenshot.grab(mc.gameDirectory, s.substring(5).trim() + ".png", mc.getMainRenderTarget(), 1, m -> {});
                wait = 5;
                return;
            } else if (s.equals("quit")) {
                done = true;
                System.out.println("CWSHOTS: complete");
                return;
            }
        }
        if (!done) {
            done = true;
            System.out.println("CWSHOTS: complete");
        }
    }
}
