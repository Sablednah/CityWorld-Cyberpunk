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

    private boolean keepScreen;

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
        if (mc.screen != null && !keepScreen)
            mc.setScreen(null);
        if (!keepScreen)
            mc.options.hideGui = true;
        if (wait-- > 0)
            return;
        while (line < script.size()) {
            String s = script.get(line++).trim();
            if (s.isEmpty() || s.startsWith("#"))
                continue;
            System.out.println("CWSHOTS: " + s);
            if (s.startsWith("screen ")) { // screen keep|close: leave an opened screen (a container) up for a shot
                keepScreen = s.endsWith("keep");
                mc.options.hideGui = !keepScreen;
            } else if (s.startsWith("cmd ")) {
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
            } else if (s.equals("use")) {
                // a right click on the block looked at (survival or creative: a spectator uses nothing)
                if (mc.hitResult instanceof net.minecraft.world.phys.BlockHitResult hit
                        && hit.getType() == net.minecraft.world.phys.HitResult.Type.BLOCK)
                    mc.gameMode.useItemOn(mc.player, net.minecraft.world.InteractionHand.MAIN_HAND, hit);
                else if (mc.hitResult instanceof net.minecraft.world.phys.EntityHitResult hit)
                    mc.gameMode.interact(mc.player, hit.getEntity(), net.minecraft.world.InteractionHand.MAIN_HAND);
                else
                    System.out.println("CWSHOTS: nothing to use: " + mc.hitResult);
                wait = 2;
                return;
            } else if (s.startsWith("hold ")) {
                // hold forward|back|left|right|jump|sneak on|off: a key held down until let go
                String[] p = s.substring(5).trim().split(" ");
                var o = mc.options;
                var key = switch (p[0]) {
                    case "forward" -> o.keyUp;
                    case "back" -> o.keyDown;
                    case "left" -> o.keyLeft;
                    case "right" -> o.keyRight;
                    case "jump" -> o.keyJump;
                    default -> o.keyShift;
                };
                key.setDown(p.length < 2 || p[1].equals("on"));
            } else if (s.startsWith("camera ")) { // camera first|back|front
                mc.options.setCameraType(s.endsWith("back") ? net.minecraft.client.CameraType.THIRD_PERSON_BACK
                        : s.endsWith("front") ? net.minecraft.client.CameraType.THIRD_PERSON_FRONT
                                : net.minecraft.client.CameraType.FIRST_PERSON);
            } else if (s.equals("where")) { // the player's place and what they ride, to the log
                System.out.println("CWSHOTS: at " + mc.player.position() + " riding " + mc.player.getVehicle());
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
